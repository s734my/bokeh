# Dubai Real Estate Pipeline

A comprehensive Python pipeline for analyzing commercial real estate projects in Dubai using the Dubai Land Department's Open Data APIs.

## Features

- **API Integration**: Seamless integration with Dubai Pulse APIs for real estate data
- **Data Analysis**: Advanced analytics for commercial property trends and pipeline projects
- **Interactive Visualizations**: Beautiful, interactive charts using Bokeh
- **Automated Pipeline**: End-to-end data fetching, processing, and reporting
- **Caching**: Smart caching to minimize API calls
- **Export Capabilities**: CSV exports and JSON reports

## Data Sources

This pipeline uses the following Dubai Land Department (DLD) open data APIs:

1. **DLD Transactions API**: Comprehensive details about real estate transactions
2. **DLD Land Registry API**: Information about freehold units registered in Dubai
3. **DLD Real Estate Licenses**: Data on permits issued to real estate companies

## Installation

### Prerequisites

- Python 3.7 or higher
- Dubai Pulse API credentials (API Key and API Secret)

### Setup

1. Clone or download this repository

2. Install required dependencies:

```bash
pip install -r requirements.txt
```

3. Set up your API credentials as environment variables:

```bash
export DUBAI_API_KEY="your_api_key_here"
export DUBAI_API_SECRET="your_api_secret_here"
```

Or on Windows:

```cmd
set DUBAI_API_KEY=your_api_key_here
set DUBAI_API_SECRET=your_api_secret_here
```

### Getting API Credentials

To obtain API credentials for Dubai Pulse:

