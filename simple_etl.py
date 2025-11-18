"""
Energy Data ETL Pipeline
Structured Extract, Transform, Load process for energy analytics database
"""

import pandas as pd
import sqlite3
from sqlalchemy import create_engine
import numpy as np
from datetime import datetime
import os

def create_db_connection():
    """Create database connection"""
    # Using SQLite for simplicity - no server setup required
    connection_string = "sqlite:///energy_data.db"
    engine = create_engine(connection_string)
    return engine

# ================================
# EXTRACT FUNCTIONS
# ================================

def extract_co2_data():
    """Extract CO2 emissions data from CSV"""
    print("📄 Extracting CO2 emissions data...")
    try:
        co2_df = pd.read_csv('data/annual-co2-emissions-per-country.csv')
        print(f"   ✅ Extracted {len(co2_df)} CO2 records")
        return co2_df
    except Exception as e:
        print(f"   ❌ CO2 extraction failed: {e}")
        raise

def extract_electricity_data():
    """Extract electricity production data from CSV"""
    print("📄 Extracting electricity production data...")
    try:
        elec_df = pd.read_csv('data/electricity-prod-source-stacked.csv')
        print(f"   ✅ Extracted {len(elec_df)} electricity records")
        return elec_df
    except Exception as e:
        print(f"   ❌ Electricity extraction failed: {e}")
        raise

def extract_gas_prices_data():
    """Extract gas prices data from CSV"""
    print("📄 Extracting gas prices data...")
    try:
        gas_df = pd.read_csv('data/NYMEX_DL_TTF1 1D.csv')
        print(f"   ✅ Extracted {len(gas_df)} gas price records")
        return gas_df
    except Exception as e:
        print(f"   ❌ Gas prices extraction failed: {e}")
        raise

def extract_oil_data():
    """Extract oil production data from CSV"""
    print("📄 Extracting oil production data...")
    try:
        oil_df = pd.read_csv('data/oil-production-by-country.csv')
        print(f"   ✅ Extracted {len(oil_df)} oil production records")
        return oil_df
    except Exception as e:
        print(f"   ❌ Oil extraction failed: {e}")
        raise

def extract_all_data():
    """Extract all datasets"""
    print("🔽 EXTRACT PHASE - Loading raw data from CSV files")
    
    raw_data = {}
    raw_data['co2'] = extract_co2_data()
    raw_data['electricity'] = extract_electricity_data()
    raw_data['gas_prices'] = extract_gas_prices_data()
    raw_data['oil'] = extract_oil_data()
    
    print(f"✅ Extract phase completed - {len(raw_data)} datasets loaded")
    return raw_data

# ================================
# TRANSFORM FUNCTIONS
# ================================

def transform_co2_data(co2_df):
    """Transform and clean CO2 emissions data"""
    print("🔄 Transforming CO2 data...")
    
    # Remove rows with missing emissions data
    co2_clean = co2_df.dropna(subset=['Annual CO₂ emissions']).copy()
    
    # Focus on recent years (2000+) for analysis
    co2_clean = co2_clean[co2_clean['Year'] >= 2000].copy()
    
    # Rename columns for database compatibility
    co2_clean = co2_clean.rename(columns={
        'Entity': 'country',
        'Code': 'country_code',
        'Year': 'year',
        'Annual CO₂ emissions': 'co2_emissions'
    })
    
    # Convert to million tonnes
    co2_clean['co2_emissions_mt'] = co2_clean['co2_emissions'] / 1_000_000
    
    print(f"   ✅ CO2 transformed: {len(co2_clean)} records")
    return co2_clean

