# ProfitShop DZ - Deployment Guide

## One-Command Deployment

### Prerequisites
- Ubuntu/Debian VPS (minimum 1GB RAM, 1 CPU, 10GB storage)
- Root or sudo access
- Domain name (optional, for SSL)

### Quick Deploy

1. **Upload files to VPS:**
```bash
# On your local machine
scp -r profitshopdz root@your-vps-ip:/root/

# Or use git
ssh root@your-vps-ip
git clone your-repo-url /root/profitshopdz
```

2. **Run deployment script:**
```bash
cd /root/profitshopdz
chmod +x deploy.sh
sudo ./deploy.sh
```

That's it! The script will:
- ✅ Install Docker & Docker Compose
- ✅ Configure environment variables
- ✅ Build containers
- ✅ Initialize database
- ✅ Setup Nginx reverse proxy
- ✅ Configure firewall
- ✅ Optional SSL setup

### Manual Steps After Deployment

1. **Edit environment variables:**
```bash
nano .env
```
Update:
- `ADMIN_USERNAME` and `ADMIN_PASSWORD`
- `MY_EMAIL` and `SMTP_PASSWORD`
- Other settings as needed

2. **Restart after changes:**
```bash
docker-compose restart
```

## Production Checklist

### Security
- [ ] Change admin password
- [ ] Configure strong SECRET_KEY (auto-generated)
- [ ] Enable HTTPS (uncomment in nginx.conf)
- [ ] Configure firewall (auto-done)
- [ ] Regular backups

### Email Setup
1. Go to Google Account: https://myaccount.google.com/security
2. Enable 2-Step Verification
3. Generate App Password: https://myaccount.google.com/apppasswords
4. Use app password in .env as `SMTP_PASSWORD`

### SSL/HTTPS Setup

**Option 1: During deployment (recommended)**
- Script will prompt for SSL setup
- Uses Let's Encrypt (free)

**Option 2: Manual setup**
```bash
# Install certbot
apt-get install certbot python3-certbot-nginx

# Get certificate
certbot certonly --standalone -d yourdomain.com --email your@email.com

# Copy certificates
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/

# Edit nginx config
nano nginx/nginx.conf
# Uncomment HTTPS section and update server_name

# Restart nginx
docker-compose restart nginx
```

## Management Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
docker-compose logs -f nginx
```

### Restart Services
```bash
# All services
docker-compose restart

# Specific service
docker-compose restart web
```

### Stop/Start
```bash
docker-compose stop
docker-compose start
```

### Rebuild After Code Changes
```bash
docker-compose down
docker-compose up -d --build
```

### Database Backup
```bash
# Backup
docker-compose exec web python -c "import shutil; shutil.copy('ecommerce.db', 'ecommerce_backup.db')"
docker cp profitshop_app:/app/ecommerce_backup.db ./backup_$(date +%Y%m%d).db

# Restore
docker cp backup_20250101.db profitshop_app:/app/ecommerce.db
docker-compose restart web
```

### Update Application
```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose up -d --build

# Check status
docker-compose ps
```

## Monitoring

### Check Container Status
```bash
docker-compose ps
```

### Check Resource Usage
```bash
docker stats
```

### Health Check
```bash
curl http://localhost/
```

## Troubleshooting

### Container won't start
```bash
docker-compose logs web
docker-compose up  # Run in foreground to see errors
```

### Permission issues
```bash
sudo chown -R 1000:1000 static/uploads
docker-compose restart
```

### Database errors
```bash
docker-compose exec web python << EOF
from app import app, db
with app.app_context():
    db.create_all()
EOF
```

### Nginx errors
```bash
docker-compose logs nginx
nginx -t  # Test config syntax
```

## Performance Optimization

### Scale workers
Edit `Dockerfile`:
```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "8", ...]
```

### Use PostgreSQL (recommended for production)
1. Add to `docker-compose.yml`:
```yaml
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: profitshop
      POSTGRES_USER: profitshop
      POSTGRES_PASSWORD: your-password
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

2. Update `.env`:
```bash
DATABASE_URL=postgresql://profitshop:your-password@db:5432/profitshop
```

## Support

For issues:
1. Check logs: `docker-compose logs -f`
2. Verify .env settings
3. Check firewall: `ufw status`
4. Test connectivity: `curl http://localhost`

## Security Notes

- Admin login limited to 5 attempts per minute
- Sessions expire after 2 hours
- HTTPS enforced in production
- Security headers configured
- File upload size limited to 16MB
- Non-root container user

