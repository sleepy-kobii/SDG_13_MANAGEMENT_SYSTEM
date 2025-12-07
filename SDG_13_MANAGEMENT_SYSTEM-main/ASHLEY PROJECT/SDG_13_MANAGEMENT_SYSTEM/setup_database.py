"""
Setup script for Climate Action Hub MySQL Database
Run this script to initialize the database in XAMPP
"""

import mysql.connector
from mysql.connector import Error

# Database configuration
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""  # Default XAMPP password is empty
DB_NAME = "climate_action_hub"


def setup_database():
    """Create database and tables for the Climate Action Hub"""
    
    print("🌍 Climate Action Hub - Database Setup")
    print("=" * 50)
    
    try:
        # Connect to MySQL server (without database)
        print(f"\n📡 Connecting to MySQL at {DB_HOST}:{DB_PORT}...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Create database
        print(f"\n📦 Creating database '{DB_NAME}'...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✅ Database created successfully!")
        
        cursor.close()
        conn.close()
        
        # Connect to the newly created database
        print(f"\n🔌 Connecting to database '{DB_NAME}'...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Create tables
        print("\n📋 Creating tables...")
        
        tables = {
            "users": """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(64) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(128) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_username (username)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """,
            "user_suggestions": """
                CREATE TABLE IF NOT EXISTS user_suggestions (
                    id CHAR(32) PRIMARY KEY,
                    user_id INT NOT NULL,
                    bucket VARCHAR(32) NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    contact VARCHAR(120),
                    action_type VARCHAR(32),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT fk_suggestions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    INDEX idx_suggestions_user_bucket (user_id, bucket)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """,
            "user_actions": """
                CREATE TABLE IF NOT EXISTS user_actions (
                    id CHAR(32) PRIMARY KEY,
                    user_id INT NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT fk_actions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    INDEX idx_actions_user (user_id),
                    INDEX idx_actions_status (status)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """,
            "user_goals": """
                CREATE TABLE IF NOT EXISTS user_goals (
                    id CHAR(32) PRIMARY KEY,
                    user_id INT NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    status VARCHAR(20) NOT NULL DEFAULT 'active',
                    target_date DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT fk_goals_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    INDEX idx_goals_user (user_id),
                    INDEX idx_goals_status (status)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """,
            "completed_items": """
                CREATE TABLE IF NOT EXISTS completed_items (
                    id CHAR(32) PRIMARY KEY,
                    user_id INT NOT NULL,
                    related_id CHAR(32),
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    source VARCHAR(32) NOT NULL,
                    payload TEXT,
                    completed_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT fk_completed_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    INDEX idx_completed_user (user_id),
                    INDEX idx_completed_source (source)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        }
        
        for table_name, create_statement in tables.items():
            print(f"  ⚙️  Creating table '{table_name}'...")
            cursor.execute(create_statement)
            print(f"  ✅ Table '{table_name}' created!")
        
        conn.commit()
        
        # Verify tables
        print("\n🔍 Verifying tables...")
        cursor.execute("SHOW TABLES")
        tables_list = cursor.fetchall()
        print(f"  Found {len(tables_list)} tables:")
        for table in tables_list:
            print(f"    • {table[0]}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 50)
        print("✅ Database setup completed successfully!")
        print("=" * 50)
        print("\n📝 Database Configuration:")
        print(f"  Host: {DB_HOST}")
        print(f"  Port: {DB_PORT}")
        print(f"  Database: {DB_NAME}")
        print(f"  User: {DB_USER}")
        print("\n💡 You can now run your application!")
        
    except Error as e:
        print(f"\n❌ Error: {e}")
        print("\n⚠️  Make sure XAMPP MySQL is running!")
        print("   1. Open XAMPP Control Panel")
        print("   2. Start MySQL service")
        print("   3. Run this script again")
        return False
    
    return True


if __name__ == "__main__":
    setup_database()
