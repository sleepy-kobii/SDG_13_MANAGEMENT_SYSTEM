# Star Schema Implementation Guide

## 📊 Star Schema for SDG 13 Analytics

Your new Star Schema enables **drill-down analysis** with complete tracking capabilities:

```
Year 2024 
  ↓ (drill down)
Quarter Q1, Q2, Q3, Q4
  ↓ (drill down)
Month (January, February, March...)
  ↓ (drill down)
Day (2024-01-15, 2024-01-16...)
  ↓ (drill down)
User & Category breakdown
```

---

## 📁 New Files Created

### 1. **star_schema_definition.py** (400+ lines)
**Purpose**: Define all Star Schema tables
**Contains**:
- 3 Fact Tables (what gets measured)
- 5 Dimension Tables (context/attributes)
- 2 Summary Tables (pre-aggregated data)
- Complete SQL creation statements

**Tables**:
```
FACT TABLES:
├── fact_climate_actions      (central events)
├── fact_user_engagement      (user activity)
└── fact_community_impact     (community metrics)

DIMENSION TABLES:
├── dim_date                  (year→quarter→month→day)
├── dim_user                  (user attributes)
├── dim_category              (action categories)
├── dim_impact_type           (carbon, energy, trees, people)
└── dim_community             (community information)

SUMMARY TABLES:
├── summary_daily_metrics     (aggregated daily)
└── summary_monthly_metrics   (aggregated monthly)
```

### 2. **etl_star_schema.py** (500+ lines)
**Purpose**: Load data from OLTP to Star Schema (ETL)
**Contains**:
- DateDimensionManager (populate with year→month→day)
- UserDimensionManager (load users)
- CategoryDimensionManager (load categories)
- ImpactTypeDimensionManager (load impact types)
- ClimatActionFactLoader (load facts)
- ETLOrchestrator (run complete pipeline)

**Key Classes**:
- `ETLOrchestrator`: Orchestrate entire ETL process
- `DateDimensionManager`: Create drill-down date dimension
- All managers populate their respective dimensions

### 3. **analytics_queries.py** (600+ lines)
**Purpose**: Pre-built analytical queries with drill-down
**Contains**:
- 4-level drill-down queries (Year→Quarter→Month→Day)
- Category analysis
- User engagement analysis
- Trend analysis
- Top performers
- Growth tracking
- Dashboard summary

**Key Methods**:
```python
.get_yearly_summary()           # Level 1
.get_quarterly_summary(year)    # Level 2
.get_monthly_summary(year, q)   # Level 3
.get_daily_summary(year, m)     # Level 4
.get_impact_by_category()       # Category analysis
.get_top_users()                # Top performers
.get_monthly_trend()            # Trend analysis
.get_dashboard_summary()        # Complete summary
```

### 4. **STAR_SCHEMA_GUIDE.md** (This File)
**Purpose**: Guide for using the Star Schema

---

## 🚀 Quick Start: Setup Star Schema

### Step 1: Initialize Schema (Create Tables)
```python
from star_schema_definition import get_schema_creation_script
from database_layer import DatabaseConnection, DatabaseRepository

# Initialize connection first
DatabaseConnection.initialize(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="",
    database="sdg13"
)

# Create all tables
from etl_star_schema import initialize_star_schema
initialize_star_schema()
```

### Step 2: Run ETL (Load Data)
```python
from etl_star_schema import ETLOrchestrator
from datetime import datetime

# Run ETL pipeline
orchestrator = ETLOrchestrator()
orchestrator.run_full_etl(
    start_date=datetime(2020, 1, 1),
    end_date=datetime.now()
)

# This will:
# 1. Populate dim_date (all dates 2020-now)
# 2. Load dim_user (from OLTP users)
# 3. Load dim_category (categories)
# 4. Load dim_impact_type (impact types)
# 5. Load fact_climate_actions (from completed items)
```

### Step 3: Run Analytics
```python
from analytics_queries import AnalyticsQueries

analytics = AnalyticsQueries()

# Get yearly summary
yearly = analytics.get_yearly_summary()
# Output: [
#   {'year': 2024, 'total_actions': 150, 'total_carbon_kg': 5000.00, ...}
#   {'year': 2023, 'total_actions': 89, 'total_carbon_kg': 3200.00, ...}
# ]

# Drill into 2024 quarterly
quarterly = analytics.get_quarterly_summary(2024)
# Output: [
#   {'quarter': 1, 'total_actions': 45, 'total_carbon_kg': 1500.00, ...}
#   {'quarter': 2, 'total_actions': 38, 'total_carbon_kg': 1200.00, ...}
#   ...
# ]

# Get dashboard summary
dashboard = analytics.get_dashboard_summary(2024)
# Output: Complete summary with all key metrics
```

