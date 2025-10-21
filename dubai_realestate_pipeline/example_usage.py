"""
Example usage scripts for the Dubai Real Estate Pipeline

This file demonstrates various ways to use the pipeline for different analysis tasks.
"""

import os
from datetime import datetime, timedelta

# Example 1: Basic Pipeline Usage
def example_basic_pipeline():
    """
    Run the complete pipeline with default settings
    """
    print("Example 1: Basic Pipeline Usage")
    print("=" * 50)

    from dubai_realestate_pipeline.pipeline import DubaiRealEstatePipeline

    # Initialize pipeline
    # Credentials will be read from environment variables
    pipeline = DubaiRealEstatePipeline(output_dir="example_output")

    # Run full analysis
    results = pipeline.run_full_analysis()

    # Print summary
    if 'summary_statistics' in results:
        stats = results['summary_statistics']
        print(f"\nTotal Properties: {stats.get('total_properties', 'N/A')}")
        print(f"Commercial Properties: {stats.get('commercial_properties', 'N/A')}")
        print(f"Total Transactions: {stats.get('total_transactions', 'N/A')}")

    print("\nResults saved to: example_output/")


# Example 2: Custom Data Fetching
def example_custom_fetching():
    """
    Fetch specific data with custom parameters
    """
    print("\nExample 2: Custom Data Fetching")
    print("=" * 50)

    from dubai_realestate_pipeline.auth import DubaiAPIAuth
    from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher

    # Set up authentication
    auth = DubaiAPIAuth()

    # Create data fetcher
    fetcher = DubaiDataFetcher(auth, use_cache=True)

    # Fetch transactions for the last 6 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)

    print(f"\nFetching transactions from {start_date.date()} to {end_date.date()}")

    transactions = fetcher.fetch_transactions(
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        limit=500
    )

    if transactions and 'data' in transactions:
        print(f"Fetched {len(transactions['data'])} transactions")
    else:
        print("No transaction data retrieved")

    # Fetch land registry data
    print("\nFetching land registry data...")
    registry = fetcher.fetch_land_registry(limit=100)

    if registry and 'data' in registry:
        print(f"Fetched {len(registry['data'])} property records")
    else:
        print("No registry data retrieved")


# Example 3: Detailed Analysis
def example_detailed_analysis():
    """
    Perform detailed analysis on commercial properties
    """
    print("\nExample 3: Detailed Analysis")
    print("=" * 50)

    from dubai_realestate_pipeline.auth import DubaiAPIAuth
    from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher
    from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer

    # Fetch data
    auth = DubaiAPIAuth()
    fetcher = DubaiDataFetcher(auth)

    print("Fetching property data...")
    properties_data = fetcher.fetch_land_registry(limit=1000)

    if not properties_data or 'data' not in properties_data:
        print("No data available for analysis")
        return

    # Initialize analyzer
    analyzer = CommercialRealEstateAnalyzer()
    analyzer.load_properties(properties_data['data'])

    # Filter commercial properties
    commercial_df = analyzer.filter_commercial_properties()
    print(f"\nFound {len(commercial_df)} commercial properties")

    # Analyze by area
    print("\nTop 10 Areas by Number of Commercial Properties:")
    area_stats = analyzer.analyze_by_area(commercial_df)
    print(area_stats.head(10))

    # Analyze by property type
    print("\nProperty Type Distribution:")
    type_stats = analyzer.analyze_by_property_type(commercial_df)
    print(type_stats)

    # Identify pipeline projects
    print("\nPipeline Project Status:")
    pipeline_projects = analyzer.identify_pipeline_projects()
    for status, projects in pipeline_projects.items():
        print(f"  {status}: {len(projects)} projects")

    # Get summary statistics
    print("\nSummary Statistics:")
    summary = analyzer.get_summary_statistics()
    for key, value in summary.items():
        if not isinstance(value, dict):
            print(f"  {key}: {value}")


