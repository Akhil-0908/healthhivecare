# Steps to View MongoDB Data in Tabular Form

## Method 1: Using Python Script (Easiest - No Installation Needed)

### Step-by-Step:

1. **Open Terminal/Command Prompt**
   - Press `Win + R`, type `cmd` or `powershell`, press Enter
   - Or open PowerShell/Command Prompt from Start Menu

2. **Navigate to Project Directory**
   ```bash
   cd C:\Akhil\kbn\kbn
   ```

3. **Run the View Script**
   ```bash
   python backend\view_doctors.py
   ```

4. **View the Table**
   - You'll see a formatted table with all doctors
   - Columns: No., Name, Email, Specialty, Rating

### Additional Options:

**View with Full Details:**
```bash
python backend\view_doctors.py --all
```

**View Specific Doctor:**
```bash
python backend\view_doctors.py --email james.wilson@smarthealthcare.com
```

**View as JSON:**
```bash
python backend\view_doctors.py --json
```

---

## Method 2: Using MongoDB Compass (Best GUI - Visual Table View)

### Step-by-Step:

1. **Download MongoDB Compass**
   - Go to: https://www.mongodb.com/try/download/compass
   - Download the Windows installer
   - Run the installer and follow the setup wizard

2. **Open MongoDB Compass**
   - Launch from Start Menu or Desktop shortcut

3. **Connect to MongoDB**
   - In the connection string field, enter: `mongodb://localhost:27017`
   - Click "Connect" button

4. **Select Database**
   - In the left sidebar, click on `smarthealthcare` database

5. **Select Collection**
   - Click on `doctors` collection

6. **View in Table Format**
   - Click the "Table" view icon (looks like a grid/table)
   - Or click "Documents" tab to see document view
   - You can see all fields in columns

7. **Filter/Search**
   - Use the filter bar at the top to search
   - Example: `{specialty: "Neurology"}` to filter by specialty
   - Example: `{rating: {$gt: 4.8}}` to find doctors with rating > 4.8

8. **View Document Details**
   - Click on any row to see full document details
   - Edit directly if needed

---

## Method 3: Using MongoDB Shell (mongosh)

### Step-by-Step:

1. **Open Terminal/Command Prompt**

2. **Connect to MongoDB**
   ```bash
   mongosh mongodb://localhost:27017
   ```

3. **Switch to Database**
   ```javascript
   use smarthealthcare
   ```

4. **View in Table-like Format**
   ```javascript
   db.doctors.find().pretty()
   ```

5. **View Specific Fields Only (More Table-like)**
   ```javascript
   db.doctors.find({}, {name: 1, email: 1, specialty: 1, rating: 1, _id: 0}).pretty()
   ```

6. **Exit**
   ```javascript
   exit
   ```

---

## Quick Reference Commands

### Python Script Commands:
```bash
# Basic table view
python backend\view_doctors.py

# Full details
python backend\view_doctors.py --all

# Specific doctor
python backend\view_doctors.py --email <email>

# JSON format
python backend\view_doctors.py --json

# Verify (grouped by specialty)
python backend\verify_doctors.py
```

### MongoDB Shell Commands:
```javascript
// View all doctors
db.doctors.find().pretty()

// View as table (specific fields)
db.doctors.find({}, {name: 1, email: 1, specialty: 1, rating: 1, phone: 1, _id: 0}).pretty()

// Count total
db.doctors.countDocuments()

// Filter by specialty
db.doctors.find({specialty: "Cardiology"}).pretty()

// Sort by rating
db.doctors.find().sort({rating: -1}).pretty()
```

---

## Recommended: Quick Start

**Fastest way to see table:**
```bash
cd C:\Akhil\kbn\kbn
python backend\view_doctors.py
```

**Best visual experience:**
1. Install MongoDB Compass
2. Connect to `mongodb://localhost:27017`
3. Open `smarthealthcare` → `doctors` collection
4. Click "Table" view

---

## Troubleshooting

**If Python script doesn't work:**
- Make sure you're in the correct directory: `C:\Akhil\kbn\kbn`
- Check MongoDB is running
- Verify Python is installed: `python --version`

**If MongoDB Compass can't connect:**
- Make sure MongoDB is running
- Check connection string: `mongodb://localhost:27017`
- Verify MongoDB is on port 27017

**If mongosh doesn't work:**
- Make sure MongoDB Shell is installed
- Try: `mongosh --version` to check installation

