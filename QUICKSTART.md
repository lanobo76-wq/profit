# Quick Start Guide

## 🚀 Deploy to VPS (Production)

### Step 1: Get a VPS
- Provider: DigitalOcean, Linode, Vultr, etc.
- Minimum: 1GB RAM, 1 CPU, 10GB storage
- OS: Ubuntu 22.04 LTS

### Step 2: Upload Files
```bash
# On your local machine
cd /path/to/profitshopdz
tar -czf profitshopdz.tar.gz .
scp profitshopdz.tar.gz root@YOUR_VPS_IP:/root/

# Or use git
ssh root@YOUR_VPS_IP
git clone YOUR_REPO_URL /root/profitshopdz
```

### Step 3: Deploy
```bash
# SSH to VPS
ssh root@YOUR_VPS_IP

# Extract (if using tar)
cd /root
tar -xzf profitshopdz.tar.gz -C profitshopdz

# Run deployment
cd /root/profitshopdz
chmod +x deploy.sh
./deploy.sh
```

The script will ask you to:
1. Edit `.env` file with your credentials
2. Choose SSL setup (yes/no)

### Step 4: Access Your Store
```
Store:  http://YOUR_VPS_IP
Admin:  http://YOUR_VPS_IP/admin
```

**Login:** `admin` / `admin123` (change these!)

---

## 💻 Local Development

### Simple (No Docker)
```bash
cd profitshopdz
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp env.example .env
python3 app.py
```
Visit: http://127.0.0.1:5000

### With Docker (Local)
```bash
docker-compose -f docker-compose.dev.yml up
```
Visit: http://127.0.0.1:5000

---

## 🔧 After Deployment

### 1. Change Admin Password
```bash
nano .env
# Edit ADMIN_PASSWORD
docker-compose restart
```

### 2. Configure Email
1. Go to: https://myaccount.google.com/apppasswords
2. Generate app password
3. Add to `.env`:
```
MY_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 3. Enable HTTPS (Recommended)
```bash
# If not done during deployment
certbot certonly --standalone -d yourdomain.com
cp /etc/letsencrypt/live/yourdomain.com/*.pem nginx/ssl/

# Edit nginx config
nano nginx/nginx.conf
# Uncomment HTTPS section (lines ~75-120)

# Restart
docker-compose restart nginx
```

### 4. Add Products
1. Go to: http://YOUR_VPS_IP/admin
2. Login
3. Click "Add Product"
4. Fill form and upload images

---

## 📋 Common Commands

```bash
# View logs
docker-compose logs -f

# Restart
docker-compose restart

# Stop
docker-compose stop

# Start
docker-compose start

# Update code and rebuild
git pull
docker-compose up -d --build

# Backup database
docker cp profitshop_app:/app/ecommerce.db backup_$(date +%Y%m%d).db
```

---

## ❓ Troubleshooting

### Can't access site
```bash
# Check containers
docker-compose ps

# Check firewall
ufw allow 80/tcp
ufw allow 443/tcp
```

### Database errors
```bash
docker-compose exec web python << EOF
from app import app, db
with app.app_context():
    db.create_all()
EOF
```

### Admin login not working
```bash
# Check .env file
cat .env | grep ADMIN

# Restart after changes
docker-compose restart
```

---

## 🎯 Next Steps

1. ✅ Deploy with `./deploy.sh`
2. ✅ Change admin password
3. ✅ Configure email
4. ✅ Add products
5. ✅ Test orders
6. ✅ Setup HTTPS
7. ✅ Configure domain (optional)
8. ✅ Setup backups

**Full docs:** See [DEPLOYMENT.md](DEPLOYMENT.md) and [README.md](README.md)

