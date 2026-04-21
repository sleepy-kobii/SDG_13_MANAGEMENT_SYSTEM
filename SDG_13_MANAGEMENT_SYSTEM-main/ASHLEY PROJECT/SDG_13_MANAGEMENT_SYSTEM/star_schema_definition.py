"""
STAR SCHEMA DESIGN FOR SDG 13 CLIMATE ACTION ANALYTICS

This module provides the Star Schema architecture for analyzing climate action data.
The schema separates analytics queries from transaction operations, enabling:
- Fast analytical queries
- Trend analysis
- Drill-down capabilities (Year → Month → Day)
- Climate impact reporting
- User engagement metrics
"""

# ============================================================================
# FACT TABLES (Measurable Events)
# ============================================================================

FACT_TABLE_CLIMATE_ACTIONS = """
CREATE TABLE IF NOT EXISTS fact_climate_actions (
    action_id INT AUTO_INCREMENT PRIMARY KEY,
    date_id INT NOT NULL,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    impact_type_id INT NOT NULL,
    
    -- Measurements (facts)
    carbon_reduction_kg DECIMAL(10, 2),
    energy_saved_kwh DECIMAL(10, 2),
    trees_planted INT,
    people_reached INT,
    
    -- Status tracking
    action_status VARCHAR(20),  -- pending, completed, cancelled
    action_count INT DEFAULT 1,
    
    -- Timestamps
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Foreign Keys
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (user_id) REFERENCES dim_user(user_id),
    FOREIGN KEY (category_id) REFERENCES dim_category(category_id),
    FOREIGN KEY (impact_type_id) REFERENCES dim_impact_type(impact_type_id),
    
    -- Indexes for fast queries
    INDEX idx_date_id (date_id),
    INDEX idx_user_id (user_id),
    INDEX idx_category_id (category_id),
    INDEX idx_impact_type_id (impact_type_id),
    INDEX idx_action_status (action_status),
    INDEX idx_composite (date_id, category_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

FACT_TABLE_USER_ENGAGEMENT = """
CREATE TABLE IF NOT EXISTS fact_user_engagement (
    engagement_id INT AUTO_INCREMENT PRIMARY KEY,
    date_id INT NOT NULL,
    user_id INT NOT NULL,
    
    -- Engagement metrics
    ideas_created INT DEFAULT 0,
    ideas_shared INT DEFAULT 0,
    goals_set INT DEFAULT 0,
    goals_completed INT DEFAULT 0,
    actions_completed INT DEFAULT 0,
    community_posts INT DEFAULT 0,
    
    -- Session tracking
    session_duration_minutes INT,
    features_used SET('ideas', 'actions', 'goals', 'carbon_tracker', 'community'),
    
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (user_id) REFERENCES dim_user(user_id),
    
    INDEX idx_date_id (date_id),
    INDEX idx_user_id (user_id),
    INDEX idx_composite (date_id, user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

FACT_TABLE_COMMUNITY_IMPACT = """
CREATE TABLE IF NOT EXISTS fact_community_impact (
    impact_id INT AUTO_INCREMENT PRIMARY KEY,
    date_id INT NOT NULL,
    community_id INT NOT NULL,
    impact_type_id INT NOT NULL,
    
    -- Community metrics
    total_members INT,
    active_members INT,
    total_carbon_reduced_kg DECIMAL(12, 2),
    total_energy_saved_kwh DECIMAL(12, 2),
    community_score INT,
    
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (community_id) REFERENCES dim_community(community_id),
    FOREIGN KEY (impact_type_id) REFERENCES dim_impact_type(impact_type_id),
    
    INDEX idx_date_id (date_id),
    INDEX idx_community_id (community_id),
    INDEX idx_composite (date_id, community_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

# ============================================================================
# DIMENSION TABLES (Context/Attributes)
# ============================================================================

DIM_TABLE_DATE = """
CREATE TABLE IF NOT EXISTS dim_date (
    date_id INT PRIMARY KEY AUTO_INCREMENT,
    date_value DATE NOT NULL UNIQUE,
    
    -- Year-Month-Day breakdown
    year INT NOT NULL,
    quarter INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day INT NOT NULL,
    day_of_week INT NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    
    -- Week and fiscal
    week_of_year INT NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_holiday BOOLEAN DEFAULT FALSE,
    
    -- ISO week for international compliance
    iso_year INT,
    iso_week INT,
    
    INDEX idx_date_value (date_value),
    INDEX idx_year_month (year, month),
    INDEX idx_year_quarter (year, quarter)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

DIM_TABLE_USER = """
CREATE TABLE IF NOT EXISTS dim_user (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    user_key VARCHAR(64) UNIQUE NOT NULL,  -- Reference to OLTP users table
    username VARCHAR(64) NOT NULL,
    
    -- User demographics
    country VARCHAR(50),
    city VARCHAR(50),
    region VARCHAR(50),
    climate_focus VARCHAR(100),
    
    -- User status
    user_status VARCHAR(20),  -- active, inactive, suspended
    registration_date DATE,
    last_active_date DATE,
    
    -- User segment
    user_segment VARCHAR(50),  -- eg: climate_champion, engaged, casual
    contribution_level VARCHAR(20),  -- low, medium, high
    
    -- Attributes for drill-down
    age_group VARCHAR(20),
    experience_level VARCHAR(20),  -- beginner, intermediate, expert
    
    INDEX idx_user_key (user_key),
    INDEX idx_username (username),
    INDEX idx_user_segment (user_segment),
    INDEX idx_country (country)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

DIM_TABLE_CATEGORY = """
CREATE TABLE IF NOT EXISTS dim_category (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_key VARCHAR(32) UNIQUE NOT NULL,
    category_name VARCHAR(100) NOT NULL,
    
    -- Category hierarchy
    parent_category VARCHAR(50),
    category_type VARCHAR(50),  -- eg: renewable, communities, carbon
    
    -- Category attributes
    sdg_goal VARCHAR(50),  -- SDG 13
    impact_focus VARCHAR(100),
    difficulty_level VARCHAR(20),  -- easy, medium, hard
    
    INDEX idx_category_key (category_key),
    INDEX idx_category_name (category_name),
    INDEX idx_category_type (category_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

DIM_TABLE_IMPACT_TYPE = """
CREATE TABLE IF NOT EXISTS dim_impact_type (
    impact_type_id INT PRIMARY KEY AUTO_INCREMENT,
    impact_type_key VARCHAR(50) UNIQUE NOT NULL,
    impact_name VARCHAR(100) NOT NULL,
    
    -- Impact classification
    impact_category VARCHAR(50),  -- carbon, energy, nature, community
    measurement_unit VARCHAR(50),  -- kg, kWh, trees, people
    conversion_factor DECIMAL(10, 4),  -- for comparing different units
    
    -- Impact attributes
    is_quantifiable BOOLEAN,
    is_positive BOOLEAN DEFAULT TRUE,
    
    INDEX idx_impact_key (impact_type_key),
    INDEX idx_impact_category (impact_category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

DIM_TABLE_COMMUNITY = """
CREATE TABLE IF NOT EXISTS dim_community (
    community_id INT PRIMARY KEY AUTO_INCREMENT,
    community_key VARCHAR(64) UNIQUE NOT NULL,
    community_name VARCHAR(100) NOT NULL,
    
    -- Location
    country VARCHAR(50),
    state VARCHAR(50),
    city VARCHAR(50),
    
    -- Community attributes
    community_type VARCHAR(50),  -- school, workplace, neighborhood
    focus_area VARCHAR(100),
    establishment_date DATE,
    
    -- Status
    community_status VARCHAR(20),  -- active, inactive
    member_count INT,
    
    INDEX idx_community_key (community_key),
    INDEX idx_community_name (community_name),
    INDEX idx_country_city (country, city)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

# ============================================================================
# AGGREGATE/SUMMARY TABLES (Pre-calculated for Performance)
# ============================================================================

SUMMARY_TABLE_DAILY = """
CREATE TABLE IF NOT EXISTS summary_daily_metrics (
    summary_id INT AUTO_INCREMENT PRIMARY KEY,
    date_id INT NOT NULL,
    
    -- Daily metrics
    total_actions_completed INT DEFAULT 0,
    total_carbon_reduced_kg DECIMAL(12, 2) DEFAULT 0,
    total_energy_saved_kwh DECIMAL(12, 2) DEFAULT 0,
    total_trees_planted INT DEFAULT 0,
    total_users_active INT DEFAULT 0,
    new_users INT DEFAULT 0,
    
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    INDEX idx_date_id (date_id),
    UNIQUE KEY unique_daily_summary (date_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

SUMMARY_TABLE_MONTHLY = """
CREATE TABLE IF NOT EXISTS summary_monthly_metrics (
    summary_id INT AUTO_INCREMENT PRIMARY KEY,
    year INT NOT NULL,
    month INT NOT NULL,
    
    -- Monthly aggregates
    total_actions_completed INT DEFAULT 0,
    total_carbon_reduced_kg DECIMAL(12, 2) DEFAULT 0,
    total_energy_saved_kwh DECIMAL(12, 2) DEFAULT 0,
    total_trees_planted INT DEFAULT 0,
    total_users_active INT DEFAULT 0,
    new_users INT DEFAULT 0,
    total_communities INT DEFAULT 0,
    
    created_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_year_month (year, month),
    UNIQUE KEY unique_monthly_summary (year, month)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

# ============================================================================
# SCHEMA INSTALLATION SCRIPT
# ============================================================================

def get_schema_creation_script():
    """Return all schema creation statements as a single string."""
    return f"""
    -- Create Dimension Tables First
    {DIM_TABLE_DATE}
    {DIM_TABLE_USER}
    {DIM_TABLE_CATEGORY}
    {DIM_TABLE_IMPACT_TYPE}
    {DIM_TABLE_COMMUNITY}
    
    -- Create Fact Tables
    {FACT_TABLE_CLIMATE_ACTIONS}
    {FACT_TABLE_USER_ENGAGEMENT}
    {FACT_TABLE_COMMUNITY_IMPACT}
    
    -- Create Summary Tables
    {SUMMARY_TABLE_DAILY}
    {SUMMARY_TABLE_MONTHLY}
    """

# ============================================================================
# EXPORT
# ============================================================================

__all__ = [
    'FACT_TABLE_CLIMATE_ACTIONS',
    'FACT_TABLE_USER_ENGAGEMENT',
    'FACT_TABLE_COMMUNITY_IMPACT',
    'DIM_TABLE_DATE',
    'DIM_TABLE_USER',
    'DIM_TABLE_CATEGORY',
    'DIM_TABLE_IMPACT_TYPE',
    'DIM_TABLE_COMMUNITY',
    'SUMMARY_TABLE_DAILY',
    'SUMMARY_TABLE_MONTHLY',
    'get_schema_creation_script'
]