---

## 📊 Star Schema Architecture

### Fact Tables (Central - What Gets Measured)

#### 1. **fact_climate_actions**
Measures climate action events
```
- action_id (unique key)
- date_id → dimension
- user_id → dimension
- category_id → dimension
- impact_type_id → dimension
- carbon_reduction_kg (FACT)
- energy_saved_kwh (FACT)
- trees_planted (FACT)
- people_reached (FACT)
```

#### 2. **fact_user_engagement**
Measures user activity
```
- engagement_id
- date_id → dimension
- user_id → dimension
- ideas_created (FACT)
- goals_completed (FACT)
- session_duration_minutes (FACT)
```

#### 3. **fact_community_impact**
Measures community-level impact
```
- impact_id
- date_id → dimension
- community_id → dimension
- impact_type_id → dimension
- total_carbon_reduced_kg (FACT)
- total_members (FACT)
```

### Dimension Tables (Context - Who/What/When/Where)

#### 1. **dim_date** (Year→Quarter→Month→Day Drill-Down)
```
- date_id (key)
- date_value (2024-03-15)
- year (2024)
- quarter (1)
- month (3)
- day (15)
- day_name (Friday)
- week_of_year (12)
- is_weekend (False)
```

**Enables drill-down**: 2024 → Q1 → March → 2024-03-15

#### 2. **dim_user**
```
- user_id (key)
- username
- user_segment (climate_champion, engaged, casual)
- registration_date
- country, city, region
- user_status (active, inactive)
```

#### 3. **dim_category**
```
- category_id (key)
- category_name (Renewable Energy)
- category_type (renewable, communities, carbon)
- difficulty_level (easy, medium, hard)
```

#### 4. **dim_impact_type**
```
- impact_type_id (key)
- impact_name (Carbon Reduction)
- impact_category (carbon, energy, nature, community)
- measurement_unit (kg, kWh, trees, people)
```

#### 5. **dim_community**
```
- community_id (key)
- community_name
- country, state, city
- community_type (school, workplace, neighborhood)
- establishment_date
```

---

## 🔄 Data Flow: OLTP → Star Schema

```
OLTP Database (Operational)
├── users
├── user_actions
├── user_goals
├── completed_items
└── user_suggestions
        ↓ (ETL Process)
        ↓
Star Schema (Analytics)
├── fact_climate_actions
├── fact_user_engagement
├── fact_community_impact
├── dim_date
├── dim_user
├── dim_category
├── dim_impact_type
├── dim_community
├── summary_daily_metrics
└── summary_monthly_metrics
        ↓
Analytics Queries
├── Yearly trends
├── Monthly trends
├── User rankings
├── Category comparison
└── Dashboard summaries
```

---

## 📈 Example Analytics Queries

### 1. Year-over-Year Comparison
```python
analytics = AnalyticsQueries()
yearly = analytics.get_yearly_summary()

# Output:
# 2024: 450 actions, 15,000 kg CO2, 2,500 users
# 2023: 320 actions, 10,500 kg CO2, 1,800 users
# Growth: 40% more actions, 43% more CO2 reduction
```

### 2. Drill Into Q1 2024
```python
quarterly = analytics.get_quarterly_summary(2024)

# Output:
# Q1: 110 actions, 3,800 kg CO2
# Q2: 115 actions, 4,200 kg CO2
# Q3: 120 actions, 4,100 kg CO2
# Q4: 105 actions, 2,900 kg CO2
```

### 3. Drill Into January 2024
```python
monthly = analytics.get_monthly_summary(2024, 1)

# Output:
# 2024-01-01 (Monday): 12 actions, 420 kg CO2
# 2024-01-02 (Tuesday): 15 actions, 530 kg CO2
# ...
```

### 4. Category Performance
```python
by_category = analytics.get_impact_by_category(2024)

# Output:
# Renewable Energy: 150 actions, 6000 kg CO2, avg 40 kg per action
# Carbon Ideas: 120 actions, 4500 kg CO2, avg 37.5 kg per action
# Communities: 80 actions, 2000 kg CO2, avg 25 kg per action
# Identifies most effective category!
```

