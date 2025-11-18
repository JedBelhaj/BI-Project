-- Simple Energy Data Warehouse - SQLite Version
-- Quick implementation for tonight

-- 1. SIMPLE STAGING TABLES (Direct CSV Import)

-- Countries lookup table
CREATE TABLE countries (
    country_id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_name TEXT UNIQUE,
    country_code TEXT,
    region TEXT,
    is_major_economy BOOLEAN DEFAULT FALSE
);

-- CO2 Emissions (direct from CSV)
CREATE TABLE co2_raw (
    country TEXT,
    country_code TEXT,
    year INTEGER,
    co2_emissions INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Electricity Production (simplified)
CREATE TABLE electricity_raw (
    country TEXT,
    country_code TEXT,
    year INTEGER,
    solar REAL,
    wind REAL,
    hydro REAL,
    nuclear REAL,
    gas REAL,
    coal REAL,
    oil REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Gas Prices (simplified)
CREATE TABLE gas_prices_raw (
    price_date DATE,
    close_price REAL,
    volume INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Main Energy Production Table (Analytics Ready)
CREATE TABLE energy_production (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    country_id INTEGER,
    year INTEGER,
    
    -- Renewable Sources (TWh)
    solar_twh REAL DEFAULT 0,
    wind_twh REAL DEFAULT 0,
    hydro_twh REAL DEFAULT 0,
    
    -- Non-Renewable Sources (TWh)
    nuclear_twh REAL DEFAULT 0,
    gas_twh REAL DEFAULT 0,
    coal_twh REAL DEFAULT 0,
    oil_electricity_twh REAL DEFAULT 0,
    
    -- Calculated Fields
    total_electricity_twh REAL,
    renewable_electricity_twh REAL,
    renewable_percentage REAL,
    
    -- CO2 Data
    co2_emissions_mt REAL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (country_id) REFERENCES countries (country_id),
    UNIQUE(country_id, year)
);

-- Market Prices (Gas trends)
CREATE TABLE market_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    price_date DATE UNIQUE,
    gas_price_eur REAL,
    volume INTEGER,
    monthly_avg REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ANALYTICS VIEWS (Ready-to-use queries)

-- Top Renewable Countries
CREATE VIEW v_renewable_leaders AS
SELECT 
    c.country_name,
    e.year,
    e.renewable_percentage,
    e.renewable_electricity_twh,
    RANK() OVER (PARTITION BY e.year ORDER BY e.renewable_percentage DESC) as renewable_rank
FROM energy_production e
JOIN countries c ON e.country_id = c.country_id
WHERE e.year >= 2020;

-- CO2 Emissions Trends
CREATE VIEW v_co2_trends AS
SELECT 
    c.country_name,
    e.year,
    e.co2_emissions_mt,
    LAG(e.co2_emissions_mt) OVER (PARTITION BY c.country_id ORDER BY e.year) as prev_year_co2,
    CASE 
        WHEN LAG(e.co2_emissions_mt) OVER (PARTITION BY c.country_id ORDER BY e.year) IS NOT NULL 
        THEN ((e.co2_emissions_mt - LAG(e.co2_emissions_mt) OVER (PARTITION BY c.country_id ORDER BY e.year)) / 
              LAG(e.co2_emissions_mt) OVER (PARTITION BY c.country_id ORDER BY e.year) * 100)
        ELSE NULL 
    END as co2_change_percent
FROM energy_production e
JOIN countries c ON e.country_id = c.country_id
WHERE e.co2_emissions_mt IS NOT NULL;

-- Energy Mix by Country (Latest Year)
CREATE VIEW v_current_energy_mix AS
SELECT 
    c.country_name,
    e.year,
    e.total_electricity_twh,
    ROUND((e.solar_twh / e.total_electricity_twh * 100), 1) as solar_pct,
    ROUND((e.wind_twh / e.total_electricity_twh * 100), 1) as wind_pct,
    ROUND((e.hydro_twh / e.total_electricity_twh * 100), 1) as hydro_pct,
    ROUND((e.nuclear_twh / e.total_electricity_twh * 100), 1) as nuclear_pct,
    ROUND((e.gas_twh / e.total_electricity_twh * 100), 1) as gas_pct,
    ROUND((e.coal_twh / e.total_electricity_twh * 100), 1) as coal_pct,
    e.renewable_percentage
FROM energy_production e
JOIN countries c ON e.country_id = c.country_id
WHERE e.year = (SELECT MAX(year) FROM energy_production)
  AND e.total_electricity_twh > 0
ORDER BY e.total_electricity_twh DESC;

-- BASIC INDEXES FOR PERFORMANCE
CREATE INDEX idx_energy_country_year ON energy_production(country_id, year);
CREATE INDEX idx_energy_year ON energy_production(year);
CREATE INDEX idx_prices_date ON market_prices(price_date);
CREATE INDEX idx_countries_name ON countries(country_name);

-- Insert some key countries that we know exist in the data
INSERT INTO countries (country_name, country_code, region, is_major_economy) VALUES
('United States', 'USA', 'North America', 1),
('China', 'CHN', 'Asia', 1),
('Germany', 'DEU', 'Europe', 1),
('Japan', 'JPN', 'Asia', 1),
('India', 'IND', 'Asia', 1),
('United Kingdom', 'GBR', 'Europe', 1),
('France', 'FRA', 'Europe', 1),
('Canada', 'CAN', 'North America', 1),
('Australia', 'AUS', 'Oceania', 1),
('Brazil', 'BRA', 'South America', 1),
('Russia', 'RUS', 'Europe', 1),
('Saudi Arabia', 'SAU', 'Middle East', 1),
('Italy', 'ITA', 'Europe', 1),
('South Korea', 'KOR', 'Asia', 1),
('Spain', 'ESP', 'Europe', 1),
('Netherlands', 'NLD', 'Europe', 1),
('Norway', 'NOR', 'Europe', 1),
('World', 'WORLD', 'Global', 0),
('Europe', 'EUR', 'Regional', 0),
('Asia', 'ASIA', 'Regional', 0),
('Africa', 'AFR', 'Regional', 0);