# Push to GitHub - Instructions

## Quick Steps

### 1. Create GitHub Repository
1. Go to: https://github.com/new
2. Repository name: `profitshopdz` (or your preferred name)
3. **Leave it empty** - don't add README, .gitignore, or license
4. Click "Create repository"

### 2. Push Your Code
After creating the repository, run these commands:

```bash
cd /home/mmad/profitshopdz

# Add GitHub as remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/profitshopdz.git

# Push to GitHub
git push -u origin main
```

### 3. Enter Credentials
When prompted:
- **Username:** Your GitHub username
- **Password:** Use a **Personal Access Token** (not your GitHub password)

### 4. Create Personal Access Token (if needed)
1. Go to: https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Name: "ProfitShop DZ"
4. Expiration: Your choice (90 days recommended)
5. Select scopes: ✅ **repo** (full control)
6. Click "Generate token"
7. **Copy the token** (you won't see it again!)
8. Use this token as password when pushing

## Alternative: Using SSH (Recommended)

### Setup SSH Key
```bash
# Generate SSH key (press Enter for defaults)
ssh-keygen -t ed25519 -C "your-email@example.com"

# Copy public key
cat ~/.ssh/id_ed25519.pub
```

### Add to GitHub
1. Go to: https://github.com/settings/keys
2. Click "New SSH key"
3. Paste your public key
4. Click "Add SSH key"

### Push with SSH
```bash
git remote add origin git@github.com:YOUR_USERNAME/profitshopdz.git
git push -u origin main
```

## One-Line Commands

After creating repo on GitHub, replace `YOUR_USERNAME` and run:

```bash
# HTTPS method
git remote add origin https://github.com/YOUR_USERNAME/profitshopdz.git
git push -u origin main

# SSH method (if SSH key configured)
git remote add origin git@github.com:YOUR_USERNAME/profitshopdz.git
git push -u origin main
```

## Future Updates

After initial push, to update GitHub:

```bash
git add .
git commit -m "Your update message"
git push
```

## Troubleshooting

### "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/profitshopdz.git
```

### Authentication failed
- For HTTPS: Use Personal Access Token, not password
- For SSH: Make sure SSH key is added to GitHub

### Large files error
```bash
# If you get large file errors, add to .gitignore
echo "*.db" >> .gitignore
echo "static/uploads/*.jpg" >> .gitignore
git rm --cached -r static/uploads/
git commit -m "Remove uploaded images from repo"
git push
```

## What Gets Pushed

✅ **Included:**
- Source code (app.py, templates, etc.)
- Docker files
- Configuration templates
- Documentation
- Data files (wilayas, communes)

❌ **Excluded (via .gitignore):**
- `.env` file (sensitive credentials)
- `*.db` files (database)
- `venv/` folder
- `__pycache__/` folders
- Uploaded product images (in static/uploads/)

## Repository Settings (After Push)

### Make Repository Private (Recommended)
1. Go to: https://github.com/YOUR_USERNAME/profitshopdz/settings
2. Scroll to "Danger Zone"
3. Click "Change visibility" → "Make private"

### Add Description
- Description: "Production-ready e-commerce platform for Algeria with Flask, Docker, and multilingual support"
- Topics: `flask` `ecommerce` `docker` `algeria` `multilingual`

### Enable GitHub Pages (Optional)
If you want to host documentation:
1. Settings → Pages
2. Source: main branch → /docs folder
3. Save

## Clone on VPS

After pushing to GitHub, you can deploy directly from GitHub:

```bash
# On your VPS
git clone https://github.com/YOUR_USERNAME/profitshopdz.git /root/profitshopdz
cd /root/profitshopdz
chmod +x deploy.sh
./deploy.sh
```

This makes deployment even easier! 🚀