1. Visit [Dubai Pulse Developer Portal](https://www.dubaipulse.gov.ae)
2. Register for an account
3. Request API access for the DLD datasets
4. Once approved, you'll receive your API Key and API Secret

## Usage

### Quick Start

Run the complete pipeline with default settings:

```bash
python -m dubai_realestate_pipeline.pipeline
```

### Command Line Options

```bash
python -m dubai_realestate_pipeline.pipeline [OPTIONS]

Options:
  --api-key KEY              API key (overrides environment variable)
  --api-secret SECRET        API secret (overrides environment variable)
  --output-dir DIR          Output directory (default: output)
  --no-cache                Disable API response caching
  --skip-transactions       Skip fetching transaction data
  --skip-properties         Skip fetching property data
  --no-visualizations       Skip creating visualizations
  --no-csv                  Skip CSV export
```

### Python API

Use the pipeline programmatically in your Python code:

```python
from dubai_realestate_pipeline.pipeline import DubaiRealEstatePipeline

# Initialize pipeline
pipeline = DubaiRealEstatePipeline(
    api_key="your_api_key",
    api_secret="your_api_secret",
    output_dir="my_output"
)

# Run full analysis
results = pipeline.run_full_analysis()

# Access specific results
print(f"Total commercial properties: {results['summary_statistics']['commercial_properties']}")
```

### Advanced Usage

#### Custom Analysis

```python
from dubai_realestate_pipeline.auth import DubaiAPIAuth
from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher
from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer

# Set up authentication
auth = DubaiAPIAuth(api_key="your_key", api_secret="your_secret")

# Fetch data
fetcher = DubaiDataFetcher(auth)
properties = fetcher.fetch_land_registry(limit=1000)

# Analyze
analyzer = CommercialRealEstateAnalyzer()
analyzer.load_properties(properties['data'])
commercial_df = analyzer.filter_commercial_properties()

# Get area statistics
area_stats = analyzer.analyze_by_area(commercial_df)
print(area_stats)
```

#### Creating Custom Visualizations

```python
from dubai_realestate_pipeline.visualizer import RealEstateVisualizer
from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer

analyzer = CommercialRealEstateAnalyzer()
# ... load data ...

visualizer = RealEstateVisualizer(output_dir="charts")

# Create individual charts
commercial_df = analyzer.filter_commercial_properties()
area_stats = analyzer.analyze_by_area(commercial_df)
visualizer.plot_area_distribution(area_stats)

# Create comprehensive dashboard
visualizer.create_dashboard(
    area_stats=area_stats,
    type_stats=analyzer.analyze_by_property_type(commercial_df),
    trends=analyzer.analyze_transaction_trends()
)
```

## Output Files

The pipeline generates the following outputs in the specified output directory:

### CSV Files
- `commercial_properties.csv`: Filtered commercial property data
- `area_analysis.csv`: Property statistics by area/location
- `type_analysis.csv`: Property statistics by type
- `transaction_trends.csv`: Transaction trends over time

### Visualizations (HTML)
- `area_distribution.html`: Bar chart of properties by area
- `property_types.html`: Pie chart of property types
- `transaction_trends.html`: Line chart of transaction trends
- `dashboard.html`: Comprehensive dashboard with all visualizations

### Reports
- `analysis_report.json`: Complete analysis summary in JSON format

## Pipeline Workflow

The pipeline follows these steps:

1. **Authentication**: Obtains access token using API credentials
2. **Data Fetching**: Retrieves data from DLD APIs with caching
3. **Data Processing**: Filters and processes commercial property data
4. **Analysis**: Performs statistical analysis and categorization
5. **Visualization**: Creates interactive charts using Bokeh
6. **Export**: Saves results as CSV and JSON files

## Architecture

```
dubai_realestate_pipeline/
├── __init__.py           # Package initialization
├── config.py             # Configuration settings
├── auth.py               # API authentication handler
├── data_fetcher.py       # Data fetching from APIs
├── analyzer.py           # Data analysis and processing
├── visualizer.py         # Bokeh visualizations
├── pipeline.py           # Main pipeline orchestration
└── README.md             # This file
```

## Analysis Capabilities

### Property Analysis
- Filter commercial properties by type
- Analyze distribution by area/location
- Categorize by property type (Office, Retail, Hotel, etc.)
- Identify pipeline projects (under construction, planned, completed)

### Transaction Analysis
- Track transaction volume over time
- Analyze transaction values and trends
- Monthly and yearly aggregations

### Pipeline Projects
- Identify projects under construction
- Track planned developments
- Monitor completed projects

## Configuration

Edit `config.py` to customize:

- API endpoints
- Commercial property types
- Date formats
- Output directories
- Cache settings

## Error Handling

The pipeline includes robust error handling:

- Automatic retry with exponential backoff for API requests
- Graceful degradation if data is unavailable
- Detailed logging for troubleshooting
- Caching to recover from network issues

## Performance Considerations

- **Caching**: Enable caching (default) to reduce API calls
- **Batch Size**: Adjust batch sizes for large datasets
- **Rate Limiting**: Built-in delays prevent API rate limiting
- **Data Limits**: Configure max records to fetch for testing

## Troubleshooting

### Common Issues

**Authentication Errors**
- Verify API credentials are correct
- Check if credentials are properly set as environment variables
- Ensure API access is active for your account

**No Data Returned**
- Check if the API endpoints are accessible
- Verify date ranges for transaction queries
- Review logs for specific error messages

**Visualization Errors**
- Ensure Bokeh is installed: `pip install bokeh`
- Check that output directory is writable
- Verify data is not empty before visualization

## License

This project is provided as-is for analysis of Dubai Land Department public data.

## Disclaimer

This pipeline uses publicly available data from Dubai Land Department. Ensure compliance with Dubai Pulse's terms of service and data usage policies.

## Support

For issues or questions:
1. Check the error logs in the console output
2. Review the API documentation at [Dubai Pulse](https://www.dubaipulse.gov.ae)
3. Verify your API credentials and permissions

## Future Enhancements

Potential improvements:
- Real-time data updates
- Machine learning predictions
- Geospatial visualizations
- Email reporting
- REST API wrapper
- Database integration
