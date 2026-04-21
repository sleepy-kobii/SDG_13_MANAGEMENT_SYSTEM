"""
ETL (Extract, Transform, Load) for Star Schema

Transforms data from OLTP (operational) database to OLAP (analytics) Star Schema.
This enables drill-down analysis: Year → Quarter → Month → Day
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from database_layer import DatabaseConnection, DatabaseRepository

logger = logging.getLogger(__name__)


class DateDimensionManager:
    """Populate dim_date table for drill-down analysis."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    def populate_dates(self, start_date: datetime, end_date: datetime) -> int:
        """
        Populate date dimension with drill-down capabilities.
        
        Creates entries for every day in range with:
        - Year, Quarter, Month, Day breakdowns
        - Week of year
        - Day names and month names
        - Weekend/holiday flags
        
        Example drill-down path:
        2024 → Q1 → January → 2024-01-15 (Monday)
        """
        count = 0
        current_date = start_date
        
        query = """
            INSERT INTO dim_date 
            (date_value, year, quarter, month, month_name, day, day_of_week, 
             day_name, week_of_year, is_weekend, iso_year, iso_week)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        while current_date <= end_date:
            month_names = ["", "January", "February", "March", "April", "May", 
                          "June", "July", "August", "September", "October", 
                          "November", "December"]
            day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", 
                        "Friday", "Saturday", "Sunday"]
            
            quarter = (current_date.month - 1) // 3 + 1
            month_name = month_names[current_date.month]
            day_name = day_names[current_date.weekday()]
            is_weekend = current_date.weekday() >= 4  # Friday=4, Saturday=5, Sunday=6
            
            iso_cal = current_date.isocalendar()
            iso_year, iso_week = iso_cal[0], iso_cal[1]
            
            try:
                self.repo.execute(query, (
                    current_date.date(),
                    current_date.year,
                    quarter,
                    current_date.month,
                    month_name,
                    current_date.day,
                    current_date.weekday(),
                    day_name,
                    current_date.isocalendar()[1],
                    is_weekend,
                    iso_year,
                    iso_week
                ))
                count += 1
            except Exception as e:
                logger.error(f"Error inserting date {current_date}: {e}")
            
            current_date += timedelta(days=1)
        
        logger.info(f"Populated {count} dates in dim_date")
        return count
    
    def get_date_id(self, date_value: datetime) -> Optional[int]:
        """Get date_id for a specific date."""
        query = "SELECT date_id FROM dim_date WHERE date_value = %s"
        result = self.repo.fetch_one(query, (date_value.date(),))
        return result['date_id'] if result else None


class UserDimensionManager:
    """Populate dim_user from OLTP users table."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    def populate_users(self) -> int:
        """Load users from OLTP and populate dimension."""
        count = 0
        
        # Get all users from OLTP
        query_oltp = "SELECT id, username, email, created_at FROM users"
        users = self.repo.fetch_all(query_oltp)
        
        query_dim = """
            INSERT INTO dim_user 
            (user_key, username, registration_date, user_status, user_segment)
            VALUES (%s, %s, %s, %s, %s)
        """
        
        for user in users:
            segment = self._determine_segment(user)
            
            try:
                self.repo.execute(query_dim, (
                    str(user['id']),
                    user['username'],
                    user['created_at'],
                    'active',
                    segment
                ))
                count += 1
            except Exception as e:
                logger.error(f"Error loading user {user['username']}: {e}")
        
        logger.info(f"Loaded {count} users into dim_user")
        return count
    
    def _determine_segment(self, user: Dict) -> str:
        """Determine user segment based on activity."""
        # Could be enhanced with activity metrics
        return "engaged"


class CategoryDimensionManager:
    """Populate dim_category from application categories."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    def populate_categories(self) -> int:
        """Populate category dimension."""
        categories = [
            ("renewable_energy", "Renewable Energy", "renewable", "SDG 13"),
            ("communities", "Communities", "communities", "SDG 13"),
            ("carbon_ideas", "Carbon Footprint", "carbon", "SDG 13"),
            ("greener_planet", "Greener Planet", "greener", "SDG 13"),
            ("climate_solutions", "Climate Solutions", "solutions", "SDG 13"),
        ]
        
        query = """
            INSERT INTO dim_category 
            (category_key, category_name, category_type, sdg_goal)
            VALUES (%s, %s, %s, %s)
        """
        
        count = 0
        for key, name, type_, sdg in categories:
            try:
                self.repo.execute(query, (key, name, type_, sdg))
                count += 1
            except Exception as e:
                logger.error(f"Error loading category {key}: {e}")
        
        logger.info(f"Loaded {count} categories into dim_category")
        return count


class ImpactTypeDimensionManager:
    """Populate dim_impact_type."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    def populate_impact_types(self) -> int:
        """Populate impact type dimension."""
        impact_types = [
            ("carbon_reduced", "Carbon Reduction", "carbon", "kg", 1.0),
            ("energy_saved", "Energy Saved", "energy", "kWh", 1.0),
            ("trees_planted", "Trees Planted", "nature", "trees", 1.0),
            ("people_reached", "People Reached", "community", "people", 1.0),
        ]
        
        query = """
            INSERT INTO dim_impact_type 
            (impact_type_key, impact_name, impact_category, measurement_unit, conversion_factor)
            VALUES (%s, %s, %s, %s, %s)
        """
        
        count = 0
        for key, name, category, unit, factor in impact_types:
            try:
                self.repo.execute(query, (key, name, category, unit, factor))
                count += 1
            except Exception as e:
                logger.error(f"Error loading impact type {key}: {e}")
        
        logger.info(f"Loaded {count} impact types into dim_impact_type")
        return count