### 5. Top Users (Rankings)
```python
top_users = analytics.get_top_users(5, 2024)

# Output:
# 1. john_eco: 85 actions, 3,200 kg CO2 reduced
# 2. jane_green: 72 actions, 2,900 kg CO2 reduced
# 3. climate_warrior: 65 actions, 2,400 kg CO2 reduced
# ...
```

### 6. Trend Analysis (Monthly)
```python
trend = analytics.get_monthly_trend(2024)

# Output:
# January: 38 actions, 1,200 kg CO2, 150 users
# February: 42 actions, 1,450 kg CO2, 165 users ← Growing!
# March: 45 actions, 1,620 kg CO2, 180 users ← Growing!
# Shows positive trend!
```

---

## 💾 Database Architecture (Updated)

```
OPERATIONAL DB (OLTP)
├── users (register, login, profile)
├── user_actions (daily transactions)
├── user_goals (day-to-day operations)
└── completed_items (current state)
    
ANALYTICS DB (OLAP - Star Schema)
├── fact_climate_actions (What happened)
├── fact_user_engagement (User activity)
├── fact_community_impact (Community metrics)
├── dim_date (When - drill by year→month→day)
├── dim_user (Who - user attributes)
├── dim_category (What - action types)
├── dim_impact_type (How - impact measurement)
└── dim_community (Where - location)
```

---

## 🎯 Use Cases Enabled

### 1. **Executive Dashboard**
```
Total Impact: 15,000 kg CO2 reduced YTD
Active Users: 2,500
Top Category: Renewable Energy
Trend: +40% vs last year
```

### 2. **Climate Champion Recognition**
```
Top 10 users by CO2 reduction
Rank #1: john_eco (3,200 kg)
Special badge: Climate Champion
Public recognition: Yes
```

### 3. **Category Strategy**
```
Most effective: Renewable Energy (40 kg per action)
Least effective: Communities (25 kg per action)
Recommendation: Focus on Renewable initiatives
```

### 4. **Time-Based Analysis**
```
Best month: March 2024 (1,620 kg CO2)
Worst month: December 2024 (900 kg CO2)
Seasonal pattern: Summer > Winter
Recommendation: Summer campaigns
```

### 5. **User Segment Analysis**
```
Climate Champions: 8 users, avg 400 kg each
Engaged: 150 users, avg 85 kg each
Casual: 2,342 users, avg 5 kg each
Focus area: Convert Casual → Engaged
```

### 6. **Community Comparison**
```
School A: 45 members, 2,000 kg CO2
School B: 32 members, 1,200 kg CO2
School A is 67% more effective
Best practice: Study School A's approach
```

---

## 📝 Implementation Checklist

- [ ] Install new modules
- [ ] Run `initialize_star_schema()` (creates tables)
- [ ] Run `ETLOrchestrator.run_full_etl()` (loads data)
- [ ] Test queries with `AnalyticsQueries`
- [ ] Create dashboard using query results
- [ ] Schedule regular ETL runs (daily/weekly)
- [ ] Monitor ETL performance
- [ ] Add new analytics queries as needed

---

## ⚡ Performance Tips

1. **Index Strategy**: All dimension tables are indexed
2. **Aggregation**: summary_daily_metrics pre-aggregates data
3. **Query Optimization**: Use pre-built queries (already optimized)
4. **Update Strategy**: Run ETL nightly to keep data fresh
5. **Archive**: Archive old data if database grows too large

---

## 🔗 Integration with Existing Code

```python
# In your dashboard or reporting screen
from analytics_queries import AnalyticsQueries

analytics = AnalyticsQueries()

# Get summary for dashboard
summary = analytics.get_dashboard_summary(year=2024)

# Display on UI
carbon_reduced = summary['summary']['total_carbon_kg']
users_active = summary['summary']['total_users']
top_category = summary['by_category'][0]['category_name']

# Update dashboard labels
self.carbon_label.configure(text=f"{carbon_reduced:.0f} kg")
self.users_label.configure(text=str(users_active))
self.category_label.configure(text=top_category)
```

---

## 🎓 Learning Resources

1. **Star Schema Basics**
   - Fact tables (measurable events)
   - Dimension tables (context/attributes)
   - Drill-down analysis

2. **ETL Process**
   - Extract data from OLTP
   - Transform to dimensional format
   - Load into Star Schema

3. **Analytics**
   - Slice and dice data
   - Trend analysis
   - Comparative analysis

---

**Your system now has both:**
- ✅ **OLTP** (Operational) - Fast transactions
- ✅ **OLAP** (Analytical) - Drill-down insights

This is **enterprise-grade analytics architecture**! 🎉
