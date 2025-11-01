# ProfitShop DZ 🛍️

A complete, production-ready e-commerce platform for Algeria built with Flask, featuring multilingual support (Arabic/French), order management, and secure admin panel.

## ✨ Features

- 🌐 **Multilingual**: Full Arabic & French support with RTL for Arabic
- 🎨 **Modern UI**: Tailwind CSS, responsive, mobile-friendly
- 🔐 **Secure Admin**: Password hashing, rate limiting, session management
- 📦 **Order Management**: Complete CRUD for products and orders
- 📧 **Notifications**: Email (Gmail) and WhatsApp integration
- 🇩🇿 **Algeria Support**: Wilayas & communes dropdowns
- 💰 **Discounts**: Product discount system
- 🎨 **Color Variants**: Multiple colors per product with images
- 🚀 **Production Ready**: Docker, Nginx, SSL support

## 🚀 Quick Start (Production)

### One-Command Deploy on VPS

```bash
# Upload to VPS
scp -r profitshopdz root@your-vps-ip:/root/

# SSH and run
ssh root@your-vps-ip
cd /root/profitshopdz
chmod +x deploy.sh
sudo ./deploy.sh
```

Done! Your store is live on `http://your-vps-ip`

**See [DEPLOYMENT.md](DEPLOYMENT.md) for full deployment guide.**

## 💻 Local Development

### Prerequisites
- Python 3.12+
- pip

### Setup

1. **Clone and install:**
```bash
cd profitshopdz
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp env.example .env
# Edit .env with your credentials
```

3. **Run:**
```bash
python3 app.py
```

Visit: http://127.0.0.1:5000

### Default Admin Credentials
- Username: `admin`
- Password: `admin123`

**⚠️ Change these in production!**

## 📁 Project Structure

```
profitshopdz/
├── app.py                 # Main Flask application
├── templates/             # Jinja2 templates
│   ├── base.html
│   ├── index.html
│   ├── product_detail.html
│   ├── order.html
│   └── admin/            # Admin panel templates
├── static/               # Static files
│   └── uploads/          # Product images
├── data/                 # Algeria wilayas/communes JSON
├── nginx/                # Nginx configuration
├── Dockerfile            # Docker container config
├── docker-compose.yml    # Multi-container setup
├── deploy.sh            # One-command deployment
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Secret key (auto-generated in production)
SECRET_KEY=your-secret-key

# Admin credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-strong-password

# Email (Gmail)
MY_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password

# WhatsApp (optional)
MY_PHONE_NUMBER=+213XXXXXXXXX

# Security (production)
SESSION_COOKIE_SECURE=True
ENABLE_HTTPS=True
```

### Gmail App Password

1. Go to: https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Generate App Password: https://myaccount.google.com/apppasswords
4. Use in `.env` as `SMTP_PASSWORD`

## 🐳 Docker Commands

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Restart
docker-compose restart

# Stop
docker-compose stop

# Rebuild after changes
docker-compose up -d --build
```

## 📦 Features in Detail

### Customer Features
- Browse products with search & pagination
- Multilingual interface (AR/FR)
- Product details with color/size variants
- Discount pricing display
- Order form with Algeria wilayas/communes
- Email & WhatsApp notifications

### Admin Features
- Secure login with rate limiting
- Product management (CRUD)
- Order management (view, update status, delete)
- Image upload for products
- Color-specific images
- Discount settings
- Stock management

## 🔒 Security Features

- ✅ Password hashing (bcrypt)
- ✅ Rate limiting (5 login attempts/min)
- ✅ Session timeout (2 hours)
- ✅ CSRF protection
- ✅ Secure cookies (HttpOnly, SameSite)
- ✅ HTTPS enforcement (production)
- ✅ Security headers (Talisman)
- ✅ Non-root Docker container
- ✅ File upload validation

## 📊 Database Schema

### Product
- Multilingual (name_ar, name_fr, description_ar, description_fr)
- Price & discount
- Colors (JSON: name, hex, images)
- Sizes (comma-separated)
- Stock availability
- Timestamps

### Order
- Product reference
- Customer info (name, phone, address)
- Location (wilaya, city)
- Delivery option
- Status (pending, confirmed, shipped, delivered, cancelled)
- Timestamps

## 🌍 Production Deployment

### Requirements
- Ubuntu/Debian VPS
- 1GB RAM minimum
- 10GB storage
- Domain (optional, for SSL)

### SSL Setup
```bash
# Let's Encrypt (free)
certbot certonly --standalone -d yourdomain.com
cp /etc/letsencrypt/live/yourdomain.com/*.pem nginx/ssl/
# Edit nginx.conf and uncomment HTTPS section
docker-compose restart nginx
```

### Monitoring
```bash
# Container status
docker-compose ps

# Resource usage
docker stats

# Application logs
docker-compose logs -f web
```

## 🛠️ Troubleshooting

### Port 5000 already in use
```bash
pkill -f "python3 app.py"
# or
lsof -ti:5000 | xargs kill -9
```

### Database errors
```bash
rm ecommerce.db
python3 app.py  # Recreates database
```

### Docker issues
```bash
docker-compose down
docker-compose up -d --build
```

## 📝 API Endpoints

### Public
- `GET /` - Home page
- `GET /product/<id>` - Product details
- `POST /order/<product_id>` - Submit order
- `GET /api/wilayas` - Get wilayas list
- `GET /api/communes/<wilaya_id>` - Get communes

### Admin (Protected)
- `GET/POST /admin/login` - Login
- `GET /admin` - Dashboard
- `GET /admin/orders` - Orders list
- `GET /admin/order/<id>` - Order details
- `GET/POST /admin/product/add` - Add product
- `GET/POST /admin/product/edit/<id>` - Edit product
- `POST /admin/product/delete/<id>` - Delete product

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open pull request

## 📄 License

MIT License - feel free to use for commercial projects.

## 🙏 Credits

- Algeria Cities Data: [othmanus/algeria-cities](https://github.com/othmanus/algeria-cities)
- Flask Framework
- Tailwind CSS

## 📞 Support

For issues or questions:
1. Check [DEPLOYMENT.md](DEPLOYMENT.md)
2. Review logs: `docker-compose logs -f`
3. Open an issue on GitHub

---

**Built with ❤️ for Algerian e-commerce**
