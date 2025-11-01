#!/usr/bin/env python3
"""
Quick setup verification script for ProfitShop DZ
Run this to check if everything is configured correctly
"""

import sys
import os

def test_imports():
    """Test if all required packages are installed"""
    print("🔍 Testing imports...")
    try:
        import flask
        print(f"  ✓ Flask {flask.__version__}")
    except ImportError:
        print("  ❌ Flask not found - run: pip install flask")
        return False
    
    try:
        import flask_sqlalchemy
        print(f"  ✓ Flask-SQLAlchemy installed")
    except ImportError:
        print("  ❌ Flask-SQLAlchemy not found - run: pip install flask-sqlalchemy")
        return False
    
    try:
        import flask_wtf
        print(f"  ✓ Flask-WTF installed")
    except ImportError:
        print("  ❌ Flask-WTF not found - run: pip install flask-wtf")
        return False
    
    try:
        import wtforms
        print(f"  ✓ WTForms installed")
    except ImportError:
        print("  ❌ WTForms not found - run: pip install wtforms")
        return False
    
    try:
        import PIL
        print(f"  ✓ Pillow installed")
    except ImportError:
        print("  ❌ Pillow not found - run: pip install pillow")
        return False
    
    try:
        import pywhatkit
        print(f"  ✓ pywhatkit installed")
    except ImportError:
        print("  ❌ pywhatkit not found - run: pip install pywhatkit")
        return False
    
    try:
        from dotenv import load_dotenv
        print(f"  ✓ python-dotenv installed")
    except ImportError:
        print("  ❌ python-dotenv not found - run: pip install python-dotenv")
        return False
    
    return True

def test_directories():
    """Test if required directories exist"""
    print("\n📁 Testing directories...")
    
    required_dirs = [
        'templates',
        'templates/admin',
        'static',
        'static/uploads',
        'data'
    ]
    
    all_exist = True
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"  ✓ {directory}/")
        else:
            print(f"  ❌ {directory}/ not found")
            all_exist = False
    
    return all_exist

def test_files():
    """Test if required files exist"""
    print("\n📄 Testing files...")
    
    required_files = [
        'app.py',
        'requirements.txt',
        'env.example',
        'data/wilayas.json',
        'data/communes.json',
        'templates/base.html',
        'templates/index.html',
        'templates/product_detail.html',
        'templates/order.html',
        'templates/admin/dashboard.html',
        'templates/admin/product_form.html'
    ]
    
    all_exist = True
    for filename in required_files:
        if os.path.exists(filename):
            print(f"  ✓ {filename}")
        else:
            print(f"  ❌ {filename} not found")
            all_exist = False
    
    return all_exist

def test_env():
    """Test if .env file is configured"""
    print("\n⚙️  Testing environment configuration...")
    
    if not os.path.exists('.env'):
        print("  ⚠️  .env file not found")
        print("     Run: cp env.example .env")
        print("     Then edit .env with your credentials")
        return False
    
    print("  ✓ .env file exists")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    env_vars = {
        'SECRET_KEY': os.getenv('SECRET_KEY'),
        'MY_EMAIL': os.getenv('MY_EMAIL'),
        'SMTP_PASSWORD': os.getenv('SMTP_PASSWORD'),
        'MY_PHONE_NUMBER': os.getenv('MY_PHONE_NUMBER')
    }
    
    all_configured = True
    for key, value in env_vars.items():
        if not value or 'your-' in value.lower() or 'change' in value.lower() or 'XXXX' in value:
            print(f"  ⚠️  {key} not configured properly")
            all_configured = False
        else:
            # Mask sensitive data
            if len(value) > 8:
                masked = value[:4] + '*' * (len(value) - 8) + value[-4:]
            else:
                masked = '*' * len(value)
            print(f"  ✓ {key}: {masked}")
    
    if not all_configured:
        print("\n  ⚠️  Some environment variables need configuration")
        print("     Edit .env file with your actual credentials")
        return False
    
    return all_configured

def test_data_files():
    """Test if JSON data files are valid"""
    print("\n🗺️  Testing Algeria data files...")
    
    import json
    
    try:
        with open('data/wilayas.json', 'r', encoding='utf-8') as f:
            wilayas = json.load(f)
        print(f"  ✓ wilayas.json loaded ({len(wilayas)} wilayas)")
    except Exception as e:
        print(f"  ❌ Error loading wilayas.json: {e}")
        return False
    
    try:
        with open('data/communes.json', 'r', encoding='utf-8') as f:
            communes = json.load(f)
        print(f"  ✓ communes.json loaded ({len(communes)} communes)")
    except Exception as e:
        print(f"  ❌ Error loading communes.json: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("=" * 50)
    print("ProfitShop DZ - Setup Verification")
    print("=" * 50)
    
    results = {
        'imports': test_imports(),
        'directories': test_directories(),
        'files': test_files(),
        'data': test_data_files(),
        'env': test_env()
    }
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name.title()}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All tests passed! Your setup is complete.")
        print("\nYou can now run the application:")
        print("  python app.py")
        print("\nThen visit:")
        print("  - Store: http://localhost:5000")
        print("  - Admin: http://localhost:5000/admin")
    else:
        print("⚠️  Some tests failed. Please fix the issues above.")
        print("\nFor help, check:")
        print("  - README.md for detailed instructions")
        print("  - QUICK_START.md for quick reference")
    print("=" * 50)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())

