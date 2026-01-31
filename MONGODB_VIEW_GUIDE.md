# How to View MongoDB Data

This guide shows you different ways to view the doctors data stored in MongoDB.

## Method 1: Using Python Script (Easiest)

### View as Table
```bash
python backend/view_doctors.py
```
or
```bash
python backend/view_doctors.py --table
```

### View All Doctors with Full Details
```bash
python backend/view_doctors.py --all
```

### View Specific Doctor by Email
```bash
python backend/view_doctors.py --email james.wilson@smarthealthcare.com
```

### View as JSON
```bash
python backend/view_doctors.py --json
```

### Verify Database
```bash
python backend/verify_doctors.py
```

---

## Method 2: Using MongoDB Compass (GUI Tool - Recommended)

MongoDB Compass is a free GUI tool for viewing and managing MongoDB data.

### Installation
1. Download from: https://www.mongodb.com/try/download/compass
2. Install and open MongoDB Compass

### Connect to Database
1. Open MongoDB Compass
2. Connection String: `mongodb://localhost:27017`
3. Click "Connect"

### View Data
1. Select database: `smarthealthcare`
2. Select collection: `doctors`
3. You'll see all doctors in a nice table format
4. Click on any document to see full details

### Features in Compass
- View data in table or document view
- Filter and search documents
- Edit documents directly
- View indexes
- Run queries

---

## Method 3: Using MongoDB Shell (mongosh)

### Installation
MongoDB Shell is included with MongoDB installation, or download separately:
https://www.mongodb.com/try/download/shell

### Connect and View
```bash
# Connect to MongoDB
mongosh mongodb://localhost:27017

# Switch to your database
use smarthealthcare

# View all doctors
db.doctors.find().pretty()

# Count doctors
db.doctors.countDocuments()

# Find specific doctor
db.doctors.findOne({email: "james.wilson@smarthealthcare.com"})

# Find by specialty
db.doctors.find({specialty: "Neurology"}).pretty()

# Find doctors with rating > 4.8
db.doctors.find({rating: {$gt: 4.8}}).pretty()

# Sort by name
db.doctors.find().sort({name: 1}).pretty()

# Exit
exit
```

### Useful MongoDB Shell Commands
```javascript
// Show all collections
show collections

// Show all databases
show dbs

// Count documents
db.doctors.countDocuments()

// Find with projection (only show specific fields)
db.doctors.find({}, {name: 1, email: 1, specialty: 1, rating: 1}).pretty()

// Find one document
db.doctors.findOne()

// Limit results
db.doctors.find().limit(5).pretty()

// Skip and limit (pagination)
db.doctors.find().skip(0).limit(10).pretty()
```

---

## Method 4: Using Command Line (mongoexport)

Export data to JSON file:
```bash
mongoexport --uri="mongodb://localhost:27017" --db=smarthealthcare --collection=doctors --out=doctors_export.json --pretty
```

---

## Quick Reference

### Connection Details
- **URI**: `mongodb://localhost:27017`
- **Database**: `smarthealthcare`
- **Collection**: `doctors`

### Environment Variables
You can also set these in a `.env` file:
```
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=smarthealthcare
```

### Common Queries

**View all doctors:**
```javascript
db.doctors.find().pretty()
```

**Find by specialty:**
```javascript
db.doctors.find({specialty: "Cardiology"}).pretty()
```

**Find by rating:**
```javascript
db.doctors.find({rating: {$gte: 4.8}}).pretty()
```

**Search by name:**
```javascript
db.doctors.find({name: /Wilson/i}).pretty()
```

**Get specific fields only:**
```javascript
db.doctors.find({}, {name: 1, email: 1, specialty: 1, rating: 1}).pretty()
```

---

## Troubleshooting

### MongoDB not running?
```bash
# Check if MongoDB is running
# Windows: Check Services or Task Manager
# Or try to connect - if it fails, MongoDB is not running
```

### Connection refused?
- Make sure MongoDB is running on port 27017
- Check firewall settings
- Verify connection string

### Can't find data?
- Verify database name: `smarthealthcare`
- Verify collection name: `doctors`
- Run verification script: `python backend/verify_doctors.py`

