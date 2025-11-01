#!/bin/bash

# ProfitShop DZ - One-Command Deployment Script
# Usage: ./deploy.sh

set -e  # Exit on error

echo "╔═══════════════════════════════════════════════════════╗"
echo "║       ProfitShop DZ - Production Deployment          ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}Please run as root (use sudo)${NC}"
    exit 1
fi

# 1. Update system
echo -e "${GREEN}[1/8] Updating system packages...${NC}"
apt-get update && apt-get upgrade -y

# 2. Install Docker
if ! command -v docker &> /dev/null; then
    echo -e "${GREEN}[2/8] Installing Docker...${NC}"
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    systemctl enable docker
    systemctl start docker
else
    echo -e "${YELLOW}[2/8] Docker already installed${NC}"
fi

# 3. Install Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo -e "${GREEN}[3/8] Installing Docker Compose...${NC}"
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
else
    echo -e "${YELLOW}[3/8] Docker Compose already installed${NC}"
fi

# 4. Configure environment
echo -e "${GREEN}[4/8] Configuring environment...${NC}"
if [ ! -f .env ]; then
    if [ -f env.production.template ]; then
        echo -e "${YELLOW}Creating .env from env.production.template${NC}"
        cp env.production.template .env
        
        # Generate random secret key
        SECRET_KEY=$(openssl rand -hex 32)
        sed -i "s/CHANGE-THIS-TO-RANDOM-SECRET-KEY-IN-PRODUCTION/$SECRET_KEY/" .env
        
        echo -e "${YELLOW}⚠️  IMPORTANT: Edit .env file to set your credentials:${NC}"
        echo "   - ADMIN_USERNAME"
        echo "   - ADMIN_PASSWORD"
        echo "   - MY_EMAIL"
        echo "   - SMTP_PASSWORD"
        read -p "Press Enter after editing .env file..."
    else
        echo -e "${RED}Error: env.production.template not found${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}.env file already exists${NC}"
fi

# 5. Create necessary directories
echo -e "${GREEN}[5/8] Creating directories...${NC}"
mkdir -p static/uploads
mkdir -p nginx/ssl
mkdir -p data

# 6. Set permissions
echo -e "${GREEN}[6/8] Setting permissions...${NC}"
chown -R 1000:1000 static/uploads
chmod -R 755 static/uploads

# 7. Initialize database
echo -e "${GREEN}[7/8] Building and starting containers...${NC}"
docker-compose down 2>/dev/null || true
docker-compose build
docker-compose up -d

# Wait for services to start
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Initialize database
echo -e "${GREEN}Initializing database...${NC}"
docker-compose exec -T web python << 'EOF'
from app import app, db
with app.app_context():
    db.create_all()
    print("✓ Database initialized")
EOF

# 8. Setup SSL (optional)
echo -e "${GREEN}[8/8] SSL Configuration${NC}"
echo -e "${YELLOW}Do you want to setup SSL with Let's Encrypt? (y/n)${NC}"
read -p "> " setup_ssl

if [ "$setup_ssl" = "y" ]; then
    read -p "Enter your domain name: " domain
    read -p "Enter your email: " email
    
    # Install certbot
    apt-get install -y certbot python3-certbot-nginx
    
    # Stop nginx temporarily
    docker-compose stop nginx
    
    # Get certificate
    certbot certonly --standalone -d $domain --email $email --agree-tos --non-interactive
    
    # Copy certificates
    cp /etc/letsencrypt/live/$domain/fullchain.pem nginx/ssl/
    cp /etc/letsencrypt/live/$domain/privkey.pem nginx/ssl/
    
    # Restart nginx
    docker-compose start nginx
    
    echo -e "${GREEN}✓ SSL configured! Remember to uncomment HTTPS section in nginx.conf${NC}"
fi

# 9. Configure firewall
echo -e "${GREEN}Configuring firewall...${NC}"
if command -v ufw &> /dev/null; then
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    ufw --force enable
    echo -e "${GREEN}✓ Firewall configured${NC}"
fi

# 10. Display status
echo ""
echo "╔═══════════════════════════════════════════════════════╗"
echo "║              Deployment Complete! 🎉                  ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo -e "${GREEN}Your store is now running!${NC}"
echo ""
echo "URLs:"
echo "  Store:  http://$(hostname -I | awk '{print $1}')"
echo "  Admin:  http://$(hostname -I | awk '{print $1}')/admin"
echo ""
echo "Useful commands:"
echo "  View logs:       docker-compose logs -f"
echo "  Restart:         docker-compose restart"
echo "  Stop:            docker-compose stop"
echo "  Start:           docker-compose start"
echo "  Rebuild:         docker-compose up -d --build"
echo ""
echo -e "${YELLOW}⚠️  Next steps:${NC}"
echo "  1. Visit your admin panel and login"
echo "  2. Add your first products"
echo "  3. Configure your email settings in .env"
echo "  4. For HTTPS: Edit nginx/nginx.conf and uncomment HTTPS section"
echo ""