def transform_electricity_data(elec_df):
    """Transform and clean electricity production data"""
    print("🔄 Transforming electricity data...")
    
    # Rename long column names to simple names
    column_mapping = {
        'Entity': 'country',
        'Code': 'country_code',
        'Year': 'year',
        'Other renewables excluding bioenergy - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'other_renewables',
        'Electricity from bioenergy - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'bioenergy',
        'Electricity from solar - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'solar',
        'Electricity from wind - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'wind',
        'Electricity from hydro - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'hydro',
        'Electricity from nuclear - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'nuclear',
        'Electricity from oil - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'oil',
        'Electricity from gas - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'gas',
        'Electricity from coal - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'coal'
    }
    
    elec_clean = elec_df.rename(columns=column_mapping).copy()
    
    # Fill NaN values with 0 for electricity production
    energy_cols = ['other_renewables', 'bioenergy', 'solar', 'wind', 'hydro', 'nuclear', 'oil', 'gas', 'coal']
    elec_clean[energy_cols] = elec_clean[energy_cols].fillna(0)
    
    # Focus on recent years
    elec_clean = elec_clean[elec_clean['year'] >= 2000].copy()
    
    # Remove aggregate regions but keep some important ones
    exclude_entities = ['OECD', 'High-income countries', 'Upper-middle-income countries', 
                       'Lower-middle-income countries', 'Low-income countries', 
                       'ASEAN (Ember)', 'Africa (Ember)', 'Europe (Ember)']
    elec_clean = elec_clean[~elec_clean['country'].isin(exclude_entities)]
    
    # Calculate totals and renewable percentage
    elec_clean['total_production'] = elec_clean[energy_cols].sum(axis=1)
    
    renewable_cols = ['other_renewables', 'bioenergy', 'solar', 'wind', 'hydro']
    elec_clean['renewable_production'] = elec_clean[renewable_cols].sum(axis=1)
    elec_clean['renewable_percentage'] = (
        elec_clean['renewable_production'] / elec_clean['total_production'] * 100
    ).round(2)
    
    # Handle division by zero
    elec_clean['renewable_percentage'] = elec_clean['renewable_percentage'].fillna(0)
    
    print(f"   ✅ Electricity transformed: {len(elec_clean)} records")
    return elec_clean

def transform_gas_prices_data(gas_df):
    """Transform and clean gas prices data"""
    print("🔄 Transforming gas prices data...")
    
    gas_clean = gas_df.copy()
    
    # Convert timestamp and handle timezone issues
    try:
        gas_clean['price_date'] = pd.to_datetime(gas_clean['time'], utc=True).dt.date
    except:
        gas_clean['price_date'] = pd.to_datetime(gas_clean['time']).dt.date
    
    # Clean column names
    gas_clean = gas_clean.rename(columns={
        'close': 'close_price',
        'Volume': 'volume'
    })
    
    # Remove rows with missing price data
    gas_clean = gas_clean.dropna(subset=['close_price'])
    
    # Select relevant columns
    gas_clean = gas_clean[['price_date', 'close_price', 'volume']].copy()
    
    print(f"   ✅ Gas prices transformed: {len(gas_clean)} records")
    return gas_clean

def create_countries_lookup():
    """Create countries reference data"""
    print("🔄 Creating countries lookup...")
    
    countries_data = [
        ('United States', 'USA', 'North America', True),
        ('China', 'CHN', 'Asia', True),
        ('Germany', 'DEU', 'Europe', True),
        ('Japan', 'JPN', 'Asia', True),
        ('India', 'IND', 'Asia', True),
        ('United Kingdom', 'GBR', 'Europe', True),
        ('France', 'FRA', 'Europe', True),
        ('Canada', 'CAN', 'North America', True),
        ('Australia', 'AUS', 'Oceania', True),
        ('Brazil', 'BRA', 'South America', True),
        ('Russia', 'RUS', 'Europe', True),
        ('Saudi Arabia', 'SAU', 'Middle East', True),
        ('Italy', 'ITA', 'Europe', True),
        ('South Korea', 'KOR', 'Asia', True),
        ('Spain', 'ESP', 'Europe', True),
        ('Netherlands', 'NLD', 'Europe', True),
        ('Norway', 'NOR', 'Europe', True),
        ('World', 'WORLD', 'Global', False),
        ('Europe', 'EUR', 'Regional', False),
        ('Asia', 'ASIA', 'Regional', False),
        ('Africa', 'AFR', 'Regional', False),
    ]
    
    countries_df = pd.DataFrame(countries_data, 
                               columns=['country_name', 'country_code', 'region', 'is_major_economy'])
    
    print(f"   ✅ Countries lookup created: {len(countries_df)} entries")
    return countries_df

