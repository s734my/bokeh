"""
Main pipeline script for Dubai commercial real estate analysis
"""

import argparse
import json
import os
import logging
from typing import Optional
from datetime import datetime, timedelta

from .auth import DubaiAPIAuth
from .data_fetcher import DubaiDataFetcher
from .analyzer import CommercialRealEstateAnalyzer
from .visualizer import RealEstateVisualizer
from .config import get_config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DubaiRealEstatePipeline:
    """
    Main pipeline for analyzing Dubai commercial real estate
    """

    def __init__(self,
                 api_key: Optional[str] = None,
                 api_secret: Optional[str] = None,
                 use_cache: bool = True,
                 output_dir: str = "output"):
        """
        Initialize the pipeline

        Args:
            api_key: API key for Dubai Pulse
            api_secret: API secret for Dubai Pulse
            use_cache: Whether to use cached data
            output_dir: Directory for output files
        """
        self.auth = DubaiAPIAuth(api_key, api_secret)
        self.fetcher = DubaiDataFetcher(self.auth, use_cache)
        self.analyzer = CommercialRealEstateAnalyzer()
        self.output_dir = output_dir

        os.makedirs(output_dir, exist_ok=True)

        try:
            self.visualizer = RealEstateVisualizer(output_dir)
        except ImportError:
            logger.warning("Visualization not available - Bokeh not installed")
            self.visualizer = None

    def run_full_analysis(self,
                         fetch_transactions: bool = True,
                         fetch_properties: bool = True,
                         create_visualizations: bool = True,
                         export_csv: bool = True) -> dict:
        """
        Run the complete analysis pipeline

        Args:
            fetch_transactions: Whether to fetch transaction data
            fetch_properties: Whether to fetch property data
            create_visualizations: Whether to create visualizations
            export_csv: Whether to export data to CSV

        Returns:
            Dictionary containing analysis results
        """
        logger.info("=" * 60)
        logger.info("Starting Dubai Commercial Real Estate Analysis Pipeline")
        logger.info("=" * 60)

        results = {}

        # Fetch property data
        if fetch_properties:
            logger.info("\n[1/4] Fetching property data...")
            properties = self._fetch_property_data()
            if properties:
                self.analyzer.load_properties(properties)
                results['properties_count'] = len(properties)

        # Fetch transaction data
        if fetch_transactions:
            logger.info("\n[2/4] Fetching transaction data...")
            transactions = self._fetch_transaction_data()
            if transactions:
                self.analyzer.load_transactions(transactions)
                results['transactions_count'] = len(transactions)

        # Analyze data
        logger.info("\n[3/4] Analyzing data...")
        analysis_results = self._analyze_data()
        results.update(analysis_results)

        # Create visualizations
        if create_visualizations and self.visualizer:
            logger.info("\n[4/4] Creating visualizations...")
            viz_results = self._create_visualizations(analysis_results)
            results['visualizations'] = viz_results

        # Export to CSV
        if export_csv:
            logger.info("\nExporting data to CSV...")
            self.analyzer.export_to_csv(self.output_dir)

        # Save summary report
        self._save_summary_report(results)

        logger.info("\n" + "=" * 60)
        logger.info("Pipeline completed successfully!")
        logger.info(f"Results saved to: {self.output_dir}")
        logger.info("=" * 60)

        return results

    def _fetch_property_data(self, max_records: int = 5000) -> list:
        """Fetch property data from the API"""
        try:
            # Fetch in batches
            properties = self.fetcher.fetch_all_commercial_properties(batch_size=1000)
            logger.info(f"Fetched {len(properties)} property records")
            return properties[:max_records]  # Limit for performance

        except Exception as e:
            logger.error(f"Error fetching property data: {e}")
            return []

    def _fetch_transaction_data(self, months_back: int = 12) -> list:
        """Fetch transaction data from the API"""
        try:
            # Get transactions for the last N months
            end_date = datetime.now()
            start_date = end_date - timedelta(days=months_back * 30)

            data = self.fetcher.fetch_transactions(
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d'),
                limit=5000
            )

            if data and 'data' in data:
                transactions = data['data']
                logger.info(f"Fetched {len(transactions)} transaction records")
                return transactions
            else:
                logger.warning("No transaction data returned")
                return []

        except Exception as e:
            logger.error(f"Error fetching transaction data: {e}")
            return []

    def _analyze_data(self) -> dict:
        """Run all analyses"""
        results = {}

        try:
            # Get summary statistics
            stats = self.analyzer.get_summary_statistics()
            results['summary_statistics'] = stats

            # Analyze by area
            commercial_df = self.analyzer.filter_commercial_properties()
            if not commercial_df.empty:
                area_stats = self.analyzer.analyze_by_area(commercial_df)
                results['area_analysis'] = area_stats.to_dict() if not area_stats.empty else {}

                # Analyze by type
                type_stats = self.analyzer.analyze_by_property_type(commercial_df)
                results['type_analysis'] = type_stats.to_dict() if not type_stats.empty else {}

                # Identify pipeline projects
                pipeline = self.analyzer.identify_pipeline_projects()
                results['pipeline_projects'] = {
                    'under_construction': len(pipeline.get('under_construction', [])),
                    'planned': len(pipeline.get('planned', [])),
                    'completed': len(pipeline.get('completed', [])),
                    'unknown': len(pipeline.get('unknown', []))
                }

            # Analyze transaction trends
            if self.analyzer.transactions_df is not None:
                trends = self.analyzer.analyze_transaction_trends()
                results['transaction_trends'] = trends.to_dict() if not trends.empty else {}

            logger.info("Analysis completed successfully")

        except Exception as e:
            logger.error(f"Error during analysis: {e}")

        return results

    def _create_visualizations(self, analysis_results: dict) -> dict:
        """Create all visualizations"""
        viz_files = {}

        try:
            commercial_df = self.analyzer.filter_commercial_properties()

            # Area distribution chart
            if not commercial_df.empty:
                area_stats = self.analyzer.analyze_by_area(commercial_df)
                if not area_stats.empty:
                    area_file = self.visualizer.plot_area_distribution(area_stats)
                    viz_files['area_chart'] = area_file

                # Property type chart
                type_stats = self.analyzer.analyze_by_property_type(commercial_df)
                if not type_stats.empty:
                    type_file = self.visualizer.plot_property_type_pie(type_stats)
                    viz_files['type_chart'] = type_file

            # Transaction trends chart
            if self.analyzer.transactions_df is not None:
                trends = self.analyzer.analyze_transaction_trends()
                if not trends.empty:
                    trends_file = self.visualizer.plot_transaction_trends(trends)
                    viz_files['trends_chart'] = trends_file

                # Create comprehensive dashboard
                area_stats = self.analyzer.analyze_by_area(commercial_df) if not commercial_df.empty else None
                type_stats = self.analyzer.analyze_by_property_type(commercial_df) if not commercial_df.empty else None

                dashboard_file = self.visualizer.create_dashboard(
                    area_stats=area_stats,
                    type_stats=type_stats,
                    trends=trends
                )
                viz_files['dashboard'] = dashboard_file

            logger.info(f"Created {len(viz_files)} visualizations")

        except Exception as e:
            logger.error(f"Error creating visualizations: {e}")

        return viz_files

    def _save_summary_report(self, results: dict):
        """Save a summary report in JSON format"""
        report_path = os.path.join(self.output_dir, "analysis_report.json")

        # Convert pandas objects to serializable format
        serializable_results = self._make_serializable(results)

        with open(report_path, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)

        logger.info(f"Summary report saved to {report_path}")

    def _make_serializable(self, obj):
        """Convert object to JSON serializable format"""
        if isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._make_serializable(item) for item in obj]
        elif hasattr(obj, 'to_dict'):
            return self._make_serializable(obj.to_dict())
        elif hasattr(obj, '__dict__'):
            return str(obj)
        else:
            return obj


