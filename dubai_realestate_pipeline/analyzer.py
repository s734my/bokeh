"""
Data analysis module for Dubai commercial real estate
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import logging

from .config import COMMERCIAL_PROPERTY_TYPES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CommercialRealEstateAnalyzer:
    """
    Analyzes commercial real estate data from Dubai Land Department
    """

    def __init__(self):
        """Initialize the analyzer"""
        self.properties_df: Optional[pd.DataFrame] = None
        self.transactions_df: Optional[pd.DataFrame] = None
        self.commercial_types = COMMERCIAL_PROPERTY_TYPES

    def load_properties(self, properties: List[Dict[str, Any]]):
        """
        Load property data into the analyzer

        Args:
            properties: List of property records from land registry
        """
        if not properties:
            logger.warning("No properties provided")
            return

        self.properties_df = pd.DataFrame(properties)
        logger.info(f"Loaded {len(self.properties_df)} properties")

    def load_transactions(self, transactions: List[Dict[str, Any]]):
        """
        Load transaction data into the analyzer

        Args:
            transactions: List of transaction records
        """
        if not transactions:
            logger.warning("No transactions provided")
            return

        self.transactions_df = pd.DataFrame(transactions)
        logger.info(f"Loaded {len(self.transactions_df)} transactions")

    def filter_commercial_properties(self) -> pd.DataFrame:
        """
        Filter properties to only commercial types

        Returns:
            DataFrame containing only commercial properties
        """
        if self.properties_df is None:
            logger.error("No properties loaded")
            return pd.DataFrame()

        # Try different possible column names for property type
        type_columns = ['property_type', 'property_type_en', 'type', 'usage_type', 'usage_en']
        type_col = None

        for col in type_columns:
            if col in self.properties_df.columns:
                type_col = col
                break

        if type_col is None:
            logger.warning(f"Could not find property type column. Available columns: {list(self.properties_df.columns)}")
            # Return all properties if we can't filter
            return self.properties_df

        # Filter for commercial properties
        commercial_df = self.properties_df[
            self.properties_df[type_col].astype(str).str.contains(
                '|'.join(self.commercial_types),
                case=False,
                na=False
            )
        ]

        logger.info(f"Filtered to {len(commercial_df)} commercial properties")
        return commercial_df

    def analyze_by_area(self, df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Analyze commercial properties by area/location

        Args:
            df: DataFrame to analyze (uses commercial properties if not provided)

        Returns:
            DataFrame with statistics by area
        """
        if df is None:
            df = self.filter_commercial_properties()

        if df.empty:
            return pd.DataFrame()

        # Try to find area/location column
        area_columns = ['area_en', 'area', 'location', 'district', 'locality_en']
        area_col = None

        for col in area_columns:
            if col in df.columns:
                area_col = col
                break

        if area_col is None:
            logger.warning("Could not find area column for analysis")
            return pd.DataFrame()

        # Group by area and calculate statistics
        area_stats = df.groupby(area_col).agg({
            area_col: 'count',  # Count of properties
        }).rename(columns={area_col: 'property_count'})

        # Add total area if available
        if 'total_area' in df.columns or 'area_sqm' in df.columns:
            area_size_col = 'total_area' if 'total_area' in df.columns else 'area_sqm'
            area_stats['total_area_sqm'] = df.groupby(area_col)[area_size_col].sum()
            area_stats['avg_area_sqm'] = df.groupby(area_col)[area_size_col].mean()

        area_stats = area_stats.sort_values('property_count', ascending=False)
        return area_stats

    def analyze_by_property_type(self, df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Analyze properties by commercial property type

        Args:
            df: DataFrame to analyze (uses commercial properties if not provided)

        Returns:
            DataFrame with statistics by property type
        """
        if df is None:
            df = self.filter_commercial_properties()

        if df.empty:
            return pd.DataFrame()

        type_columns = ['property_type', 'property_type_en', 'type', 'usage_type']
        type_col = None

        for col in type_columns:
            if col in df.columns:
                type_col = col
                break

        if type_col is None:
            return pd.DataFrame()

        type_stats = df.groupby(type_col).agg({
            type_col: 'count'
        }).rename(columns={type_col: 'count'})

        type_stats = type_stats.sort_values('count', ascending=False)
        return type_stats

    def analyze_transaction_trends(self,
                                   start_date: Optional[str] = None,
                                   end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Analyze transaction trends over time

        Args:
            start_date: Start date for analysis (YYYY-MM-DD)
            end_date: End date for analysis (YYYY-MM-DD)

        Returns:
            DataFrame with transaction trends
        """
        if self.transactions_df is None or self.transactions_df.empty:
            logger.warning("No transaction data available")
            return pd.DataFrame()

        df = self.transactions_df.copy()

        # Find date column
        date_columns = ['transaction_datetime', 'trans_date', 'date', 'instance_date']
        date_col = None

        for col in date_columns:
            if col in df.columns:
                date_col = col
                break

        if date_col is None:
            logger.warning("Could not find date column in transactions")
            return pd.DataFrame()

        # Convert to datetime
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')

        # Filter by date range if provided
        if start_date:
            df = df[df[date_col] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df[date_col] <= pd.to_datetime(end_date)]

        # Group by month and count
        df['year_month'] = df[date_col].dt.to_period('M')
        monthly_stats = df.groupby('year_month').agg({
            date_col: 'count'
        }).rename(columns={date_col: 'transaction_count'})

        # Add transaction value if available
        value_columns = ['trans_value', 'amount', 'actual_worth']
        value_col = None

        for col in value_columns:
            if col in df.columns:
                value_col = col
                break

        if value_col:
            df[value_col] = pd.to_numeric(df[value_col], errors='coerce')
            monthly_value = df.groupby('year_month')[value_col].agg(['sum', 'mean'])
            monthly_stats['total_value'] = monthly_value['sum']
            monthly_stats['avg_value'] = monthly_value['mean']

        return monthly_stats

    def identify_pipeline_projects(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Identify projects in the development pipeline

        Returns:
            Dictionary categorizing projects by status
        """
        if self.properties_df is None or self.properties_df.empty:
            logger.warning("No property data available")
            return {}

        commercial_df = self.filter_commercial_properties()

        # Look for status or project status columns
        status_columns = ['project_status', 'status', 'registration_status', 'project_status_en']
        status_col = None

        for col in status_columns:
            if col in commercial_df.columns:
                status_col = col
                break

        pipeline = {
            'under_construction': [],
            'planned': [],
            'completed': [],
            'unknown': []
        }

        if status_col is None:
            logger.warning("No status column found, cannot categorize projects")
            pipeline['unknown'] = commercial_df.to_dict('records')
            return pipeline

        # Categorize projects
        for _, row in commercial_df.iterrows():
            status = str(row.get(status_col, '')).lower()
            record = row.to_dict()

            if 'construction' in status or 'building' in status or 'progress' in status:
                pipeline['under_construction'].append(record)
            elif 'plan' in status or 'approved' in status or 'permit' in status:
                pipeline['planned'].append(record)
            elif 'complete' in status or 'finished' in status or 'ready' in status:
                pipeline['completed'].append(record)
            else:
                pipeline['unknown'].append(record)

        logger.info(f"Pipeline summary: {len(pipeline['under_construction'])} under construction, "
                   f"{len(pipeline['planned'])} planned, {len(pipeline['completed'])} completed")

        return pipeline

    def get_summary_statistics(self) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics

        Returns:
            Dictionary containing various statistics
        """
        stats = {}

        if self.properties_df is not None:
            commercial_df = self.filter_commercial_properties()

            stats['total_properties'] = len(self.properties_df)
            stats['commercial_properties'] = len(commercial_df)

            # Area statistics
            area_stats = self.analyze_by_area(commercial_df)
            if not area_stats.empty:
                stats['top_areas'] = area_stats.head(10).to_dict()

            # Type statistics
            type_stats = self.analyze_by_property_type(commercial_df)
            if not type_stats.empty:
                stats['property_types'] = type_stats.to_dict()

        if self.transactions_df is not None:
            stats['total_transactions'] = len(self.transactions_df)

            # Recent trends (last 12 months)
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            trends = self.analyze_transaction_trends(
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )
            if not trends.empty:
                stats['recent_trends'] = trends.to_dict()

        return stats

    def export_to_csv(self, output_dir: str = "output"):
        """
        Export analyzed data to CSV files

        Args:
            output_dir: Directory to save CSV files
        """
        import os
        os.makedirs(output_dir, exist_ok=True)

        if self.properties_df is not None:
            # Export commercial properties
            commercial_df = self.filter_commercial_properties()
            commercial_path = os.path.join(output_dir, "commercial_properties.csv")
            commercial_df.to_csv(commercial_path, index=False)
            logger.info(f"Exported commercial properties to {commercial_path}")

            # Export area analysis
            area_stats = self.analyze_by_area(commercial_df)
            if not area_stats.empty:
                area_path = os.path.join(output_dir, "area_analysis.csv")
                area_stats.to_csv(area_path)
                logger.info(f"Exported area analysis to {area_path}")

            # Export type analysis
            type_stats = self.analyze_by_property_type(commercial_df)
            if not type_stats.empty:
                type_path = os.path.join(output_dir, "type_analysis.csv")
                type_stats.to_csv(type_path)
                logger.info(f"Exported type analysis to {type_path}")

        if self.transactions_df is not None:
            # Export transaction trends
            trends = self.analyze_transaction_trends()
            if not trends.empty:
                trends_path = os.path.join(output_dir, "transaction_trends.csv")
                trends.to_csv(trends_path)
                logger.info(f"Exported transaction trends to {trends_path}")