def merge_energy_data(co2_clean, elec_clean, countries_df):
    """Merge CO2 and electricity data with country lookups"""
    print("🔄 Merging energy datasets...")
    
    # Focus on recent years for main analysis
    co2_recent = co2_clean[co2_clean['year'] >= 2020].copy()
    elec_recent = elec_clean[elec_clean['year'] >= 2020].copy()
    
    # Merge electricity and CO2 data
    merged_data = elec_recent.merge(
        co2_recent[['country', 'year', 'co2_emissions', 'co2_emissions_mt']], 
        on=['country', 'year'], 
        how='left'
    )
    
    # Add country_id from lookup
    merged_data = merged_data.merge(
        countries_df[['country_name', 'country_code', 'region']], 
        left_on='country', 
        right_on='country_name', 
        how='inner'
    )
    
    # Add country_id (row number for simplicity)
    merged_data = merged_data.reset_index(drop=True)
    country_lookup = {name: idx + 1 for idx, name in enumerate(merged_data['country_name'].unique())}
    merged_data['country_id'] = merged_data['country_name'].map(country_lookup)
    
    print(f"   ✅ Data merged: {len(merged_data)} records for {len(merged_data['country'].unique())} countries")
    return merged_data

def create_final_energy_dataset(merged_data):
    """Create final energy production dataset with all calculations"""
    print("🔄 Creating final energy dataset...")
    
    # Calculate electricity totals using the actual column names we have
    energy_cols = ['solar', 'wind', 'hydro', 'nuclear', 'gas', 'coal', 'oil']
    merged_data['total_electricity_twh'] = merged_data[energy_cols].sum(axis=1)
    
    # Calculate renewable totals
    renewable_cols = ['solar', 'wind', 'hydro']
    merged_data['renewable_electricity_twh'] = merged_data[renewable_cols].sum(axis=1)
    
    # Calculate renewable percentage
    merged_data['renewable_percentage'] = (
        merged_data['renewable_electricity_twh'] / merged_data['total_electricity_twh'] * 100
    ).round(2)
    
    # Handle division by zero
    merged_data['renewable_percentage'] = merged_data['renewable_percentage'].fillna(0)
    
    # Select final columns for database
    final_columns = [
        'country_id', 'year', 'solar', 'wind', 'hydro', 'nuclear', 
        'gas', 'coal', 'oil', 'total_electricity_twh', 
        'renewable_electricity_twh', 'renewable_percentage', 'co2_emissions_mt'
    ]
    
    # Rename columns to match database schema
    column_rename = {
        'solar': 'solar_twh',
        'wind': 'wind_twh', 
        'hydro': 'hydro_twh',
        'nuclear': 'nuclear_twh',
        'gas': 'gas_twh',
        'coal': 'coal_twh',
        'oil': 'oil_electricity_twh'
    }
    
    final_data = merged_data[final_columns].copy()
    final_data = final_data.rename(columns=column_rename)
    
    print(f"   ✅ Final dataset ready: {len(final_data)} records")
    return final_data, merged_data

def transform_all_data(raw_data):
    """Transform all datasets"""
    print("🔄 TRANSFORM PHASE - Cleaning and processing data")
    
    # Transform individual datasets
    co2_clean = transform_co2_data(raw_data['co2'])
    elec_clean = transform_electricity_data(raw_data['electricity'])
    gas_clean = transform_gas_prices_data(raw_data['gas_prices'])
    
    # Create reference data
    countries_df = create_countries_lookup()
    
    # Merge main energy datasets
    merged_data = merge_energy_data(co2_clean, elec_clean, countries_df)
    final_data, merged_with_names = create_final_energy_dataset(merged_data)
    
    transformed_data = {
        'countries': countries_df,
        'energy_production': final_data,
        'gas_prices': gas_clean,
        'merged_with_names': merged_with_names  # Keep for analysis
    }
    
    print("✅ Transform phase completed - all datasets processed")
    return transformed_data

# ================================
# LOAD FUNCTIONS
# ================================

def load_countries_data(countries_df, engine):
    """Load countries reference data to database"""
    print("💾 Loading countries data...")
    try:
        countries_df.to_sql('countries', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(countries_df)} countries")
    except Exception as e:
        print(f"   ❌ Error loading countries: {e}")
        raise

def load_energy_production_data(energy_data, engine):
    """Load main energy production data to database"""
    print("💾 Loading energy production data...")
    try:
        energy_data.to_sql('energy_production', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(energy_data)} energy production records")
    except Exception as e:
        print(f"   ❌ Error loading energy production: {e}")
        raise

