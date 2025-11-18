-- Simple Energy Data Warehouse - Quick Implementation
-- Can be implemented in PostgreSQL, MySQL, or SQL Server

-- 1. SIMPLE STAGING TABLES (Direct CSV Import)
CREATE SCHEMA staging;

-- CO2 Emissions (direct from CSV)
CREATE TABLE staging.co2_raw (
    country VARCHAR(100),
    country_code VARCHAR(10),
    year INT,
    co2_emissions BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Electricity Production (simplified)
CREATE TABLE staging.electricity_raw (
    country VARCHAR(100),
    country_code VARCHAR(10),
    year INT,
    solar DECIMAL(10,2),
    wind DECIMAL(10,2),
    hydro DECIMAL(10,2),
    nuclear DECIMAL(10,2),
    gas DECIMAL(10,2),
    coal DECIMAL(10,2),
    oil DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Oil Production (simplified)
CREATE TABLE staging.oil_raw (
    country VARCHAR(100),
    country_code VARCHAR(10),
    year INT,
    oil_production DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Gas Prices (simplified)
CREATE TABLE staging.gas_prices_raw (
    price_date DATE,
    close_price DECIMAL(8,2),
    volume BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. MAIN DATA TABLES (Analytics Ready)
CREATE SCHEMA main;

-- Countries lookup
CREATE TABLE main.countries (
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) UNIQUE,
    country_code VARCHAR(10),
    region VARCHAR(50),
    is_major_economy BOOLEAN DEFAULT FALSE
);

-- Energy Production Summary (One table for all energy data)
CREATE TABLE main.energy_production (
    id SERIAL PRIMARY KEY,
    country_id INT REFERENCES main.countries(country_id),
    year INT,
    
    -- Renewable Sources (TWh)
    solar_twh DECIMAL(10,2) DEFAULT 0,
    wind_twh DECIMAL(10,2) DEFAULT 0,
    hydro_twh DECIMAL(10,2) DEFAULT 0,
    
    -- Non-Renewable Sources (TWh)
    nuclear_twh DECIMAL(10,2) DEFAULT 0,
    gas_twh DECIMAL(10,2) DEFAULT 0,
    coal_twh DECIMAL(10,2) DEFAULT 0,
    oil_electricity_twh DECIMAL(10,2) DEFAULT 0,
    oil_production_twh DECIMAL(10,2) DEFAULT 0,
    
    -- Calculated Fields
    total_electricity_twh DECIMAL(10,2),
    renewable_electricity_twh DECIMAL(10,2),
    renewable_percentage DECIMAL(5,2),
    
    -- CO2 Data
    co2_emissions_mt DECIMAL(10,2),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(country_id, year)
);

-- Market Prices (Gas & Oil trends)
CREATE TABLE main.market_prices (
    id SERIAL PRIMARY KEY,
    price_date DATE UNIQUE,
    gas_price_eur DECIMAL(8,2),
    volume BIGINT,
    monthly_avg DECIMAL(8,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. SIMPLE ANALYTICS VIEWS (Ready-to-use queries)

-- Top Renewable Countries
CREATE VIEW main.v_renewable_leaders AS
SELECT 
    c.country_name,
    e.year,
    e.renewable_percentage,
    e.renewable_electricity_twh,
    RANK() OVER (PARTITION BY e.year ORDER BY e.renewable_percentage DESC) as renewable_rank
FROM main.energy_production e
JOIN main.countries c ON e.country_id = c.country_id
WHERE e.year >= 2020;

-- CO2 Emissions Trends
CREATE VIEW main.v_co2_trends AS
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
FROM main.energy_production e
JOIN main.countries c ON e.country_id = c.country_id
WHERE e.co2_emissions_mt IS NOT NULL;

-- Energy Mix by Country (Latest Year)
CREATE VIEW main.v_current_energy_mix AS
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
FROM main.energy_production e
JOIN main.countries c ON e.country_id = c.country_id
WHERE e.year = (SELECT MAX(year) FROM main.energy_production)
  AND e.total_electricity_twh > 0
ORDER BY e.total_electricity_twh DESC;

-- 4. BASIC INDEXES FOR PERFORMANCE
CREATE INDEX idx_energy_country_year ON main.energy_production(country_id, year);
CREATE INDEX idx_energy_year ON main.energy_production(year);
CREATE INDEX idx_prices_date ON main.market_prices(price_date);
CREATE INDEX idx_countries_name ON main.countries(country_name);

-- 5. SAMPLE DATA INSERTION (for testing)
INSERT INTO main.countries (country_name, country_code, region, is_major_economy) VALUES
('United States', 'USA', 'North America', TRUE),
('China', 'CHN', 'Asia', TRUE),
('Germany', 'DEU', 'Europe', TRUE),
('Japan', 'JPN', 'Asia', TRUE),
('India', 'IND', 'Asia', TRUE),
('United Kingdom', 'GBR', 'Europe', TRUE),
('France', 'FRA', 'Europe', TRUE),
('Canada', 'CAN', 'North America', TRUE),
('Australia', 'AUS', 'Oceania', TRUE),
('Brazil', 'BRA', 'South America', TRUE);

-- 6. SIMPLE ETL STORED PROCEDURE (Optional)
CREATE OR REPLACE FUNCTION load_energy_data() RETURNS TEXT AS $$
DECLARE
    result_msg TEXT;
BEGIN
    -- Clear existing data for reload
    DELETE FROM main.energy_production WHERE year = 2023;
    
    -- Insert from staging (example)
    INSERT INTO main.energy_production (
        country_id, year, solar_twh, wind_twh, hydro_twh, 
        nuclear_twh, gas_twh, coal_twh, oil_electricity_twh,
        co2_emissions_mt
    )
    SELECT 
        c.country_id,
        s.year,
        COALESCE(s.solar, 0),
        COALESCE(s.wind, 0),
        COALESCE(s.hydro, 0),
        COALESCE(s.nuclear, 0),
        COALESCE(s.gas, 0),
        COALESCE(s.coal, 0),
        COALESCE(s.oil, 0),
        COALESCE(co2.co2_emissions / 1000000.0, 0) -- Convert to million tonnes
    FROM staging.electricity_raw s
    LEFT JOIN main.countries c ON c.country_name = s.country
    LEFT JOIN staging.co2_raw co2 ON co2.country = s.country AND co2.year = s.year
    WHERE s.year = 2023 AND c.country_id IS NOT NULL;
    
    -- Update calculated fields
    UPDATE main.energy_production SET
        total_electricity_twh = solar_twh + wind_twh + hydro_twh + nuclear_twh + gas_twh + coal_twh + oil_electricity_twh,
        renewable_electricity_twh = solar_twh + wind_twh + hydro_twh
    WHERE year = 2023;
    
    UPDATE main.energy_production SET
        renewable_percentage = CASE 
            WHEN total_electricity_twh > 0 THEN (renewable_electricity_twh / total_electricity_twh * 100)
            ELSE 0 
        END
    WHERE year = 2023;
    
    GET DIAGNOSTICS result_msg = ROW_COUNT;
    RETURN 'Loaded ' || result_msg || ' records successfully';
END;
$$ LANGUAGE plpgsql;