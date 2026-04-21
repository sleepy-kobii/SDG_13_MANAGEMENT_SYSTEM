# SDG 13 Climate Action Management System

> **Final Project for Advanced Computer Programming**  
> Batangas State University – Alangilan Campus  
> College of Informatics and Computing Sciences

---

## 📋 Project Overview

The **SDG 13 Climate Action Management System** is a desktop application developed in Python that empowers users to track and manage their personal climate action initiatives. It aligns with **United Nations Sustainable Development Goal 13: Climate Action**, promoting awareness and enabling individuals to contribute to combating climate change.

---

## ✅ Project Requirements Compliance

### 1. Core Functionality (CRUD Operations)

| Operation | Implementation | File(s) |
|-----------|----------------|---------|
| **Create** | Users can register accounts, add action plans, goals, and climate ideas | `signup.py`, `action_plans.py`, `user_goals.py`, `add_idea.py` |
| **Read** | View user profile, dashboard stats, categories, and completed items | `dashboard.py`, `home.py`, `profile.py`, `completed.py` |
| **Update** | Edit user email, modify existing entries | `profile.py`, `update_content.py` |
| **Delete** | Remove action plans, goals, and user-created content | `delete_content.py`, `user_goals.py` |

**Key Functions in `data_manager.py`:**
```python
# CREATE
register_user(username, password, email)
add_action_plan(username, title, description)
add_goal(username, title, description, target_date)
add_category_idea(username, bucket, title, description)

# READ
get_user_profile(username)
list_user_content(username)
get_user_stats(username)

# UPDATE
update_user_email(username, email)
update_item(username, bucket, item_id, updates)

# DELETE
delete_items(username, targets)
delete_goal(username, item_id)
```

---

### 2. Data Handling (Database Integration)

**Database:** MySQL (via XAMPP)  
**Database Name:** `sdg13`

**Tables Created:**
| Table | Purpose |
|-------|---------|
| `users` | Stores user accounts (username, password, email) |
| `user_suggestions` | Climate ideas across categories |
| `user_actions` | Action plans created by users |
| `user_goals` | User-defined climate goals |
| `completed_items` | Archived completed actions/goals |

**Connection Configuration (`db_connector.py`):**
```python
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "sdg13"
}
```

**Data Manager Features (`data_manager.py`):**
- Lazy initialization (creates database/tables on first use)
- Context manager for safe connections
- Pandas DataFrames for efficient data handling
- Parameterized queries to prevent SQL injection

---

### 3. Graphical User Interface (GUI)

**Framework:** CustomTkinter (modern Tkinter wrapper)

