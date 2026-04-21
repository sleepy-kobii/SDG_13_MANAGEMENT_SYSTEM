# QUICK START GUIDE - SDG 13 System Refactoring

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Setup Environment

1. Copy `.env.example` to `.env`
2. Update values with your database credentials
3. Never commit `.env` to version control

## Step 3: Test the New Modules

```bash
# Test configuration
python -c "from config_settings import config; print(f'DB Host: {config.DB_HOST}')"

# Test security module
python -c "from security_module import PasswordHasher; print('✓ Password hashing works')"

# Test exceptions
python -c "from exceptions import ValidationError; print('✓ Exceptions module works')"

# Test logger
python -c "from logger_module import setup_logging; logger = setup_logging(); logger.info('✓ Logging works')"
```

## Step 4: Run Tests

```bash
# Run all tests
pytest test_examples.py -v

# Run with coverage
pytest test_examples.py --cov=security_module --cov=database_layer
```

## Step 5: Migrate Your Existing Code

### Option A: Gradual Migration (Recommended)

1. Keep current `signin.py`, `signup.py` working
2. Start using `UserService` for new registrations
3. Update one feature module at a time
4. Test thoroughly before removing old code

### Option B: Complete Rewrite

1. Backup current database
2. Create all new modules
3. Test new system completely
4. Deploy new system

## Example: Update signup.py

### OLD (Current):
```python
from data_manager import register_user

def on_create_click():
    try:
        register_user(username, password, email)
    except:
        messagebox.showerror("Error", "Registration failed")
```

### NEW (Using Services):
```python
from user_service import UserService
from exceptions import ValidationError

user_service = UserService()

def on_create_click():
    try:
        user = user_service.register_user(username, email, password)
        messagebox.showinfo("Success", "Account created!")
    except ValidationError as e:
        messagebox.showerror("Validation Error", str(e))
    except Exception as e:
        logger.error(f"Registration error: {e}")
        messagebox.showerror("Error", "Registration failed. Try again later.")
```

## Module Structure

```
New modules created:

✓ config_settings.py      - Configuration management
✓ security_module.py      - Password hashing & validation
✓ exceptions.py           - Custom exceptions
✓ logger_module.py        - Logging setup
✓ database_layer.py       - Database connections & repositories
✓ user_service.py         - User business logic
✓ test_examples.py        - Unit tests
✓ requirements.txt        - Python dependencies
✓ .env.example           - Environment template
✓ .gitignore             - Git ignore rules
```

## Next Steps

1. **Week 1**: Test new modules and understand them
2. **Week 2**: Integrate UserService into signin/signup
3. **Week 3**: Create content services for ideas/actions/goals
4. **Week 4**: Create tests for all services
5. **Week 5**: Migrate database schema
6. **Week 6**: Full testing and deployment

## Common Issues

### Issue: "bcrypt not installed"
**Solution:**
```bash
pip install bcrypt
```

### Issue: "mysql.connector not found"
**Solution:**
```bash
pip install mysql-connector-python
```

### Issue: "Connection pool not initialized"
**Solution:**
```python
from database_layer import DatabaseConnection
from config_settings import config

DatabaseConnection.initialize(
    host=config.DB_HOST,
    port=config.DB_PORT,
    user=config.DB_USER,
    password=config.DB_PASSWORD,
    database=config.DB_NAME
)
```

### Issue: Tests failing
**Solution:**
```bash
# Make sure your database is running
# Check .env file has correct credentials
# Run: pytest test_examples.py -v
```

## Performance Tips

1. **Database Pool**: Reuse connections (already done in database_layer.py)
2. **Caching**: Store frequently accessed data
3. **Logging Level**: Set to WARNING in production
4. **Indexes**: Add indexes to frequently searched columns

## Security Checklist

- [ ] Install bcrypt for password hashing
- [ ] Create .env file with database credentials
- [ ] Never commit .env to git
- [ ] Use parameterized queries (database_layer.py does this)
- [ ] Validate all user input (security_module.py does this)
- [ ] Hash passwords before storing (PasswordHasher does this)
- [ ] Use HTTPS in production
- [ ] Keep dependencies updated

## Need Help?

Review the IMPROVEMENT_PLAN.md file for detailed explanations of:
- Security improvements
- Database design
- Testing strategy
- Complete implementation plan