def main():
    """Main entry point for the pipeline"""
    parser = argparse.ArgumentParser(
        description='Dubai Commercial Real Estate Analysis Pipeline'
    )

    parser.add_argument(
        '--api-key',
        help='Dubai Pulse API key (or set DUBAI_API_KEY env var)'
    )

    parser.add_argument(
        '--api-secret',
        help='Dubai Pulse API secret (or set DUBAI_API_SECRET env var)'
    )

    parser.add_argument(
        '--output-dir',
        default='output',
        help='Output directory for results (default: output)'
    )

    parser.add_argument(
        '--no-cache',
        action='store_true',
        help='Disable caching of API responses'
    )

    parser.add_argument(
        '--skip-transactions',
        action='store_true',
        help='Skip fetching transaction data'
    )

    parser.add_argument(
        '--skip-properties',
        action='store_true',
        help='Skip fetching property data'
    )

    parser.add_argument(
        '--no-visualizations',
        action='store_true',
        help='Skip creating visualizations'
    )

    parser.add_argument(
        '--no-csv',
        action='store_true',
        help='Skip CSV export'
    )

    args = parser.parse_args()

    # Initialize and run pipeline
    pipeline = DubaiRealEstatePipeline(
        api_key=args.api_key,
        api_secret=args.api_secret,
        use_cache=not args.no_cache,
        output_dir=args.output_dir
    )

    results = pipeline.run_full_analysis(
        fetch_transactions=not args.skip_transactions,
        fetch_properties=not args.skip_properties,
        create_visualizations=not args.no_visualizations,
        export_csv=not args.no_csv
    )

    return results


if __name__ == '__main__':
    main()