def load_gas_prices_data(gas_data, engine):
    """Load gas prices data to database"""
    print("💾 Loading gas prices data...")
    try:
        gas_data.to_sql('gas_prices_raw', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(gas_data)} gas price records")
    except Exception as e:
        print(f"   ❌ Error loading gas prices: {e}")
        raise

def create_database_schema(engine):
    """Create database schema if using SQLite"""
    print("💾 Creating database schema...")
    
    # Check if we need to create schema (for SQLite)
    if 'sqlite' in str(engine.url):
        try:
            # Read and execute schema file
            if os.path.exists('simple_energy_sqlite.sql'):
                with engine.connect() as conn:
                    with open('simple_energy_sqlite.sql', 'r') as f:
                        schema_sql = f.read()
                    
                    # Execute schema statements
                    statements = schema_sql.split(';')
                    for statement in statements:
                        if statement.strip():
                            conn.execute(statement.strip())
                    
                    conn.commit()
                print("   ✅ Database schema created from SQL file")
            else:
                print("   ⚠️ Schema file not found, tables will be created automatically")
                
        except Exception as e:
            print(f"   ⚠️ Schema creation failed: {e}, continuing with auto-creation")

def load_all_data(transformed_data, engine):
    """Load all transformed data to database"""
    print("💾 LOAD PHASE - Writing data to database")
    
    # Create schema if needed
    create_database_schema(engine)
    
    # Load all datasets
    load_countries_data(transformed_data['countries'], engine)
    load_energy_production_data(transformed_data['energy_production'], engine)
    load_gas_prices_data(transformed_data['gas_prices'], engine)
    
    print("✅ Load phase completed - all data in database")

# ================================
# MAIN ETL PIPELINE
# ================================

def run_etl_pipeline():
    """Run complete ETL pipeline: Extract -> Transform -> Load"""
    
    print("🚀 STARTING ENERGY DATA ETL PIPELINE")
    print("=" * 50)
    
    try:
        # Create database connection
        engine = create_db_connection()
        print(f"✅ Database connection established")
        
        # EXTRACT PHASE
        raw_data = extract_all_data()
        
        print()
        
        # TRANSFORM PHASE  
        transformed_data = transform_all_data(raw_data)
        
        print()
        
        # LOAD PHASE
        load_all_data(transformed_data, engine)
        
        print()
        print("🎉 ETL PIPELINE COMPLETED SUCCESSFULLY!")
        print("📊 Energy analytics database is ready")
        
        return engine, transformed_data
        
    except Exception as e:
        print(f"\n❌ ETL Pipeline failed: {e}")
        raise

# ================================
# LEGACY FUNCTION (kept for compatibility)
# ================================

