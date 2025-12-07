"""Show all users and their renewable idea counts"""
from data_manager import _connection
import pandas as pd

with _connection() as conn:
    # Get all users
    users_df = pd.read_sql("SELECT username FROM users", conn)
    print("All users in database:")
    print(users_df)
    
    # Get renewable ideas per user
    query = """
        SELECT u.username, COUNT(s.id) as renewable_count
        FROM users u
        LEFT JOIN user_suggestions s ON u.id = s.user_id AND s.bucket = 'renewable_energy'
        GROUP BY u.username
        ORDER BY renewable_count DESC
    """
    stats_df = pd.read_sql(query, conn)
    print("\nRenewable ideas per user:")
    print(stats_df)