class ClimatActionFactLoader:
    """Load fact_climate_actions from OLTP actions/goals/completed items."""
    
    def __init__(self):
        self.repo = DatabaseRepository()
    
    def load_completed_actions(self) -> int:
        """Load completed actions into fact table."""
        count = 0
        
        # Get all completed items with relationships
        query_source = """
            SELECT 
                ci.id,
                ci.user_id,
                ci.completed_on,
                ci.title,
                ci.description,
                ci.source
            FROM completed_items ci
            WHERE ci.completed_on IS NOT NULL
        """
        
        completed_items = self.repo.fetch_all(query_source)
        
        date_manager = DateDimensionManager()
        
        query_fact = """
            INSERT INTO fact_climate_actions 
            (date_id, user_id, category_id, impact_type_id, action_status, action_count)
            VALUES (%s, %s, %s, %s, %s, 1)
        """
        
        for item in completed_items:
            date_id = date_manager.get_date_id(item['completed_on'])
            category_id = self._get_category_id(item['source'])
            impact_type_id = self._get_impact_type_id(item['source'])
            
            if date_id and category_id and impact_type_id:
                try:
                    self.repo.execute(query_fact, (
                        date_id,
                        item['user_id'],
                        category_id,
                        impact_type_id,
                        'completed'
                    ))
                    count += 1
                except Exception as e:
                    logger.error(f"Error loading action {item['id']}: {e}")
        
        logger.info(f"Loaded {count} climate actions into fact table")
        return count
    
    def _get_category_id(self, source: str) -> Optional[int]:
        """Map source to category_id."""
        mapping = {
            "renewable_energy": 1,
            "communities": 2,
            "carbon_ideas": 3,
            "greener_planet": 4,
            "climate_solutions": 5,
        }
        repo = DatabaseRepository()
        query = "SELECT category_id FROM dim_category WHERE category_key = %s"
        result = repo.fetch_one(query, (mapping.get(source, ""),))
        return result['category_id'] if result else None
    
    def _get_impact_type_id(self, source: str) -> Optional[int]:
        """Map source to impact_type_id."""
        mapping = {
            "renewable_energy": 2,  # energy_saved
            "communities": 4,       # people_reached
            "carbon_ideas": 1,      # carbon_reduced
            "greener_planet": 3,    # trees_planted
            "climate_solutions": 1, # carbon_reduced
        }
        repo = DatabaseRepository()
        query = "SELECT impact_type_id FROM dim_impact_type WHERE impact_type_key = %s"
        result = repo.fetch_one(query, (mapping.get(source, ""),))
        return result['impact_type_id'] if result else None


class ETLOrchestrator:
    """Orchestrate the complete ETL process."""
    
    def __init__(self):
        self.date_manager = DateDimensionManager()
        self.user_manager = UserDimensionManager()
        self.category_manager = CategoryDimensionManager()
        self.impact_manager = ImpactTypeDimensionManager()
        self.action_loader = ClimatActionFactLoader()
    
    def run_full_etl(self, start_date: datetime = None, end_date: datetime = None):
        """
        Run complete ETL pipeline.
        
        Order matters:
        1. Populate dimensions first (can't have foreign keys without them)
        2. Load facts that reference dimensions
        """
        if start_date is None:
            start_date = datetime(2020, 1, 1)
        if end_date is None:
            end_date = datetime.now()
        
        logger.info("=" * 60)
        logger.info("Starting ETL Process for Star Schema")
        logger.info("=" * 60)
        
        try:
            # Step 1: Load dimensions (no dependencies)
            logger.info("\n--- Step 1: Loading Dimensions ---")
            self.date_manager.populate_dates(start_date, end_date)
            self.user_manager.populate_users()
            self.category_manager.populate_categories()
            self.impact_manager.populate_impact_types()
            
            # Step 2: Load facts (depend on dimensions)
            logger.info("\n--- Step 2: Loading Facts ---")
            self.action_loader.load_completed_actions()
            
            logger.info("\n" + "=" * 60)
            logger.info("ETL Process Completed Successfully!")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"ETL Process Failed: {e}", exc_info=True)
            raise


def initialize_star_schema():
    """One-time initialization of star schema."""
    from star_schema_definition import get_schema_creation_script
    
    repo = DatabaseRepository()
    script = get_schema_creation_script()
    
    # Execute each statement
    for statement in script.split(';'):
        statement = statement.strip()
        if statement:
            try:
                repo.execute(statement)
                logger.info(f"Created table: {statement[:50]}...")
            except Exception as e:
                logger.warning(f"Table creation note: {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Initialize schema
    initialize_star_schema()
    
    # Run ETL
    orchestrator = ETLOrchestrator()
    orchestrator.run_full_etl()
