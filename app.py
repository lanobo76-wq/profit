import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, MultipleFileField
from wtforms import StringField, TextAreaField, FloatField, IntegerField, SelectField, RadioField, PasswordField
from wtforms.validators import DataRequired, Email, NumberRange, Length
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from dotenv import load_dotenv

# Try to import pywhatkit, but make it optional (requires GUI/X11)
try:
    import pywhatkit
    WHATSAPP_AVAILABLE = True
except Exception as e:
    print(f"⚠️  WhatsApp notifications disabled: {e}")
    print("   (This is normal in WSL/headless environments)")
    WHATSAPP_AVAILABLE = False
    pywhatkit = None

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///ecommerce.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Session security
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'False') == 'True'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 7200  # 2 hours

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
db = SQLAlchemy(app)

# Initialize rate limiter
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"],
        storage_uri="memory://"
    )
    LIMITER_AVAILABLE = True
except ImportError:
    print("⚠️  Rate limiting disabled: flask-limiter not installed")
    LIMITER_AVAILABLE = False
    limiter = None

# Initialize security headers (Flask-Talisman)
try:
    from flask_talisman import Talisman
    if os.getenv('ENABLE_HTTPS', 'False') == 'True':
        Talisman(app, content_security_policy=None, force_https=True)
except ImportError:
    print("⚠️  HTTPS enforcement disabled: flask-talisman not installed")

# ================== MODELS ==================

class Product(db.Model):
    """Product model with multilingual support"""
    id = db.Column(db.Integer, primary_key=True)
    name_ar = db.Column(db.String(200), nullable=False)
    name_fr = db.Column(db.String(200), nullable=False)
    description_ar = db.Column(db.Text, nullable=False)
    description_fr = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    discount_percentage = db.Column(db.Float, default=0)  # Discount percentage (0-100)
    colors = db.Column(db.Text)  # JSON: [{name: "Red", hex: "#FF0000", images: ["path1", "path2"]}]
    sizes = db.Column(db.String(500))   # Comma-separated
    availability = db.Column(db.Integer, default=0)
    images = db.Column(db.Text)  # JSON string of image paths (fallback/general images)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_discounted_price(self):
        """Calculate price after discount"""
        if self.discount_percentage > 0:
            return self.price * (1 - self.discount_percentage / 100)
        return self.price
    
    def has_discount(self):
        """Check if product has active discount"""
        return self.discount_percentage > 0
    
    def get_images_list(self):
        """Return list of general image URLs"""
        if self.images:
            try:
                return json.loads(self.images)
            except:
                return []
        return []
    
    def get_colors_data(self):
        """Return list of color objects with their images"""
        if self.colors:
            try:
                colors_data = json.loads(self.colors)
                if isinstance(colors_data, list) and len(colors_data) > 0:
                    # New format: list of {name, images}
                    if isinstance(colors_data[0], dict):
                        return colors_data
                    # Old format: list of strings, convert to new format
                    else:
                        general_images = self.get_images_list()
                        return [{'name': c, 'images': general_images} for c in colors_data]
                return []
            except:
                # Fallback: comma-separated string (old format)
                color_names = [c.strip() for c in self.colors.split(',') if c.strip()]
                general_images = self.get_images_list()
                return [{'name': c, 'images': general_images} for c in color_names]
        return []
    
    def get_colors_list(self):
        """Return list of color names only"""
        colors_data = self.get_colors_data()
        return [c['name'] for c in colors_data]
    
    def get_images_for_color(self, color_name):
        """Get images for a specific color"""
        colors_data = self.get_colors_data()
        for color in colors_data:
            if color['name'] == color_name:
                return color.get('images', [])
        # Fallback to general images
        return self.get_images_list()
    
    def get_all_product_images(self):
        """Get all images from all colors"""
        all_images = []
        colors_data = self.get_colors_data()
        for color in colors_data:
            all_images.extend(color.get('images', []))
        # Also include general images
        all_images.extend(self.get_images_list())
        # Remove duplicates while preserving order
        seen = set()
        unique_images = []
        for img in all_images:
            if img not in seen:
                seen.add(img)
                unique_images.append(img)
        return unique_images
    
    def get_sizes_list(self):
        """Return list of sizes"""
        if self.sizes:
            return [s.strip() for s in self.sizes.split(',') if s.strip()]
        return []

