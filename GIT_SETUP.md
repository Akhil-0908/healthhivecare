# Git Setup Instructions

## Step 1: Configure Git (Required First Time)

Open Command Prompt or PowerShell and run:

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

Replace with your actual name and email (the one you use for GitHub).

Example:
```bash
git config --global user.name "Akhil"
git config --global user.email "akhil@example.com"
```

## Step 2: Commit Your Code

After setting up Git config, run:

```bash
git commit -m "Initial commit: Smart Healthcare Application"
```

## Step 3: Create GitHub Repository

1. Go to https://github.com
2. Click the "+" icon → "New repository"
3. Repository name: `smart-healthcare` (or your choice)
4. Description: "Smart Healthcare Management System"
5. Choose Public or Private
6. **DO NOT** check "Initialize with README" (we already have files)
7. Click "Create repository"

## Step 4: Push to GitHub

After creating the repository, GitHub will show you commands. Run these:

```bash
git remote add origin https://github.com/YOUR_USERNAME/smart-healthcare.git
git branch -M main
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Alternative: Using GitHub Desktop

1. Download GitHub Desktop: https://desktop.github.com
2. Sign in with your GitHub account
3. File → Add Local Repository
4. Select your project folder
5. Commit changes
6. Publish repository

---

**Note**: Make sure you've configured Git user name and email before committing!


