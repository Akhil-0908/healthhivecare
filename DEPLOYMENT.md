# Deployment Guide for Smart Healthcare Application

This guide will help you deploy your Smart Healthcare Flask application to various cloud platforms.

## Prerequisites

1. **MongoDB Database**: You need a MongoDB database (local or cloud)
   - Free options: MongoDB Atlas (https://www.mongodb.com/cloud/atlas)
   - Or use a local MongoDB instance

2. **Git Repository**: Your code should be in a Git repository (GitHub, GitLab, etc.)

3. **Environment Variables**: Prepare the following environment variables:
   - `SECRET_KEY` - Flask secret key (generate a random string)
   - `JWT_SECRET_KEY` - JWT secret key (generate a random string)
   - `MONGO_URI` - MongoDB connection string
   - `MONGO_DB_NAME` - Database name (default: smarthealthcare)
   - `PORT` - Port number (usually set by platform)
   - `CORS_ORIGINS` - Allowed CORS origins (your frontend URL)

---

## Deployment Options

### Option 1: Render (Recommended - Free Tier Available)

**Steps:**

1. **Sign up** at https://render.com

2. **Create a new Web Service**:
   - Connect your GitHub repository
   - Select "Web Service"
   - Choose your repository

3. **Configure the service**:
   - **Name**: smart-healthcare (or your preferred name)
   - **Environment**: Python 3
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `cd backend && python app.py`
   - **Root Directory**: Leave empty (or set to root)

4. **Set Environment Variables**:
   ```
   SECRET_KEY=your-secret-key-here
   JWT_SECRET_KEY=your-jwt-secret-key-here
   JWT_EXPIRES_HOURS=24
   MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   MONGO_DB_NAME=smarthealthcare
   CORS_ORIGINS=https://your-app.onrender.com
   FLASK_DEBUG=False
   PORT=10000
   ```

5. **Deploy**: Click "Create Web Service"

6. **Get your URL**: Your app will be available at `https://your-app-name.onrender.com`

---

### Option 2: Railway

**Steps:**

1. **Sign up** at https://railway.app

2. **Create a new project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Configure the service**:
   - Railway will auto-detect Python
   - Set **Start Command**: `cd backend && python app.py`

4. **Add MongoDB**:
   - Click "New" → "Database" → "Add MongoDB"
   - Railway will provide connection string automatically

5. **Set Environment Variables**:
   - Click on your service → Variables tab
   - Add all required environment variables

6. **Deploy**: Railway will automatically deploy

7. **Get your URL**: Railway provides a public URL automatically

---

### Option 3: Heroku

**Steps:**

1. **Install Heroku CLI**: https://devcenter.heroku.com/articles/heroku-cli

2. **Login to Heroku**:
   ```bash
   heroku login
   ```

3. **Create a new app**:
   ```bash
   heroku create your-app-name
   ```

4. **Add MongoDB**:
   ```bash
   heroku addons:create mongolab:sandbox
   ```
   Or use MongoDB Atlas and set `MONGO_URI` manually

5. **Set Environment Variables**:
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set JWT_SECRET_KEY=your-jwt-secret-key
   heroku config:set MONGO_URI=your-mongodb-uri
   heroku config:set MONGO_DB_NAME=smarthealthcare
   heroku config:set CORS_ORIGINS=https://your-app.herokuapp.com
   heroku config:set FLASK_DEBUG=False
   ```

6. **Deploy**:
   ```bash
   git push heroku main
   ```

7. **Open your app**:
   ```bash
   heroku open
   ```

---

### Option 4: PythonAnywhere

**Steps:**

1. **Sign up** at https://www.pythonanywhere.com

2. **Upload your files**:
   - Use the Files tab to upload your project
   - Or use Git: `git clone https://github.com/your-repo.git`

3. **Set up virtual environment**:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 myenv
   pip install -r backend/requirements.txt
   ```

4. **Create a Web App**:
   - Go to Web tab
   - Click "Add a new web app"
   - Choose Flask
   - Set source code directory to your project root
   - Set WSGI file to: `backend/app.py`

5. **Set Environment Variables**:
   - Edit WSGI file to add:
   ```python
   import os
   os.environ['SECRET_KEY'] = 'your-secret-key'
   os.environ['MONGO_URI'] = 'your-mongodb-uri'
   # ... other variables
   ```

6. **Reload**: Click the reload button

---

## MongoDB Setup (MongoDB Atlas - Free)

1. **Sign up** at https://www.mongodb.com/cloud/atlas

2. **Create a cluster** (Free tier M0)

3. **Create a database user**:
   - Database Access → Add New Database User
   - Remember username and password

4. **Whitelist IP addresses**:
   - Network Access → Add IP Address
   - For deployment: Add `0.0.0.0/0` (allows all IPs)

5. **Get connection string**:
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your database user password
   - Example: `mongodb+srv://username:password@cluster.mongodb.net/`

6. **Use this as your `MONGO_URI`**

---

## Environment Variables Reference

Create a `.env` file locally (don't commit it to Git):

```env
# Flask Configuration
SECRET_KEY=your-very-secret-key-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-this-in-production
JWT_EXPIRES_HOURS=24
PORT=5000
FLASK_DEBUG=False

# MongoDB Configuration
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGO_DB_NAME=smarthealthcare

# CORS Configuration (your frontend URL)
CORS_ORIGINS=https://your-deployed-app.com
```

**Generate Secret Keys:**
```python
import secrets
print(secrets.token_hex(32))  # Use this for SECRET_KEY and JWT_SECRET_KEY
```

---

## Testing Your Deployment

1. **Health Check**: Visit `https://your-app-url.com/api/health`
   - Should return: `{"status": "OK", "db": "OK", "message": "Smart Healthcare API running"}`

2. **Test Registration**: Try registering a new user

3. **Test Login**: Try logging in with credentials

4. **Test Admin Dashboard**: Login as admin and check user management

---

## Troubleshooting

### Database Connection Issues
- Check MongoDB connection string
- Verify IP whitelist (for MongoDB Atlas)
- Check database user credentials

### Static Files Not Loading
- Verify `static_folder='../'` in app.py
- Check file paths are correct

### CORS Errors
- Update `CORS_ORIGINS` to match your frontend URL
- Check CORS configuration in app.py

### Port Issues
- Most platforms set PORT automatically
- Don't hardcode port numbers

---

## Post-Deployment Checklist

- [ ] Environment variables set correctly
- [ ] MongoDB connection working
- [ ] Health check endpoint responding
- [ ] User registration working
- [ ] User login working
- [ ] Admin dashboard accessible
- [ ] Static files loading correctly
- [ ] CORS configured for frontend
- [ ] SSL/HTTPS enabled (automatic on most platforms)

---

## Support

For issues, check:
- Application logs on your deployment platform
- MongoDB Atlas logs
- Browser console for frontend errors
- Network tab for API errors

---

**Good luck with your deployment! 🚀**