**UI Features:**
- Clean, card-based design with rounded corners
- Purple (#7b2cbf) theme representing sustainability
- Responsive layouts that adapt to window resizing
- Slide-out navigation menu
- Scrollable content areas
- Modal dialogs for data entry

**Main Screens:**
| Screen | File | Purpose |
|--------|------|---------|
| Proceed Page | `proceed_page.py` | Landing/welcome screen |
| Sign Up | `signup.py` | New user registration |
| Login | `loginn.py` | User authentication |
| Dashboard | `dashboard.py` | Main navigation hub |
| Home Hub | `home.py` | Stats overview & management |
| Categories | `categories.py` | Browse climate action areas |
| Profile | `profile.py` | User settings & activity stats |
| Action Plans | `action_plans.py` | Manage climate initiatives |
| Goals | `user_goals.py` | Track personal targets |
| Completed | `completed.py` | View achievements |

---

### 4. Error Handling

**Implemented Error Handling:**

```python
# User input validation (signup.py)
def sign_up(self):
    if not username or not email or not password:
        messagebox.showerror("Invalid", "All fields are required")
        return
    if not self.is_valid_email(email):
        messagebox.showerror("Invalid", "Please enter a valid email address")
        return

# Database error handling (data_manager.py)
try:
    register_user(username, password, email)
except IntegrityError:
    raise ValueError("Username already exists")
except Error as e:
    raise RuntimeError("Unable to connect to MySQL")

# Defensive UI loading (home.py)
try:
    stats = get_user_stats(username)
except Exception as exc:
    stats = {"renewable": 0, "communities": 0, ...}  # Fallback
```

**Types of Errors Handled:**
- Empty/invalid form inputs
- Database connection failures
- Duplicate username registration
- Missing user accounts
- File not found (script navigation)

---

### 5. Modular Code Structure

**Project Organization:**
```
SDG_13_MANAGEMENT_SYSTEM/
│
├── db_connector.py      # Database connection utilities
├── data_manager.py      # All CRUD operations & business logic
│
├── proceed_page.py      # Entry point / landing screen
├── signup.py            # User registration
├── loginn.py            # User authentication
│
├── dashboard.py         # Main dashboard
├── home.py              # Home hub with stats
├── profile.py           # User profile management
│
├── categories.py        # Climate action categories
├── carbon_footprint.py  # Carbon reduction ideas
├── communities.py       # Community initiatives
├── greener_planet.py    # Environmental ideas
├── climate_solutions.py # Climate solutions
├── energy_efficiency.py # Energy saving tips
├── plant_trees.py       # Tree planting initiatives
├── recycle_reduce_reuse.py # Recycling ideas
│
├── action_plans.py      # Action plan management
├── user_goals.py        # Goal tracking
├── completed.py         # Completed items view
│
├── add_idea.py          # Generic idea creation form
├── update_content.py    # Edit existing entries
├── delete_content.py    # Remove entries
│
└── data/                # Local data storage (if needed)
```

**Code Organization Principles:**
- Each screen is a separate module
- Shared logic centralized in `data_manager.py`
- Consistent `launch()` function pattern for navigation
- Class-based UI components extending `ctk.CTk`

---

### 6. Documentation & Comments

**Docstrings Example (`data_manager.py`):**
```python
def get_user_profile(username: str) -> Optional[Dict]:
    """Return full profile data plus all user content buckets.

    The result is shaped specifically for the GUI code so that each
    bucket key (suggestions, actions, goals, completed) contains a list
    of plain dictionaries.
    """
```

**Inline Comments Example (`dashboard.py`):**
```python
# Pull profile so we can show stored email if not passed in.
profile = get_user_profile(username) or {}
self.email = email or profile.get("email", "")

# Card‑style frame for dashboard content
main_card = ctk.CTkFrame(self.container, width=400, height=660, ...)

# Button to open the side navigation menu
menu_btn = ctk.CTkButton(header, text="☰", command=self.toggle_menu)
```

---

### 7. Sustainable Development Goal (SDG) Integration

## 🌍 SDG 13: Climate Action

> *"Take urgent action to combat climate change and its impacts"*

**How This Project Aligns with SDG 13:**

| SDG 13 Target | Project Feature |
|---------------|-----------------|
| Climate awareness | Educational categories explaining climate issues |
| Individual action | Personal action plans and goal tracking |
| Community engagement | Community groups feature for collective action |
| Carbon reduction | Carbon footprint ideas and tracking |
| Sustainable practices | Renewable energy, recycling, tree planting modules |

**Categories Aligned with SDG 13:**
1. 🍃 **Reducing Carbon Footprints** – Track personal emissions reduction
2. 👥 **Empowering Communities** – Connect with local climate groups
3. 🌎 **Building a Greener Planet** – Environmental improvement ideas
4. 💡 **Climate Solutions** – Innovative approaches to climate challenges

---

### 8. Python Concepts Implemented

| Concept | Usage Example |
|---------|---------------|
| **Object-Oriented Programming** | Classes for each screen (`DashboardApp`, `ProfileApp`, etc.) |
| **Inheritance** | All screens inherit from `ctk.CTk` |
| **Modules & Imports** | Separate files for each feature |
| **Exception Handling** | try/except blocks throughout |
| **Context Managers** | `with _connection() as conn:` for DB |
| **Type Hints** | `def launch(script: str, *args: str) -> None` |
| **Lambda Functions** | `command=lambda: self.open_screen()` |
| **List Comprehensions** | Data processing in `data_manager.py` |
| **Dictionaries** | Configuration, user profiles, stats |
| **String Formatting** | f-strings for dynamic UI text |
| **Decorators** | `@contextmanager` for connections |
| **Default Arguments** | `def add_goal(..., target_date=None)` |

---

### 9. Programming Language

✅ **Python 3** (tested with Python 3.14)

**Required Libraries:**
```
customtkinter
mysql-connector-python
pandas
Pillow
```

**Install Dependencies:**
```bash
pip install customtkinter mysql-connector-python pandas Pillow
```

---

### 10. How to Run

1. **Start XAMPP** and ensure MySQL is running

2. **Install dependencies:**
   ```bash
   pip install customtkinter mysql-connector-python pandas Pillow
   ```

3. **Run the application:**
   ```bash
   python proceed_page.py
   ```

4. **Create an account** and start tracking your climate actions!

---

## 🎯 Key Features Summary

- ✅ User registration and authentication
- ✅ Personal dashboard with activity stats
- ✅ Create, track, and complete climate action plans
- ✅ Set and achieve sustainability goals
- ✅ Browse climate action categories
- ✅ Add ideas for renewable energy, recycling, communities
- ✅ Update and delete your entries
- ✅ Profile management with email updates
- ✅ Clean, modern GUI with intuitive navigation

---

## 👨‍💻 Developer

**Student Name:** [Your Name]  
**Course:** Advanced Computer Programming  
**Institution:** Batangas State University – Alangilan Campus  
**Date:** December 2025

---

## 📚 References

- [UN Sustainable Development Goals](https://sdgs.un.org/goals)
- [SDG 13: Climate Action](https://sdgs.un.org/goals/goal13)
- [CustomTkinter Documentation](https://customtkinter.tomschimansky.com/)
- [MySQL Connector Python](https://dev.mysql.com/doc/connector-python/en/)

---

*This project demonstrates practical application of Python programming concepts while promoting environmental awareness and individual climate action.*
