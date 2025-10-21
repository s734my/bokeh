# Quick Start Guide

Get started with the Dubai Real Estate Pipeline in 5 minutes!

## Step 1: Install Dependencies

```bash
cd dubai_realestate_pipeline
pip install -r requirements.txt
```

## Step 2: Set Up API Credentials

Get your API credentials from [Dubai Pulse](https://www.dubaipulse.gov.ae) and set them as environment variables:

**Linux/Mac:**
```bash
export DUBAI_API_KEY="your_api_key_here"
export DUBAI_API_SECRET="your_api_secret_here"
```

**Windows:**
```cmd
set DUBAI_API_KEY=your_api_key_here
set DUBAI_API_SECRET=your_api_secret_here
```

## Step 3: Run the Pipeline

```bash
python -m dubai_realestate_pipeline.pipeline
```

That's it! The pipeline will:
- Fetch commercial property data from Dubai Land Department
- Fetch recent transaction data
- Analyze properties by area and type
- Identify pipeline projects (under construction, planned, completed)
- Create interactive visualizations using Bokeh
- Export results to CSV files
- Generate a comprehensive JSON report

## Output

Check the `output/` directory for:
- **CSV files**: Commercial properties, area analysis, type analysis, transaction trends
- **HTML visualizations**: Interactive charts you can open in your browser
- **JSON report**: Complete analysis summary

## Next Steps

### View the Visualizations

Open the HTML files in your browser:
```bash
# Open the dashboard (contains all visualizations)
open output/dashboard.html

# Or on Linux
xdg-open output/dashboard.html

# Or on Windows
start output/dashboard.html
```

### Run Custom Analysis

Check out `example_usage.py` for examples of:
- Custom data fetching
- Detailed property analysis
- Transaction trend analysis
- Custom visualizations
- Data exports

### Explore the Data

The CSV files can be opened in:
- Excel or Google Sheets
- Pandas for further analysis
- Any data visualization tool

## Command Line Options

Customize the pipeline run:

```bash
# Use a custom output directory
python -m dubai_realestate_pipeline.pipeline --output-dir my_analysis

# Skip transaction data (faster)
python -m dubai_realestate_pipeline.pipeline --skip-transactions

# Disable caching (always fetch fresh data)
python -m dubai_realestate_pipeline.pipeline --no-cache

# Skip visualizations
python -m dubai_realestate_pipeline.pipeline --no-visualizations
```

## Troubleshooting

**Error: "No valid access token available"**
- Check that your API credentials are set correctly
- Verify the credentials are active

**Error: "Bokeh not available"**
- Install Bokeh: `pip install bokeh`

**No data returned**
- Check your internet connection
- Verify the API endpoints are accessible
- Try enabling cache and running again

## Python API Usage

Use the pipeline in your code:

```python
from dubai_realestate_pipeline.pipeline import DubaiRealEstatePipeline

# Create and run pipeline
pipeline = DubaiRealEstatePipeline()
results = pipeline.run_full_analysis()

# Access results
print(f"Commercial properties: {results['summary_statistics']['commercial_properties']}")
```

## What's Analyzed?

The pipeline provides insights on:

1. **Property Distribution**
   - Which areas have the most commercial properties?
   - What types of commercial properties are most common?

2. **Transaction Trends**
   - How many transactions per month?
   - What are the value trends?

3. **Development Pipeline**
   - Projects under construction
   - Planned developments
   - Completed projects

4. **Area Analysis**
   - Top areas by number of properties
   - Total area (sqm) by location

## Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Review [example_usage.py](example_usage.py) for code examples
- Check the logs for detailed error messages

Happy analyzing!
