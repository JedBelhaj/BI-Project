# Energy Concept Database

A comprehensive database system for organizing, analyzing, and exploring energy-related datasets. This system provides structured access to various energy datasets including CO2 emissions, electricity production, oil production, and energy market data.

## 🌟 Features

- **Conceptual Organization**: Data organized by energy concepts (environmental impact, electricity generation, fossil fuels, etc.)
- **Multiple Analysis Types**: CO2 trends, renewable energy transition, energy security, market volatility
- **Data Quality Validation**: Automated data validation and quality reporting
- **Command Line Interface**: Easy-to-use CLI for common operations
- **Extensible Framework**: Easy to add new datasets and analysis methods

## 📊 Available Datasets

### 1. CO2 Emissions (`annual-co2-emissions-per-country.csv`)

- **Description**: Annual CO2 emissions by country from fossil fuels and industry
- **Time Range**: 1750-2024
- **Geographic Scope**: Global (by country)
- **Source**: Global Carbon Budget (2025)

### 2. Electricity Production (`electricity-prod-source-stacked.csv`)

- **Description**: Electricity production by energy source (renewable and non-renewable)
- **Time Range**: 1985-2024
- **Sources**: Solar, wind, hydro, bioenergy, nuclear, coal, gas, oil
- **Source**: Ember (2025); Energy Institute (2025)

### 3. Oil Production (`oil-production-by-country.csv`)

- **Description**: Oil production by country over time
- **Time Range**: 1900-present
- **Geographic Scope**: Global (by country and region)
- **Units**: TWh

### 4. Energy Balance (`production-vs-consumption-energy.csv`)

- **Description**: Comparison of energy production vs consumption by country
- **Time Range**: 1995-present
- **Use Case**: Energy security and self-sufficiency analysis

### 5. Natural Gas Futures (`NYMEX_DL_TTF1 1D.csv`)

- **Description**: NYMEX Dutch TTF Natural Gas Futures daily price data
- **Time Range**: 2017-present
- **Data**: OHLC prices, volume, moving averages

## 🚀 Quick Start

### Installation Requirements

```bash
pip install pandas numpy pathlib
```

### Basic Usage

```python
from energy_concept_database import EnergyConceptDatabase
from energy_analyzer import EnergyAnalyzer

# Initialize the database
db = EnergyConceptDatabase()

# Get overview of available concepts and datasets
overview = db.get_concept_overview()
print(f"Database contains {overview['total_concepts']} concepts and {overview['total_datasets']} datasets")

# Load a specific dataset
co2_data = db.load_dataset("co2_emissions")
print(f"CO2 data: {len(co2_data)} records")

# Initialize analyzer for advanced analysis
analyzer = EnergyAnalyzer(db)

# Analyze CO2 trends for specific countries
co2_trends = analyzer.analyze_co2_trends(
    countries=["China", "United States", "India"],
    start_year=2010
)

# Analyze renewable energy transition
renewable_analysis = analyzer.analyze_renewable_transition(
    entities=["World", "Europe"],
    start_year=2000
)
```

## 🖥️ Command Line Interface

The system includes a comprehensive CLI tool for common operations:

### List Available Data

```bash
# List all energy concepts
python energy_cli.py list-concepts

# List all datasets
python energy_cli.py list-datasets

# Get detailed info about a specific dataset
python energy_cli.py dataset-info co2_emissions
```

### Data Analysis

```bash
# Analyze CO2 emissions for specific countries
python energy_cli.py analyze-co2 --countries "China,United States,India" --start-year 2010

# Analyze renewable energy transition
python energy_cli.py analyze-renewables --entities "World,Europe" --start-year 2000
```

### Data Quality & Validation

```bash
# Validate data directory and files
python energy_cli.py validate-data

# Generate comprehensive data quality report
python energy_cli.py quality-report --output quality_report.md

# Generate dashboard summary
python energy_cli.py dashboard-summary --output dashboard.json
```

## 📈 Analysis Capabilities

### 1. CO2 Emissions Analysis

- **Trend Analysis**: Calculate emission trends over time
- **Country Comparison**: Compare emissions across countries
- **Peak Detection**: Identify peak emission years
- **Percentage Changes**: Calculate total and annual change rates

```python
# Example: Analyze CO2 trends
co2_analysis = analyzer.analyze_co2_trends(
    countries=["Germany", "France", "United Kingdom"],
    start_year=2000
)
```

### 2. Renewable Energy Analysis

- **Transition Tracking**: Monitor shift to renewable sources
- **Energy Mix Diversity**: Calculate Shannon diversity index
- **Source-Specific Growth**: Track growth in solar, wind, hydro, etc.
- **Regional Comparison**: Compare renewable adoption across regions

```python
# Example: Analyze renewable transition
renewable_trends = analyzer.analyze_renewable_transition(
    entities=["Germany", "Denmark", "Spain"],
    start_year=2000
)
```

### 3. Energy Security Analysis

- **Self-Sufficiency**: Calculate energy production vs consumption ratios
- **Import Dependency**: Assess reliance on energy imports
- **Security Classification**: Categorize countries by energy security level
- **Trend Assessment**: Monitor improving or declining energy security

```python
# Example: Analyze energy security
security_analysis = analyzer.analyze_energy_security(
    countries=["Australia", "Japan", "Norway"]
)
```

### 4. Market Analysis

