# Quick Deployment Guide

## Fastest Way: Render.com (Free)

### Step 1: Prepare MongoDB
1. Go to https://www.mongodb.com/cloud/atlas
2. Sign up (free)
3. Create a free cluster (M0)
4. Create database user (Database Access)
5. Whitelist IP: `0.0.0.0/0` (Network Access)
6. Get connection string (Connect → Connect your application)
7. Copy the connection string (replace `<password>` with your password)

### Step 2: Generate Secret Keys
```bash
python generate_secrets.py
```
Copy the generated keys.

### Step 3: Deploy to Render
1. Go to https://render.com
2. Sign up (free)
3. Click "New" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name**: smart-healthcare
   - **Environment**: Python 3
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `cd backend && python app.py`
6. Add Environment Variables:
   ```
   SECRET_KEY=<paste-generated-key>
   JWT_SECRET_KEY=<paste-generated-key>
   MONGO_URI=<paste-mongodb-connection-string>
   MONGO_DB_NAME=smarthealthcare
   CORS_ORIGINS=https://your-app-name.onrender.com
   FLASK_DEBUG=False
   PORT=10000
   ```
7. Click "Create Web Service"
8. Wait for deployment (5-10 minutes)
9. Your app will be live at: `https://your-app-name.onrender.com`

### Step 4: Test
- Visit: `https://your-app-name.onrender.com/api/health`
- Should see: `{"status": "OK", "db": "OK"}`

---

## Alternative: Railway.app (Also Free)

1. Go to https://railway.app
2. Sign up
3. "New Project" → "Deploy from GitHub"
4. Select your repository
5. Add MongoDB: "New" → "Database" → "MongoDB"
6. Set environment variables (same as above)
7. Set Start Command: `cd backend && python app.py`
8. Deploy automatically!

---

## Environment Variables Checklist

Before deploying, make sure you have:

- [ ] `SECRET_KEY` - Generated secret key
- [ ] `JWT_SECRET_KEY` - Generated secret key  
- [ ] `MONGO_URI` - MongoDB connection string
- [ ] `MONGO_DB_NAME` - Database name (smarthealthcare)
- [ ] `CORS_ORIGINS` - Your deployed app URL
- [ ] `FLASK_DEBUG` - Set to `False` for production
- [ ] `PORT` - Usually set automatically by platform

---

## Quick Commands

**Generate secret keys:**
```bash
python generate_secrets.py
```

**Test locally before deploying:**
```bash
cd backend
python app.py
```

**Check health endpoint:**
```bash
curl http://localhost:5000/api/health
```

---

## Need Help?

See `DEPLOYMENT.md` for detailed instructions for all platforms.