def simple_etl_process():
    """Legacy function - redirects to new pipeline"""
    print("⚠️ Using legacy function - redirecting to new ETL pipeline...")
    return run_etl_pipeline()
    """Main ETL process - simplified for quick implementation"""
    
    print("🚀 Starting Simple Energy ETL Process...")
    
    # Create database connection
    engine = create_db_connection()
    
    # Load reference data
    load_countries_data(engine)
    
    # 1. Load and clean CO2 data
    print("📄 Processing CO2 emissions data...")
    try:
        co2_df = pd.read_csv('data/annual-co2-emissions-per-country.csv')
        
        # Basic cleaning
        co2_df = co2_df.dropna(subset=['Annual CO₂ emissions'])
        co2_df = co2_df[co2_df['Year'] >= 2000]  # Recent years only
        
        # Rename columns for database
        co2_clean = co2_df.rename(columns={
            'Entity': 'country',
            'Code': 'country_code',
            'Year': 'year',
            'Annual CO₂ emissions': 'co2_emissions'
        })
        
        # Load to staging
        co2_clean.to_sql('co2_raw', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(co2_clean)} CO2 records")
        
    except Exception as e:
        print(f"   ❌ Error processing CO2 data: {e}")
    
    # 2. Load and clean electricity data
    print("📄 Processing electricity production data...")
    try:
        elec_df = pd.read_csv('data/electricity-prod-source-stacked.csv')
        
        # Rename columns to simple names
        column_mapping = {
            'Entity': 'country',
            'Code': 'country_code',
            'Year': 'year',
            'Electricity from solar - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'solar',
            'Electricity from wind - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'wind',
            'Electricity from hydro - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'hydro',
            'Electricity from nuclear - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'nuclear',
            'Electricity from gas - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'gas',
            'Electricity from coal - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'coal',
            'Electricity from oil - TWh (adapted for visualization of chart electricity-prod-source-stacked)': 'oil'
        }
        
        elec_clean = elec_df.rename(columns=column_mapping)
        
        # Fill NaN with 0 and filter recent years
        energy_cols = ['solar', 'wind', 'hydro', 'nuclear', 'gas', 'coal', 'oil']
        elec_clean[energy_cols] = elec_clean[energy_cols].fillna(0)
        elec_clean = elec_clean[elec_clean['year'] >= 2000]
        
        # Remove aggregate regions but keep some for analysis
        exclude_entities = ['OECD', 'High-income countries', 'Upper-middle-income countries', 'Lower-middle-income countries', 
                           'Low-income countries', 'ASEAN (Ember)', 'Africa (Ember)', 'Europe (Ember)']
        elec_clean = elec_clean[~elec_clean['country'].isin(exclude_entities)]
        
        # Load to staging
        elec_clean.to_sql('electricity_raw', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(elec_clean)} electricity records")
        
    except Exception as e:
        print(f"   ❌ Error processing electricity data: {e}")
    
    # 3. Load gas prices data
    print("📄 Processing gas prices data...")
    try:
        gas_df = pd.read_csv('data/NYMEX_DL_TTF1 1D.csv')
        
        # Convert timestamp and clean (handle timezone issues)
        gas_df['price_date'] = pd.to_datetime(gas_df['time'], utc=True).dt.date
        gas_clean = gas_df[['price_date', 'close', 'Volume']].copy()
        gas_clean.columns = ['price_date', 'close_price', 'volume']
        gas_clean = gas_clean.dropna(subset=['close_price'])
        
        # Load to staging (remove schema for SQLite)
        gas_clean.to_sql('gas_prices_raw', engine, if_exists='replace', index=False)
        print(f"   ✅ Loaded {len(gas_clean)} gas price records")
        
    except Exception as e:
        print(f"   ❌ Error processing gas prices: {e}")
    
    # 4. Create main energy production table
    print("🔄 Creating main energy production table...")
    try:
        # Get countries lookup
        countries_query = "SELECT country_id, country_name FROM countries"
        countries_lookup = pd.read_sql(countries_query, engine)
        
        # Join electricity and CO2 data
        electricity_query = "SELECT * FROM electricity_raw WHERE year >= 2020"
        electricity_data = pd.read_sql(electricity_query, engine)
        
        co2_query = "SELECT * FROM co2_raw WHERE year >= 2020"
        co2_data = pd.read_sql(co2_query, engine)
        
        # Merge datasets
        merged_data = electricity_data.merge(
            co2_data[['country', 'year', 'co2_emissions']], 
            on=['country', 'year'], 
            how='left'
        )
        
        # Add country_id
        merged_data = merged_data.merge(
            countries_lookup, 
            left_on='country', 
            right_on='country_name', 
            how='inner'
        )
        
        # Calculate totals and percentages
        energy_cols = ['solar', 'wind', 'hydro', 'nuclear', 'gas', 'coal', 'oil']
        merged_data['total_electricity_twh'] = merged_data[energy_cols].sum(axis=1)
        merged_data['renewable_electricity_twh'] = merged_data[['solar', 'wind', 'hydro']].sum(axis=1)
        merged_data['renewable_percentage'] = (
            merged_data['renewable_electricity_twh'] / merged_data['total_electricity_twh'] * 100
        ).round(2)
        
        # Convert CO2 to million tonnes
        merged_data['co2_emissions_mt'] = merged_data['co2_emissions'] / 1_000_000
        
        # Select final columns
        final_columns = [
            'country_id', 'year', 'solar', 'wind', 'hydro', 'nuclear', 
            'gas', 'coal', 'oil', 'total_electricity_twh', 
            'renewable_electricity_twh', 'renewable_percentage', 'co2_emissions_mt'
        ]
        
        final_data = merged_data[final_columns].copy()
        final_data.columns = [
            'country_id', 'year', 'solar_twh', 'wind_twh', 'hydro_twh', 
            'nuclear_twh', 'gas_twh', 'coal_twh', 'oil_electricity_twh',
            'total_electricity_twh', 'renewable_electricity_twh', 
            'renewable_percentage', 'co2_emissions_mt'
        ]
        
        # Load to main table
        final_data.to_sql('energy_production', engine, if_exists='replace', index=False)
        print(f"   ✅ Created main energy table with {len(final_data)} records")
        
    except Exception as e:
        print(f"   ❌ Error creating main table: {e}")
    
    print("\n🎉 ETL Process Completed!")
    print("📊 Database ready for analysis")
    
    return engine