# Example 4: Custom Visualizations
def example_custom_visualizations():
    """
    Create custom visualizations
    """
    print("\nExample 4: Custom Visualizations")
    print("=" * 50)

    from dubai_realestate_pipeline.auth import DubaiAPIAuth
    from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher
    from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer
    from dubai_realestate_pipeline.visualizer import RealEstateVisualizer

    # Fetch and analyze data
    auth = DubaiAPIAuth()
    fetcher = DubaiDataFetcher(auth)

    properties_data = fetcher.fetch_land_registry(limit=1000)

    if not properties_data or 'data' not in properties_data:
        print("No data available for visualization")
        return

    analyzer = CommercialRealEstateAnalyzer()
    analyzer.load_properties(properties_data['data'])

    commercial_df = analyzer.filter_commercial_properties()

    # Create visualizer
    visualizer = RealEstateVisualizer(output_dir="example_charts")

    # Create individual charts
    print("\nCreating area distribution chart...")
    area_stats = analyzer.analyze_by_area(commercial_df)
    area_chart = visualizer.plot_area_distribution(
        area_stats,
        filename="my_area_chart.html",
        top_n=15
    )
    print(f"Saved to: {area_chart}")

    print("\nCreating property type chart...")
    type_stats = analyzer.analyze_by_property_type(commercial_df)
    type_chart = visualizer.plot_property_type_pie(
        type_stats,
        filename="my_type_chart.html"
    )
    print(f"Saved to: {type_chart}")

    # Create comprehensive dashboard
    print("\nCreating dashboard...")
    dashboard = visualizer.create_dashboard(
        area_stats=area_stats,
        type_stats=type_stats,
        filename="my_dashboard.html"
    )
    print(f"Saved to: {dashboard}")


# Example 5: Export Data
def example_export_data():
    """
    Export analyzed data to CSV files
    """
    print("\nExample 5: Export Data")
    print("=" * 50)

    from dubai_realestate_pipeline.auth import DubaiAPIAuth
    from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher
    from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer

    # Fetch data
    auth = DubaiAPIAuth()
    fetcher = DubaiDataFetcher(auth)

    properties_data = fetcher.fetch_land_registry(limit=1000)

    if not properties_data or 'data' not in properties_data:
        print("No data available for export")
        return

    # Analyze
    analyzer = CommercialRealEstateAnalyzer()
    analyzer.load_properties(properties_data['data'])

    # Export to CSV
    print("\nExporting data to CSV files...")
    analyzer.export_to_csv(output_dir="example_exports")

    print("Exported files:")
    print("  - commercial_properties.csv")
    print("  - area_analysis.csv")
    print("  - type_analysis.csv")


# Example 6: Transaction Analysis
def example_transaction_analysis():
    """
    Analyze transaction trends
    """
    print("\nExample 6: Transaction Analysis")
    print("=" * 50)

    from dubai_realestate_pipeline.auth import DubaiAPIAuth
    from dubai_realestate_pipeline.data_fetcher import DubaiDataFetcher
    from dubai_realestate_pipeline.analyzer import CommercialRealEstateAnalyzer

    # Fetch transaction data
    auth = DubaiAPIAuth()
    fetcher = DubaiDataFetcher(auth)

    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)  # Last year

    print(f"\nFetching transactions from {start_date.date()} to {end_date.date()}")

    transactions_data = fetcher.fetch_transactions(
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        limit=5000
    )

    if not transactions_data or 'data' not in transactions_data:
        print("No transaction data available")
        return

    # Analyze trends
    analyzer = CommercialRealEstateAnalyzer()
    analyzer.load_transactions(transactions_data['data'])

    print("\nAnalyzing transaction trends...")
    trends = analyzer.analyze_transaction_trends(
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d')
    )

    print("\nMonthly Transaction Trends:")
    print(trends)


def main():
    """
    Run all examples
    """
    print("\n" + "=" * 70)
    print("Dubai Real Estate Pipeline - Example Usage")
    print("=" * 70)

    # Check if credentials are set
    if not os.getenv('DUBAI_API_KEY') or not os.getenv('DUBAI_API_SECRET'):
        print("\nWARNING: API credentials not found!")
        print("Please set DUBAI_API_KEY and DUBAI_API_SECRET environment variables")
        print("\nExample:")
        print("  export DUBAI_API_KEY='your_key'")
        print("  export DUBAI_API_SECRET='your_secret'")
        return

    # Run examples
    # Uncomment the examples you want to run

    # example_basic_pipeline()
    # example_custom_fetching()
    # example_detailed_analysis()
    # example_custom_visualizations()
    # example_export_data()
    # example_transaction_analysis()

    print("\n" + "=" * 70)
    print("Examples completed!")
    print("=" * 70)


if __name__ == '__main__':
    main()
