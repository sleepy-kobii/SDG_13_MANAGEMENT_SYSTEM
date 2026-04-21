"""
ANALYTICS QUERIES FOR STAR SCHEMA

Pre-built analytical queries with drill-down capabilities:
Year → Quarter → Month → Day → User → Category
"""

from database_layer import DatabaseRepository
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class AnalyticsQueries:
    """Pre-built analytics queries for climate action dashboards."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    # ========================================================================
    # LEVEL 1: YEARLY DRILL-DOWN
    # ========================================================================
    
    def get_yearly_summary(self) -> List[Dict]:
        """
        Yearly Summary - Top level of drill-down
        Shows total impact by year
        """
        query = """
            SELECT 
                d.year,
                COUNT(fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                COUNT(DISTINCT fca.user_id) as active_users,
                ROUND(SUM(COALESCE(fca.carbon_reduction_kg, 0)) / COUNT(DISTINCT fca.user_id), 2) as avg_carbon_per_user
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            GROUP BY d.year
            ORDER BY d.year DESC
        """
        return self.repo.fetch_all(query)
    
    # ========================================================================
    # LEVEL 2: QUARTERLY DRILL-DOWN (Drill into specific year)
    # ========================================================================
    
    def get_quarterly_summary(self, year: int) -> List[Dict]:
        """
        Quarterly Summary - Drill into a specific year
        Shows impact by quarter
        """
        query = """
            SELECT 
                d.year,
                d.quarter,
                CONCAT('Q', d.quarter, ' ', d.year) as quarter_name,
                COUNT(fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                COUNT(DISTINCT fca.user_id) as active_users
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            WHERE d.year = %s
            GROUP BY d.year, d.quarter
            ORDER BY d.quarter
        """
        return self.repo.fetch_all(query, (year,))
    
    # ========================================================================
    # LEVEL 3: MONTHLY DRILL-DOWN (Drill into specific quarter)
    # ========================================================================
    
    def get_monthly_summary(self, year: int, quarter: int) -> List[Dict]:
        """
        Monthly Summary - Drill into a specific quarter
        Shows impact by month
        """
        query = """
            SELECT 
                d.year,
                d.month,
                d.month_name,
                COUNT(fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                COUNT(DISTINCT fca.user_id) as active_users
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            WHERE d.year = %s AND d.quarter = %s
            GROUP BY d.year, d.month, d.month_name
            ORDER BY d.month
        """
        return self.repo.fetch_all(query, (year, quarter))
    
    # ========================================================================
    # LEVEL 4: DAILY DRILL-DOWN (Drill into specific month)
    # ========================================================================
    
    def get_daily_summary(self, year: int, month: int) -> List[Dict]:
        """
        Daily Summary - Drill into a specific month
        Shows impact by day
        """
        query = """
            SELECT 
                d.date_value,
                d.day_name,
                COUNT(fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                COUNT(DISTINCT fca.user_id) as active_users
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            WHERE d.year = %s AND d.month = %s
            GROUP BY d.date_value, d.day_name
            ORDER BY d.date_value
        """
        return self.repo.fetch_all(query, (year, month))
    
    # ========================================================================
    # CATEGORY ANALYSIS (By Type of Climate Action)
    # ========================================================================
    
    def get_impact_by_category(self, year: int = None) -> List[Dict]:
        """
        Impact by Category
        Shows which climate actions have most impact
        """
        query = """
            SELECT 
                c.category_name,
                c.category_type,
                COUNT(fca.action_id) as action_count,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                COUNT(DISTINCT fca.user_id) as unique_users,
                ROUND(SUM(COALESCE(fca.carbon_reduction_kg, 0)) / COUNT(fca.action_id), 2) as avg_carbon_per_action
            FROM fact_climate_actions fca
            JOIN dim_category c ON fca.category_id = c.category_id
            JOIN dim_date d ON fca.date_id = d.date_id
        """
        
        params = []
        if year:
            query += " WHERE d.year = %s"
            params.append(year)
        
        query += """
            GROUP BY c.category_id, c.category_name, c.category_type
            ORDER BY total_carbon_kg DESC
        """
        
        return self.repo.fetch_all(query, tuple(params))
    
    # ========================================================================
    # USER ENGAGEMENT ANALYSIS
    # ========================================================================
    
    def get_top_users(self, limit: int = 10, year: int = None) -> List[Dict]:
        """
        Top Contributing Users
        Shows most active users by carbon reduction
        """
        query = """
            SELECT 
                du.username,
                du.user_segment,
                COUNT(DISTINCT fca.action_id) as action_count,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                SUM(COALESCE(fca.people_reached, 0)) as total_people_reached
            FROM fact_climate_actions fca
            JOIN dim_user du ON fca.user_id = du.user_id
            JOIN dim_date d ON fca.date_id = d.date_id
        """
        
        params = []
        if year:
            query += " WHERE d.year = %s"
            params.append(year)
        
        query += f"""
            GROUP BY du.user_id, du.username, du.user_segment
            ORDER BY total_carbon_kg DESC
            LIMIT {limit}
        """
        
        return self.repo.fetch_all(query, tuple(params))
    
    # ========================================================================
    # USER SEGMENT ANALYSIS
    # ========================================================================
    
    def get_engagement_by_segment(self, year: int = None) -> List[Dict]:
        """
        Engagement by User Segment
        Compare different user groups
        """
        query = """
            SELECT 
                du.user_segment,
                COUNT(DISTINCT du.user_id) as total_users,
                COUNT(DISTINCT fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                ROUND(COUNT(DISTINCT fca.action_id) / COUNT(DISTINCT du.user_id), 2) as avg_actions_per_user,
                ROUND(SUM(COALESCE(fca.carbon_reduction_kg, 0)) / COUNT(DISTINCT du.user_id), 2) as avg_carbon_per_user
            FROM dim_user du
            LEFT JOIN fact_climate_actions fca ON du.user_id = fca.user_id
            LEFT JOIN dim_date d ON fca.date_id = d.date_id
        """
        
        params = []
        if year:
            query += " WHERE d.year = %s"
            params.append(year)
        
        query += """
            GROUP BY du.user_segment
            ORDER BY total_carbon_kg DESC
        """
        
        return self.repo.fetch_all(query, tuple(params))
    
    # ========================================================================
    # TREND ANALYSIS
    # ========================================================================
    
    def get_monthly_trend(self, year: int) -> List[Dict]:
        """
        Monthly Trend - Track progress through the year
        Shows carbon reduction trend month by month
        """
        query = """
            SELECT 
                d.month,
                d.month_name,
                COUNT(fca.action_id) as action_count,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                COUNT(DISTINCT fca.user_id) as unique_users,
                ROUND(SUM(COALESCE(fca.carbon_reduction_kg, 0)) / COUNT(DISTINCT fca.user_id), 2) as carbon_per_user
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            WHERE d.year = %s
            GROUP BY d.month, d.month_name
            ORDER BY d.month
        """
        return self.repo.fetch_all(query, (year,))
    
    def get_weekly_trend(self, year: int, month: int) -> List[Dict]:
        """
        Weekly Trend - Track progress through the month
        Shows carbon reduction trend week by week
        """
        query = """
            SELECT 
                d.week_of_year,
                DATE(d.date_value) as week_start,
                COUNT(fca.action_id) as action_count,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                COUNT(DISTINCT fca.user_id) as unique_users
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            WHERE d.year = %s AND d.month = %s
            GROUP BY d.week_of_year, DATE(d.date_value)
            ORDER BY d.week_of_year
        """
        return self.repo.fetch_all(query, (year, month))
    
    # ========================================================================
    # IMPACT EFFICIENCY
    # ========================================================================
    
    def get_most_efficient_categories(self, year: int = None) -> List[Dict]:
        """
        Most Efficient Categories - Carbon reduction per action
        Identifies which climate actions are most impactful
        """
        query = """
            SELECT 
                c.category_name,
                COUNT(fca.action_id) as total_actions,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                ROUND(SUM(COALESCE(fca.carbon_reduction_kg, 0)) / COUNT(fca.action_id), 2) as carbon_per_action,
                ROUND(SUM(COALESCE(fca.energy_saved_kwh, 0)) / COUNT(fca.action_id), 2) as energy_per_action
            FROM fact_climate_actions fca
            JOIN dim_category c ON fca.category_id = c.category_id
            JOIN dim_date d ON fca.date_id = d.date_id
        """
        
        params = []
        if year:
            query += " WHERE d.year = %s"
            params.append(year)
        
        query += """
            GROUP BY c.category_id, c.category_name
            HAVING COUNT(fca.action_id) >= 5
            ORDER BY carbon_per_action DESC
        """
        
        return self.repo.fetch_all(query, tuple(params))
    
    # ========================================================================
    # GROWTH ANALYSIS
    # ========================================================================
    
    def get_new_user_growth(self) -> List[Dict]:
        """
        New User Growth - Track user acquisition by month
        """
        query = """
            SELECT 
                YEAR(du.registration_date) as year,
                MONTH(du.registration_date) as month,
                COUNT(DISTINCT du.user_id) as new_users,
                COUNT(DISTINCT fca.action_id) as actions_by_new_users
            FROM dim_user du
            LEFT JOIN fact_climate_actions fca ON du.user_id = fca.user_id
            WHERE du.registration_date IS NOT NULL
            GROUP BY YEAR(du.registration_date), MONTH(du.registration_date)
            ORDER BY year DESC, month DESC
        """
        return self.repo.fetch_all(query)
    
    # ========================================================================
    # COMPREHENSIVE DASHBOARD SUMMARY
    # ========================================================================
    
    def get_dashboard_summary(self, year: int = None) -> Dict:
        """
        Get all key metrics for dashboard at a glance
        """
        params = []
        where_clause = ""
        if year:
            where_clause = " WHERE d.year = %s"
            params.append(year)
        
        # Overall metrics
        query = f"""
            SELECT 
                COUNT(DISTINCT fca.action_id) as total_actions,
                COUNT(DISTINCT fca.user_id) as total_users,
                SUM(COALESCE(fca.carbon_reduction_kg, 0)) as total_carbon_kg,
                SUM(COALESCE(fca.energy_saved_kwh, 0)) as total_energy_kwh,
                SUM(COALESCE(fca.trees_planted, 0)) as total_trees,
                SUM(COALESCE(fca.people_reached, 0)) as total_people_reached
            FROM fact_climate_actions fca
            JOIN dim_date d ON fca.date_id = d.date_id
            {where_clause}
        """
        
        result = self.repo.fetch_one(query, tuple(params))
        
        return {
            'summary': result,
            'by_category': self.get_impact_by_category(year),
            'top_users': self.get_top_users(5, year),
            'by_segment': self.get_engagement_by_segment(year)
        }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    analytics = AnalyticsQueries()
    
    # Yearly summary
    print("\n=== YEARLY SUMMARY ===")
    yearly = analytics.get_yearly_summary()
    for row in yearly:
        print(f"{row['year']}: {row['total_actions']} actions, "
              f"{row['total_carbon_kg']:.2f} kg CO2 reduced")
    
    # Monthly detail for 2024
    print("\n=== 2024 QUARTERLY ===")
    quarterly = analytics.get_quarterly_summary(2024)
    for row in quarterly:
        print(f"{row['quarter_name']}: {row['total_actions']} actions")
    
    # Top users
    print("\n=== TOP 5 USERS ===")
    top_users = analytics.get_top_users(5, 2024)
    for user in top_users:
        print(f"{user['username']}: {user['total_carbon_kg']:.2f} kg CO2")
    
    # Dashboard
    print("\n=== 2024 DASHBOARD SUMMARY ===")
    dashboard = analytics.get_dashboard_summary(2024)
    print(dashboard)
