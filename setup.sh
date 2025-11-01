#!/bin/bash

echo "=========================================="
echo "ProfitShop DZ - Setup Script"
echo "=========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo ""

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"

echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your actual credentials:"
    echo "   - SECRET_KEY (generate with: python -c \"import secrets; print(secrets.token_hex(32))\")"
    echo "   - MY_EMAIL (your Gmail address)"
    echo "   - SMTP_PASSWORD (Gmail App Password)"
    echo "   - MY_PHONE_NUMBER (your WhatsApp number with +213)"
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

# Create uploads directory if it doesn't exist
mkdir -p static/uploads

echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your credentials: nano .env"
echo "2. Run the application: python app.py"
echo "3. Visit http://localhost:5000"
echo "4. Admin dashboard: http://localhost:5000/admin"
echo ""
echo "For more information, read README.md"
echo ""