class Order(db.Model):
    """Order model"""
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    product_price = db.Column(db.Float, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    family_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    wilaya = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    color = db.Column(db.String(50), nullable=False)
    size = db.Column(db.String(20), nullable=False)
    delivery_option = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, shipped, delivered, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    product = db.relationship('Product', backref='orders')

# ================== FORMS ==================

class LoginForm(FlaskForm):
    """Login form for admin"""
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])

class OrderForm(FlaskForm):
    """Order form for customers"""
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=2, max=100)])
    family_name = StringField('Family Name', validators=[DataRequired(), Length(min=2, max=100)])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=10, max=15)])
    wilaya = SelectField('Wilaya', validators=[DataRequired()])
    city = StringField('City', validators=[DataRequired()])
    address = TextAreaField('Address', validators=[DataRequired(), Length(min=10, max=500)])
    delivery_option = RadioField('Delivery Option', 
                                  choices=[('home', 'To Home'), ('office', 'To Delivery Office')],
                                  default='home',
                                  validators=[DataRequired()])
    color = SelectField('Color', validators=[DataRequired()])
    size = SelectField('Size', validators=[DataRequired()])

class ProductForm(FlaskForm):
    """Product form for admin dashboard"""
    name_ar = StringField('Name (Arabic)', validators=[DataRequired(), Length(max=200)])
    name_fr = StringField('Name (French)', validators=[DataRequired(), Length(max=200)])
    description_ar = TextAreaField('Description (Arabic)', validators=[DataRequired()])
    description_fr = TextAreaField('Description (French)', validators=[DataRequired()])
    price = FloatField('Price (DZD)', validators=[DataRequired(), NumberRange(min=0)])
    colors = StringField('Colors (comma-separated)', validators=[Length(max=500)])
    sizes = StringField('Sizes (comma-separated)', validators=[Length(max=500)])
    availability = IntegerField('Stock Quantity', validators=[DataRequired(), NumberRange(min=0)])
    images = MultipleFileField('Product Images', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Images only!')])

# ================== ADMIN CREDENTIALS ==================
# Change these credentials for security
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
# For production: Store hashed password in environment variable
ADMIN_PASSWORD_PLAIN = os.getenv('ADMIN_PASSWORD', 'admin123')
# Hash the password on startup (in production, you'd store the hash directly)
ADMIN_PASSWORD_HASH = generate_password_hash(ADMIN_PASSWORD_PLAIN)

def login_required(f):
    """Decorator to require login for admin routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Please login to access admin panel', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ================== UTILITY FUNCTIONS ==================

def load_algeria_data():
    """Load Algeria wilayas and communes from JSON files"""
    wilayas_path = os.path.join(app.root_path, 'data', 'wilayas.json')
    communes_path = os.path.join(app.root_path, 'data', 'communes.json')
    
    wilayas = []
    communes = []
    
    if os.path.exists(wilayas_path):
        with open(wilayas_path, 'r', encoding='utf-8') as f:
            wilayas = json.load(f)
    
    if os.path.exists(communes_path):
        with open(communes_path, 'r', encoding='utf-8') as f:
            communes = json.load(f)
    
    return wilayas, communes

def get_language():
    """Get current language from session (default: fr)"""
    return session.get('language', 'fr')

def send_email_notification(order_data):
    """Send order notification via email"""
    try:
        sender_email = os.getenv('MY_EMAIL')
        sender_password = os.getenv('SMTP_PASSWORD')
        
        if not sender_email or not sender_password:
            print("Email credentials not configured")
            return False
        
        message = MIMEMultipart()
        message['From'] = sender_email
        message['To'] = sender_email
        message['Subject'] = f"New Order - {order_data['product_name']}"
        
        body = f"""
        New Order Received!
        
        Product: {order_data['product_name']}
        Price: {order_data['price']} DZD
        Color: {order_data['color']}
        Size: {order_data['size']}
        
        Customer Information:
        Name: {order_data['first_name']} {order_data['family_name']}
        Phone: {order_data['phone']}
        Wilaya: {order_data['wilaya']}
        City: {order_data['city']}
        Address: {order_data['address']}
        Delivery: {order_data['delivery_option']}
        
        Order Date: {order_data['date']}
        """
        
        message.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(message)
        
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def send_whatsapp_notification(order_data):
    """Send order notification via WhatsApp"""
    if not WHATSAPP_AVAILABLE:
        print("⚠️  WhatsApp notifications are disabled (not available in this environment)")
        return False
    
    try:
        phone_number = os.getenv('MY_PHONE_NUMBER')
        
        if not phone_number:
            print("WhatsApp phone number not configured")
            return False
        
        message = f"""
New Order!
Product: {order_data['product_name']}
Price: {order_data['price']} DZD
Customer: {order_data['first_name']} {order_data['family_name']}
Phone: {order_data['phone']}
Location: {order_data['wilaya']}, {order_data['city']}
Delivery: {order_data['delivery_option']}
        """
        
        # Send immediately (using current time)
        now = datetime.now()
        pywhatkit.sendwhatmsg(phone_number, message, now.hour, now.minute + 1, wait_time=10)
        
        return True
    except Exception as e:
        print(f"WhatsApp error: {e}")
        return False

# ================== ROUTES ==================

@app.route('/')
def index():
    """Home page - display all products"""
    lang = get_language()
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    per_page = 10
    
    query = Product.query
    
    # Search filter
    if search:
        if lang == 'ar':
            query = query.filter(Product.name_ar.contains(search))
        else:
            query = query.filter(Product.name_fr.contains(search))
    
    products = query.order_by(Product.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('index.html', products=products, search=search, lang=lang)

@app.route('/product/<int:id>')
def product_detail(id):
    """Product details page"""
    lang = get_language()
    product = Product.query.get_or_404(id)
    return render_template('product_detail.html', product=product, lang=lang)

@app.route('/order/<int:product_id>', methods=['GET', 'POST'])
def order(product_id):
    """Order form page"""
    lang = get_language()
    product = Product.query.get_or_404(product_id)
    
    # Check availability
    if product.availability <= 0:
        flash('Sorry, this product is out of stock.' if lang == 'fr' else 'عذرا، هذا المنتج غير متوفر.', 'error')
        return redirect(url_for('product_detail', id=product_id))
    
    form = OrderForm()
    
    # Load wilayas and communes
    wilayas, communes = load_algeria_data()
    
    # Populate wilaya choices - add empty option at the start
    form.wilaya.choices = [('', 'Select Wilaya' if lang == 'fr' else 'اختر الولاية')] + [(str(w['id']), w['name']) for w in wilayas]
    
    # Populate color and size choices
    colors = product.get_colors_list()
    sizes = product.get_sizes_list()
    form.color.choices = [(c, c) for c in colors] if colors else [('', 'No colors')]
    form.size.choices = [(s, s) for s in sizes] if sizes else [('', 'No sizes')]
    
    if form.validate_on_submit():
        # Prepare order data
        wilaya_name = next((w['name'] for w in wilayas if str(w['id']) == form.wilaya.data), form.wilaya.data)
        
        # Create order in database
        order = Order(
            product_id=product.id,
            product_name=product.name_ar if lang == 'ar' else product.name_fr,
            product_price=product.get_discounted_price(),
            first_name=form.first_name.data,
            family_name=form.family_name.data,
            phone=form.phone.data,
            wilaya=wilaya_name,
            city=form.city.data,
            address=form.address.data,
            color=form.color.data,
            size=form.size.data,
            delivery_option='home' if form.delivery_option.data == 'home' else 'office',
            status='pending'
        )
        
        db.session.add(order)
        
        # Decrease stock
        product.availability -= 1
        db.session.commit()
        
        # Prepare order data for notifications
        order_data = {
            'product_name': order.product_name,
            'price': order.product_price,
            'color': order.color,
            'size': order.size,
            'first_name': order.first_name,
            'family_name': order.family_name,
            'phone': order.phone,
            'wilaya': order.wilaya,
            'city': order.city,
            'address': order.address,
            'delivery_option': 'Home Delivery' if order.delivery_option == 'home' else 'Delivery Office',
            'date': order.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Send notifications
        email_sent = send_email_notification(order_data)
        whatsapp_sent = send_whatsapp_notification(order_data)
        
        # Log notification status
        if email_sent:
            print(f"✓ Email notification sent for order #{order.id}")
        if whatsapp_sent:
            print(f"✓ WhatsApp notification sent for order #{order.id}")
        if not email_sent and not whatsapp_sent:
            print(f"⚠️  No notifications sent (check configuration)")
        
        flash('Your order has been placed successfully! We will contact you soon.' if lang == 'fr' 
              else 'تم إرسال طلبك بنجاح! سنتصل بك قريبا.', 'success')
        return redirect(url_for('index'))
    
    return render_template('order.html', form=form, product=product, lang=lang, wilayas=wilayas)

@app.route('/api/communes/<int:wilaya_id>')
def get_communes(wilaya_id):
    """API endpoint to get communes for a specific wilaya"""
    _, communes = load_algeria_data()
    wilaya_communes = [{'id': c['id'], 'name': c['name']} for c in communes if c.get('wilaya_id') == wilaya_id]
    return jsonify(wilaya_communes)

@app.route('/api/wilayas')
def get_wilayas():
    """API endpoint to get all wilayas"""
    wilayas, _ = load_algeria_data()
    return jsonify(wilayas)

@app.route('/language/<lang>')
def set_language(lang):
    """Set language in session"""
    if lang in ['ar', 'fr']:
        session['language'] = lang
    return redirect(request.referrer or url_for('index'))

# ================== ADMIN ROUTES ==================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page with rate limiting"""
    # Apply rate limiting if available
    if LIMITER_AVAILABLE:
        limiter.limit("5 per minute")(lambda: None)()
    
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # Use secure password comparison with hashing
        if form.username.data == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, form.password.data):
            session['admin_logged_in'] = True
            session.permanent = True  # Enable session timeout
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html', form=form)

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.pop('admin_logged_in', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard - list all products"""
    products = Product.query.order_by(Product.created_at.desc()).all()
    orders_count = Order.query.filter_by(status='pending').count()
    return render_template('admin/dashboard.html', products=products, orders_count=orders_count)

@app.route('/admin/orders')
@login_required
def admin_orders():
    """Admin orders list"""
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        orders = Order.query.order_by(Order.created_at.desc()).all()
    else:
        orders = Order.query.filter_by(status=status_filter).order_by(Order.created_at.desc()).all()
    
    return render_template('admin/orders.html', orders=orders, status_filter=status_filter)

@app.route('/admin/order/<int:id>')
@login_required
def admin_order_detail(id):
    """Admin order detail"""
    order = Order.query.get_or_404(id)
    return render_template('admin/order_detail.html', order=order)

@app.route('/admin/order/<int:id>/status', methods=['POST'])
@login_required
def admin_order_status(id):
    """Update order status"""
    order = Order.query.get_or_404(id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']:
        order.status = new_status
        db.session.commit()
        flash('Order status updated!', 'success')
    
    return redirect(url_for('admin_order_detail', id=id))

@app.route('/admin/order/<int:id>/delete', methods=['POST'])
@login_required
def admin_order_delete(id):
    """Delete order"""
    order = Order.query.get_or_404(id)
    db.session.delete(order)
    db.session.commit()
    flash('Order deleted!', 'success')
    return redirect(url_for('admin_orders'))

@app.route('/admin/product/add', methods=['GET', 'POST'])
@login_required
def admin_add_product():
    """Add new product"""
    form = ProductForm()
    
    if request.method == 'POST':
        print("=== ADDING PRODUCT ===")
        print(f"Form data keys: {list(request.form.keys())}")
        
        # Get color data from form
        colors_data_str = request.form.get('colors_data')
        print(f"Colors data string: {colors_data_str}")
        
        if not colors_data_str:
            print("ERROR: No colors_data")
            flash('Please add at least one color with images!', 'error')
            return render_template('admin/product_form_new.html', form=form, title='Add Product', product=None)
        
        try:
            colors_info = json.loads(colors_data_str)
            print(f"Parsed colors info: {colors_info}")
        except Exception as e:
            print(f"ERROR parsing colors: {e}")
            flash('Invalid color data!', 'error')
            return render_template('admin/product_form_new.html', form=form, title='Add Product', product=None)
        
        # Process colors and their images
        colors_with_images = []
        
        for color_info in colors_info:
            color_name = color_info['name']
            color_hex = color_info.get('hex', '#808080')
            color_index = color_info['index']
            color_images = []
            
            # Get images for this color
            image_field_name = f'colorImages-{color_index}'
            print(f"Looking for images in field: {image_field_name}")
            
            if image_field_name in request.files:
                files = request.files.getlist(image_field_name)
                print(f"Found {len(files)} files for {color_name}")
                
                for image in files:
                    if image and image.filename:
                        filename = secure_filename(image.filename)
                        filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{color_name}_{filename}"
                        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                        image.save(filepath)
                        color_images.append(f"uploads/{filename}")
                        print(f"Saved image: {filename}")
            
            if color_images:
                colors_with_images.append({
                    'name': color_name,
                    'hex': color_hex,
                    'images': color_images
                })
                print(f"Added color {color_name} with {len(color_images)} images")
        
        print(f"Total colors with images: {len(colors_with_images)}")
        
        if not colors_with_images:
            print("ERROR: No colors with images")
            flash('Please upload at least one image for each color!', 'error')
            return render_template('admin/product_form_new.html', form=form, title='Add Product', product=None)
        
        # Create new product
        product = Product(
            name_ar=request.form.get('name_ar'),
            name_fr=request.form.get('name_fr'),
            description_ar=request.form.get('description_ar'),
            description_fr=request.form.get('description_fr'),
            price=float(request.form.get('price', 0)),
            discount_percentage=float(request.form.get('discount_percentage', 0)),
            colors=json.dumps(colors_with_images),
            sizes=request.form.get('sizes', ''),
            availability=int(request.form.get('availability', 0)),
            images=json.dumps([])  # General images, kept for compatibility
        )
        
        db.session.add(product)
        db.session.commit()
        
        print(f"✓ Product saved with ID: {product.id}")
        
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    
    return render_template('admin/product_form_new.html', form=form, title='Add Product', product=None)

@app.route('/admin/product/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def admin_edit_product(id):
    """Edit existing product"""
    product = Product.query.get_or_404(id)
    form = ProductForm(obj=product)
    
    if request.method == 'POST':
        # Update basic product fields first
        product.name_ar = request.form.get('name_ar')
        product.name_fr = request.form.get('name_fr')
        product.description_ar = request.form.get('description_ar')
        product.description_fr = request.form.get('description_fr')
        product.price = float(request.form.get('price', product.price))
        product.discount_percentage = float(request.form.get('discount_percentage', 0))
        product.sizes = request.form.get('sizes', '')
        product.availability = int(request.form.get('availability', product.availability))
        
        # Get color data from form
        colors_data_str = request.form.get('colors_data')
        
        # Only update colors if new color data is provided
        if colors_data_str:
            try:
                colors_info = json.loads(colors_data_str)
                
                # Get existing colors
                existing_colors = product.get_colors_data()
                colors_with_images = []
                
                for color_info in colors_info:
                    color_name = color_info['name']
                    color_hex = color_info.get('hex', '#808080')
                    color_index = color_info['index']
                    color_images = []
                    
                    # Check if new images uploaded for this color
                    image_field_name = f'colorImages-{color_index}'
                    if image_field_name in request.files:
                        files = request.files.getlist(image_field_name)
                        for image in files:
                            if image and image.filename:
                                filename = secure_filename(image.filename)
                                filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{color_name}_{filename}"
                                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                                image.save(filepath)
                                color_images.append(f"uploads/{filename}")
                    
                    # If new images uploaded, use them; otherwise keep existing images for this color
                    if color_images:
                        colors_with_images.append({
                            'name': color_name,
                            'hex': color_hex,
                            'images': color_images
                        })
                    else:
                        # Try to find existing color and keep its images
                        existing_color = next((c for c in existing_colors if c['name'] == color_name), None)
                        if existing_color and existing_color.get('images'):
                            colors_with_images.append({
                                'name': color_name,
                                'hex': color_hex,
                                'images': existing_color['images']
                            })
                
                # Only update if we have valid colors
                if colors_with_images:
                    product.colors = json.dumps(colors_with_images)
            except Exception as e:
                flash(f'Error processing color data: {e}', 'error')
        
        db.session.commit()
        
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    
    return render_template('admin/product_form_new.html', form=form, title='Edit Product', product=product)

@app.route('/admin/product/delete/<int:id>', methods=['POST'])
@login_required
def admin_delete_product(id):
    """Delete product"""
    product = Product.query.get_or_404(id)
    
    # Delete associated images
    for img_path in product.get_images_list():
        try:
            full_path = os.path.join(app.root_path, 'static', img_path)
            if os.path.exists(full_path):
                os.remove(full_path)
        except:
            pass
    
    db.session.delete(product)
    db.session.commit()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# ================== ERROR HANDLERS ==================

@app.errorhandler(404)
def page_not_found(e):
    lang = get_language()
    return render_template('404.html', lang=lang), 404

@app.errorhandler(500)
def internal_error(e):
    lang = get_language()
    return render_template('500.html', lang=lang), 500

# ================== TEMPLATE FILTERS ==================

@app.template_filter('format_price')
def format_price(value):
    """Format price with DZD currency"""
    return f"{value:,.2f} DZD"

# ================== MAIN ==================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