def quick_analysis_queries(engine):
    """Run some quick analysis queries to test the setup"""
    
    print("\n📈 Quick Analysis Results:")
    
    # Top renewable countries
    query1 = """
    SELECT c.country_name, ep.year, ep.renewable_percentage 
    FROM energy_production ep
    JOIN countries c ON ep.country_id = c.country_id
    WHERE ep.year = 2023 AND ep.total_electricity_twh > 50
    ORDER BY ep.renewable_percentage DESC
    LIMIT 10
    """
    
    try:
        top_renewable = pd.read_sql(query1, engine)
        print("\n🌱 Top Renewable Energy Countries (2023):")
        for _, row in top_renewable.iterrows():
            print(f"   {row['country_name']}: {row['renewable_percentage']:.1f}%")
    except Exception as e:
        print(f"   ⚠️ Renewable analysis query failed: {e}")
    
    # CO2 trends
    query2 = """
    SELECT c.country_name, 
           SUM(ep.co2_emissions_mt) as total_co2_mt
    FROM energy_production ep
    JOIN countries c ON ep.country_id = c.country_id
    WHERE ep.year >= 2020 AND ep.co2_emissions_mt > 0
    GROUP BY c.country_name
    ORDER BY total_co2_mt DESC
    LIMIT 5
    """
    
    try:
        top_co2 = pd.read_sql(query2, engine)
        print("\n🏭 Highest CO2 Emitters (2020-2024):")
        for _, row in top_co2.iterrows():
            print(f"   {row['country_name']}: {row['total_co2_mt']:.0f} Mt")
    except Exception as e:
        print(f"   ⚠️ CO2 analysis query failed: {e}")
        
    # Data summary
    try:
        summary_query = "SELECT COUNT(*) as total_records, COUNT(DISTINCT country_id) as countries, MIN(year) as min_year, MAX(year) as max_year FROM energy_production"
        summary = pd.read_sql(summary_query, engine)
        print(f"\n📊 Database Summary:")
        print(f"   Total records: {summary.iloc[0]['total_records']}")
        print(f"   Countries: {summary.iloc[0]['countries']}")
        print(f"   Year range: {summary.iloc[0]['min_year']}-{summary.iloc[0]['max_year']}")
    except Exception as e:
        print(f"   ⚠️ Summary query failed: {e}")

if __name__ == "__main__":
    # Run the NEW structured ETL pipeline
    engine, transformed_data = run_etl_pipeline()
    
    # Run quick analysis with the new data structure
    quick_analysis_queries(engine)
    
    # Show summary statistics
    print(f"\n📊 PIPELINE SUMMARY:")
    print(f"   Countries: {len(transformed_data['countries'])} loaded")
    print(f"   Energy records: {len(transformed_data['energy_production'])} loaded")  
    print(f"   Gas prices: {len(transformed_data['gas_prices'])} loaded")
    print(f"   Years covered: {transformed_data['merged_with_names']['year'].min()}-{transformed_data['merged_with_names']['year'].max()}")
    print(f"   Countries with data: {len(transformed_data['merged_with_names']['country'].unique())}")
    
    print(f"\n✅ Energy Analytics Database Ready!")
    print(f"🔗 Available tables and views:")
    print(f"   - countries (countries reference data)")
    print(f"   - energy_production (main analytics table)")
    print(f"   - gas_prices_raw (market price data)")
    print(f"   - v_renewable_leaders (renewable energy rankings)")
    print(f"   - v_co2_trends (CO2 emission trends)")
    print(f"   - v_current_energy_mix (latest energy mix by country)")