# Smart Healthcare Application

A comprehensive healthcare management system built with Flask and MongoDB, featuring user registration, doctor management, appointment booking, and admin dashboard.

## Features

- 👤 **User Management**: Complete user registration with detailed information
- 👨‍⚕️ **Doctor Management**: Doctor profiles, specialties, and availability
- 📅 **Appointment Booking**: Book appointments with queue management
- 🔐 **Admin Dashboard**: Complete system administration
- 📋 **Queue Management**: Real-time patient queue tracking
- 💊 **Prescription Management**: Digital prescription system

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: MongoDB
- **Authentication**: JWT (JSON Web Tokens)
- **Frontend**: HTML, CSS, JavaScript

## Project Structure

```
kbn/
├── backend/           # Flask backend application
│   ├── app.py        # Main Flask application
│   ├── routes/       # API routes
│   ├── models/       # Data models
│   └── services/     # Business logic
├── static/           # Static files (CSS, JS)
├── *.html           # Frontend pages
└── Procfile         # Deployment configuration
```

## Getting Started

### Prerequisites

- Python 3.11+
- MongoDB (local or MongoDB Atlas)
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/smart-healthcare.git
   cd smart-healthcare
   ```

2. **Set up virtual environment**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Set up environment variables**
   - Create a `.env` file in the `backend/` directory
   - Copy the format from `.env.example` (if exists)
   - Set your MongoDB URI and secret keys

5. **Start MongoDB**
   - Local: Start MongoDB service
   - Cloud: Use MongoDB Atlas connection string

6. **Run the application**
   ```bash
   cd backend
   python app.py
   ```

7. **Access the application**
   - Main app: http://localhost:5000
   - Admin dashboard: http://localhost:5000/admin.html
   - API health: http://localhost:5000/api/health

## Environment Variables

Create a `.env` file with:

```env
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=smarthealthcare
CORS_ORIGINS=http://localhost:8000
FLASK_DEBUG=True
PORT=5000
```

Generate secret keys using:
```bash
python generate_secrets.py
```

## Deployment

See `DEPLOYMENT.md` for detailed deployment instructions.

Quick deploy to Render.com:
1. Push code to GitHub
2. Connect to Render.com
3. Set environment variables
4. Deploy!

See `QUICK_DEPLOY.md` for step-by-step guide.

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/auth/register-doctor` - Register doctor

### Doctors
- `GET /api/booking/doctors` - Get all doctors

### Appointments
- `POST /api/booking/book` - Book appointment
- `GET /api/booking/appointments` - Get user appointments

### Admin
- `GET /api/admin/users` - Get all users (admin only)
- `GET /api/admin/statistics` - Get system statistics

## Scripts

- `backend/view_users.py` - View users in database
- `backend/view_doctors.py` - View doctors in database
- `generate_secrets.py` - Generate secure secret keys

## Documentation

- `DEPLOYMENT.md` - Complete deployment guide
- `QUICK_DEPLOY.md` - Quick deployment guide
- `DOCTOR_REGISTRATION_GUIDE.md` - Doctor registration guide

## License

This project is for educational purposes.

## Support

For issues or questions, please open an issue on GitHub.

---

**Built with ❤️ for Smart Healthcare**


