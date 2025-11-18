# Simple Energy Data Warehouse - Quick Setup Guide

## What You Get Tonight (30 minutes setup)

### 🎯 **Simplified Design**

- **2 schemas**: `staging` (raw data) + `main` (clean data)
- **4 main tables**: countries, energy_production, market_prices + staging tables
- **3 ready-to-use views**: renewable leaders, CO2 trends, energy mix
- **1 ETL script**: Loads your CSV files automatically

### 📋 **Quick Implementation Steps**

#### 1. Database Setup (5 minutes)

```sql
-- Option A: PostgreSQL (recommended)
CREATE DATABASE energy_db;

-- Option B: SQLite (even simpler - just a file)
-- No setup needed, just change connection string in Python

-- Run the schema
psql -d energy_db -f simple_energy_db.sql
```

#### 2. Python Setup (5 minutes)

```bash
pip install pandas sqlalchemy psycopg2-binary
# OR for SQLite: pip install pandas sqlalchemy
```

#### 3. Load Data (5 minutes)

```bash
# Update connection string in simple_etl.py (line 11)
# Then run:
python simple_etl.py
```

#### 4. Start Analyzing (15 minutes)

```sql
-- Top renewable countries
SELECT * FROM main.v_renewable_leaders WHERE year = 2023;

-- CO2 emission trends
SELECT * FROM main.v_co2_trends WHERE country_name = 'Germany';

-- Current energy mix
SELECT * FROM main.v_current_energy_mix LIMIT 10;
```

### 🔥 **What's Different from Complex Design**

| Complex (Previous) | Simple (Tonight)  |
| ------------------ | ----------------- |
| 5+ schemas         | 2 schemas         |
| 15+ tables         | 6 tables          |
| Star schema        | Flat tables       |
| Complex ETL        | One Python script |
| 2-3 hours setup    | 30 minutes        |

### 📊 **Ready-to-Use Queries**

```sql
-- 1. Renewable Energy Leaders
SELECT country_name, renewable_percentage, year
FROM main.v_renewable_leaders
WHERE year = 2023
ORDER BY renewable_percentage DESC;

-- 2. Energy Production Growth
SELECT
    country_name,
    year,
    total_electricity_twh,
    LAG(total_electricity_twh) OVER (PARTITION BY country_name ORDER BY year) as prev_year,
    ((total_electricity_twh - LAG(total_electricity_twh) OVER (PARTITION BY country_name ORDER BY year)) /
     LAG(total_electricity_twh) OVER (PARTITION BY country_name ORDER BY year) * 100) as growth_rate
FROM main.energy_production ep
JOIN main.countries c ON ep.country_id = c.country_id
WHERE year >= 2020;

-- 3. CO2 vs Renewable Correlation
SELECT
    country_name,
    year,
    renewable_percentage,
    co2_emissions_mt,
    (co2_emissions_mt / total_electricity_twh) as carbon_intensity
FROM main.energy_production ep
JOIN main.countries c ON ep.country_id = c.country_id
WHERE total_electricity_twh > 0 AND year = 2023
ORDER BY renewable_percentage DESC;

-- 4. Energy Mix Analysis
SELECT
    country_name,
    ROUND(solar_twh / total_electricity_twh * 100, 1) as solar_pct,
    ROUND(wind_twh / total_electricity_twh * 100, 1) as wind_pct,
    ROUND(hydro_twh / total_electricity_twh * 100, 1) as hydro_pct,
    ROUND(gas_twh / total_electricity_twh * 100, 1) as gas_pct,
    ROUND(coal_twh / total_electricity_twh * 100, 1) as coal_pct
FROM main.energy_production ep
JOIN main.countries c ON ep.country_id = c.country_id
WHERE year = 2023 AND total_electricity_twh > 50;
```

### 🚀 **Tonight's Dashboard Queries**

```sql
-- Executive Summary KPIs
SELECT
    'Global Summary' as metric,
    SUM(total_electricity_twh) as total_production_twh,
    AVG(renewable_percentage) as avg_renewable_pct,
    SUM(co2_emissions_mt) as total_co2_mt,
    COUNT(DISTINCT country_id) as countries_count
FROM main.energy_production
WHERE year = 2023;

-- Top 5 by Category
(SELECT 'Largest Producer' as category, country_name, total_electricity_twh as value
 FROM main.energy_production ep JOIN main.countries c ON ep.country_id = c.country_id
 WHERE year = 2023 ORDER BY total_electricity_twh DESC LIMIT 1)
UNION ALL
(SELECT 'Most Renewable', country_name, renewable_percentage
 FROM main.energy_production ep JOIN main.countries c ON ep.country_id = c.country_id
 WHERE year = 2023 AND total_electricity_twh > 50 ORDER BY renewable_percentage DESC LIMIT 1)
UNION ALL
(SELECT 'Highest CO2', country_name, co2_emissions_mt
 FROM main.energy_production ep JOIN main.countries c ON ep.country_id = c.country_id
 WHERE year = 2023 ORDER BY co2_emissions_mt DESC LIMIT 1);
```

### 💡 **Connection Examples**

#### PostgreSQL

```python
engine = create_engine("postgresql://username:password@localhost:5432/energy_db")
```

#### SQLite (No server needed!)

```python
engine = create_engine("sqlite:///energy_data.db")
```

#### MySQL

```python
engine = create_engine("mysql+pymysql://username:password@localhost:3306/energy_db")
```

### 🎯 **Tonight's Goals**

1. ✅ Get data loaded in 30 minutes
2. ✅ Run 5-10 analytical queries
3. ✅ Create basic charts/reports
4. ✅ Have foundation for tomorrow's expansion

### 🔄 **Tomorrow's Expansion Options**

- Add more countries/regions
- Include historical trends (pre-2020)
- Add calculated fields (efficiency ratios, etc.)
- Create automated reports
- Add data quality checks
- Expand to full star schema

**Start with this tonight, expand tomorrow! 🚀**
