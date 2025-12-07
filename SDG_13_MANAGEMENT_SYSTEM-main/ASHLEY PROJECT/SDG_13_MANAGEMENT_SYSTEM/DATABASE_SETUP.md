# SDG 13 Climate Action Management System - Database Setup Guide

## ✅ Database Successfully Configured!

Your Climate Action Hub is now connected to MySQL database via XAMPP.

## 📊 Database Information

- **Database Name:** `climate_action_hub`
- **Host:** 127.0.0.1 (localhost)
- **Port:** 3306
- **User:** root
- **Password:** (empty - default XAMPP)

## 🗃️ Database Tables

1. **users** - Stores user accounts (username, password, email)
2. **user_suggestions** - Climate action ideas and suggestions
3. **user_actions** - Action plans created by users
4. **user_goals** - User climate goals and targets
5. **completed_items** - Completed actions and achievements

## 🚀 How to Run the Application

1. **Make sure XAMPP is running:**
   - Open XAMPP Control Panel
   - Start **MySQL** service
   - Apache is NOT required (this is a desktop app)

2. **Run the application:**
   ```
   python proceed_page.py
   ```
   or
   ```
   python signup.py
   ```

## 🔧 Database Management

### View Database in phpMyAdmin:
1. Make sure Apache and MySQL are running in XAMPP
2. Open browser: http://localhost/phpmyadmin
3. Click on `climate_action_hub` database
4. You can view/edit all tables there

### Reset Database:
If you need to reset the database, run:
```
python setup_database.py
```

## 📦 Required Python Packages

Already installed:
- customtkinter
- Pillow (PIL)
- mysql-connector-python
- pandas

To install all requirements:
```
pip install -r requirements.txt
```

## ⚠️ Troubleshooting

### Error: "Unable to connect to MySQL"
- Make sure XAMPP MySQL is running
- Check XAMPP Control Panel - MySQL should show "Running"
- Verify port 3306 is not blocked by firewall

### Error: "Access denied for user 'root'"
- Default XAMPP MySQL password is empty
- If you changed it, update `data_manager.py` or set environment variable:
  ```
  set CLIMATE_DB_PASSWORD=your_password
  ```

## 🌍 Features

- User registration and authentication
- Action plans management
- Climate goals tracking
- Community suggestions
- Progress tracking
- Completed tasks history

---

**All set! Your application is ready to use with MySQL database! 🎉**