- **Price Volatility**: Analyze natural gas price volatility
- **Market Trends**: Identify price trends and patterns
- **Volume Analysis**: Examine trading volume patterns
- **Risk Assessment**: Evaluate market risk levels

```python
# Example: Analyze gas market volatility
gas_analysis = analyzer.analyze_gas_price_volatility(days_back=90)
```

## 🗂️ Project Structure

```
energy-concept-database/
│
├── data/                                    # Data directory
│   ├── annual-co2-emissions-per-country.csv
│   ├── electricity-prod-source-stacked.csv
│   ├── oil-production-by-country.csv
│   ├── production-vs-consumption-energy.csv
│   ├── NYMEX_DL_TTF1 1D.csv
│   └── *.metadata.json                      # Metadata files
│
├── energy_concept_database.py               # Main database class
├── energy_analyzer.py                       # Advanced analysis methods
├── database_config.py                       # Configuration and utilities
├── energy_cli.py                           # Command line interface
└── README.md                               # This file
```

## 🔧 Configuration

### Data Directory Setup

The system expects data files in a `data/` directory. You can specify a different directory:

```python
# Custom data directory
db = EnergyConceptDatabase(data_dir="path/to/your/data")
```

### Analysis Settings

Default analysis settings can be customized:

```python
from database_config import DatabaseConfig

# Get default settings
config = DatabaseConfig.get_analysis_config()

# Modify settings
config['co2_analysis']['default_start_year'] = 1990
```

## 📊 Data Quality & Validation

The system includes comprehensive data validation:

### Automatic Validation

- **File Existence**: Checks for expected data files
- **Column Structure**: Validates required columns exist
- **Data Types**: Ensures appropriate data types
- **Completeness**: Reports missing data percentages

### Quality Metrics

- **Completeness Percentage**: How much data is present
- **Duplicate Detection**: Identifies duplicate records
- **Outlier Detection**: Flags potential data quality issues
- **Consistency Checks**: Validates data consistency

### Generate Quality Report

```python
from database_config import DataQualityChecker

# Generate comprehensive quality report
report = DataQualityChecker.generate_data_quality_report(db)
print(report)
```

## 🎯 Use Cases

### 1. Energy Policy Analysis

- Track national CO2 emission trends
- Assess renewable energy adoption progress
- Evaluate energy security policies

### 2. Investment Research

- Analyze energy market volatility
- Compare country energy profiles
- Assess renewable energy opportunities

### 3. Academic Research

- Cross-country energy comparisons
- Historical energy transition analysis
- Climate change impact assessment

### 4. Business Intelligence

- Energy market trend analysis
- Risk assessment for energy investments
- Supply chain energy security evaluation

## 🔍 Example Analysis Workflows

### Workflow 1: Country Energy Profile

```python
# Complete energy profile for a country
country = "Germany"

# 1. CO2 emissions trend
co2_trend = analyzer.analyze_co2_trends([country], start_year=2000)

# 2. Renewable energy transition
renewable_progress = analyzer.analyze_renewable_transition([country], start_year=2000)

# 3. Energy security assessment
energy_security = analyzer.analyze_energy_security([country])

# 4. Energy mix diversity
diversity = analyzer.analyze_energy_mix_diversity(country)
```

### Workflow 2: Regional Comparison

```python
# Compare renewable adoption across regions
regions = ["Europe", "North America", "Asia Pacific"]

for region in regions:
    analysis = analyzer.analyze_renewable_transition([region], start_year=2010)
    print(f"{region}: {analysis}")
```

### Workflow 3: Market Risk Assessment

```python
# Assess energy market risks
gas_volatility = analyzer.analyze_gas_price_volatility(days_back=180)
oil_trends = analyzer.analyze_oil_production_trends(top_n=15)

# Combine analyses for risk assessment
risk_profile = {
    "gas_market": gas_volatility,
    "oil_supply": oil_trends
}
```

## 🛠️ Extending the Database

### Adding New Datasets

1. Place data file in the `data/` directory
2. Add dataset configuration to `EnergyConceptDatabase._load_datasets()`
3. Create analysis methods in `EnergyAnalyzer`

### Adding New Analysis Methods

```python
class EnergyAnalyzer:
    def analyze_custom_metric(self, parameters):
        \"\"\"Add your custom analysis method.\"\"\"
        # Your analysis code here
        return results
```

### Custom Concepts

```python
# Add new concepts to the database
db.concepts["your_concept"] = {
    "description": "Your concept description",
    "metrics": ["metric1", "metric2"],
    "datasets": ["your_dataset"]
}
```

## 📝 License & Attribution

This database system is designed to work with publicly available energy datasets. Please ensure you comply with the licensing terms of individual datasets:

- **Global Carbon Budget**: Creative Commons Attribution License
- **Ember Energy Data**: Open access under specified terms
- **Energy Institute Statistical Review**: Check current licensing terms

## 🤝 Contributing

Contributions are welcome! Areas for contribution:

- Additional datasets integration
- New analysis methods
- Performance improvements
- Documentation enhancements
- Bug fixes and testing

## 📞 Support

For questions, issues, or contributions:

1. Check existing documentation
2. Review data quality reports for data issues
3. Use the CLI validation tools for troubleshooting
4. Submit issues with detailed reproduction steps

---

_Energy Concept Database - Making energy data accessible and analyzable_ 🌍⚡📊
