"""
Visualization module for Dubai commercial real estate using Bokeh
"""

import pandas as pd
from typing import Optional, List, Dict, Any
import logging

try:
    from bokeh.plotting import figure, output_file, save, show
    from bokeh.models import HoverTool, ColumnDataSource
    from bokeh.layouts import column, row
    from bokeh.palettes import Category20_20, Viridis256
    from bokeh.transform import cumsum
    import math
    BOKEH_AVAILABLE = True
except ImportError:
    BOKEH_AVAILABLE = False
    logging.warning("Bokeh not available. Visualization features will be limited.")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RealEstateVisualizer:
    """
    Creates interactive visualizations for real estate data using Bokeh
    """

    def __init__(self, output_dir: str = "output"):
        """
        Initialize the visualizer

        Args:
            output_dir: Directory to save HTML visualizations
        """
        if not BOKEH_AVAILABLE:
            raise ImportError("Bokeh is required for visualization. Install with: pip install bokeh")

        self.output_dir = output_dir
        import os
        os.makedirs(output_dir, exist_ok=True)

    def plot_area_distribution(self,
                               area_stats: pd.DataFrame,
                               filename: str = "area_distribution.html",
                               top_n: int = 15) -> str:
        """
        Create a bar chart of property distribution by area

        Args:
            area_stats: DataFrame with area statistics
            filename: Output filename
            top_n: Number of top areas to display

        Returns:
            Path to the saved HTML file
        """
        if area_stats.empty:
            logger.warning("No data to visualize")
            return ""

        # Take top N areas
        data = area_stats.head(top_n).reset_index()
        area_col = data.columns[0]  # First column is the area name
        count_col = 'property_count'

        if count_col not in data.columns:
            count_col = data.columns[1]  # Use second column if property_count not found

        # Create figure
        p = figure(
            x_range=data[area_col].tolist(),
            height=450,
            title=f"Top {top_n} Areas by Number of Commercial Properties",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        # Add bars
        p.vbar(
            x=area_col,
            top=count_col,
            width=0.8,
            source=ColumnDataSource(data),
            fill_color='#2171b5',
            line_color='white'
        )

        # Styling
        p.xaxis.major_label_orientation = math.pi/4
        p.xgrid.grid_line_color = None
        p.y_range.start = 0
        p.xaxis.axis_label = "Area"
        p.yaxis.axis_label = "Number of Properties"

        # Add hover tool
        hover = HoverTool(
            tooltips=[
                ("Area", f"@{area_col}"),
                ("Properties", f"@{count_col}{{0,0}}")
            ]
        )
        p.add_tools(hover)

        # Save
        output_path = f"{self.output_dir}/{filename}"
        output_file(output_path)
        save(p)
        logger.info(f"Saved area distribution chart to {output_path}")

        return output_path

    def plot_property_type_pie(self,
                               type_stats: pd.DataFrame,
                               filename: str = "property_types.html") -> str:
        """
        Create a pie chart of property types

        Args:
            type_stats: DataFrame with property type statistics
            filename: Output filename

        Returns:
            Path to the saved HTML file
        """
        if type_stats.empty:
            logger.warning("No data to visualize")
            return ""

        data = type_stats.reset_index()
        type_col = data.columns[0]
        count_col = data.columns[1]

        # Prepare data for pie chart
        data['angle'] = data[count_col] / data[count_col].sum() * 2 * math.pi
        data['percentage'] = (data[count_col] / data[count_col].sum() * 100).round(1)

        # Assign colors
        num_types = len(data)
        if num_types <= 20:
            colors = Category20_20[:num_types]
        else:
            # Use Viridis for more than 20 types
            step = len(Viridis256) // num_types
            colors = [Viridis256[i * step] for i in range(num_types)]

        data['color'] = colors

        # Create figure
        p = figure(
            height=450,
            title="Commercial Property Types Distribution",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save,hover",
            tooltips=f"@{type_col}: @{count_col} (@percentage%)",
            x_range=(-0.5, 1.0)
        )

        # Add pie slices
        p.wedge(
            x=0, y=1, radius=0.4,
            start_angle=cumsum('angle', include_zero=True),
            end_angle=cumsum('angle'),
            line_color="white",
            fill_color='color',
            legend_field=type_col,
            source=ColumnDataSource(data)
        )

        p.axis.axis_label = None
        p.axis.visible = False
        p.grid.grid_line_color = None

        # Save
        output_path = f"{self.output_dir}/{filename}"
        output_file(output_path)
        save(p)
        logger.info(f"Saved property type chart to {output_path}")

        return output_path

    def plot_transaction_trends(self,
                                trends: pd.DataFrame,
                                filename: str = "transaction_trends.html") -> str:
        """
        Create a line chart of transaction trends over time

        Args:
            trends: DataFrame with transaction trends
            filename: Output filename

        Returns:
            Path to the saved HTML file
        """
        if trends.empty:
            logger.warning("No data to visualize")
            return ""

        data = trends.reset_index()
        data['date_str'] = data['year_month'].astype(str)

        # Create figure
        p = figure(
            x_range=data['date_str'].tolist(),
            height=450,
            title="Transaction Trends Over Time",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        # Add line for transaction count
        if 'transaction_count' in data.columns:
            p.line(
                x='date_str',
                y='transaction_count',
                source=ColumnDataSource(data),
                line_width=2,
                color='#2171b5',
                legend_label='Transaction Count'
            )

            p.circle(
                x='date_str',
                y='transaction_count',
                source=ColumnDataSource(data),
                size=6,
                color='#2171b5'
            )

        # Styling
        p.xaxis.major_label_orientation = math.pi/4
        p.xaxis.axis_label = "Period"
        p.yaxis.axis_label = "Number of Transactions"
        p.legend.location = "top_left"

        # Add hover tool
        hover = HoverTool(
            tooltips=[
                ("Period", "@date_str"),
                ("Transactions", "@transaction_count{0,0}")
            ]
        )
        p.add_tools(hover)

        # Save
        output_path = f"{self.output_dir}/{filename}"
        output_file(output_path)
        save(p)
        logger.info(f"Saved transaction trends chart to {output_path}")

        return output_path

    def create_dashboard(self,
                        area_stats: Optional[pd.DataFrame] = None,
                        type_stats: Optional[pd.DataFrame] = None,
                        trends: Optional[pd.DataFrame] = None,
                        filename: str = "dashboard.html") -> str:
        """
        Create a comprehensive dashboard with multiple visualizations

        Args:
            area_stats: DataFrame with area statistics
            type_stats: DataFrame with property type statistics
            trends: DataFrame with transaction trends
            filename: Output filename

        Returns:
            Path to the saved HTML file
        """
        plots = []

        # Create individual plots
        if area_stats is not None and not area_stats.empty:
            area_plot = self._create_area_plot(area_stats)
            plots.append(area_plot)

        if type_stats is not None and not type_stats.empty:
            type_plot = self._create_type_plot(type_stats)
            plots.append(type_plot)

        if trends is not None and not trends.empty:
            trends_plot = self._create_trends_plot(trends)
            plots.append(trends_plot)

        if not plots:
            logger.warning("No data available for dashboard")
            return ""

        # Combine into layout
        layout = column(*plots)

        # Save
        output_path = f"{self.output_dir}/{filename}"
        output_file(output_path)
        save(layout)
        logger.info(f"Saved dashboard to {output_path}")

        return output_path

    def _create_area_plot(self, area_stats: pd.DataFrame, top_n: int = 10):
        """Helper method to create area distribution plot"""
        data = area_stats.head(top_n).reset_index()
        area_col = data.columns[0]
        count_col = 'property_count' if 'property_count' in data.columns else data.columns[1]

        p = figure(
            x_range=data[area_col].tolist(),
            height=350,
            title=f"Top {top_n} Areas by Commercial Properties",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        p.vbar(
            x=area_col,
            top=count_col,
            width=0.8,
            source=ColumnDataSource(data),
            fill_color='#2171b5',
            line_color='white'
        )

        p.xaxis.major_label_orientation = math.pi/4
        p.xgrid.grid_line_color = None
        p.y_range.start = 0

        hover = HoverTool(tooltips=[(f"{area_col}", f"@{area_col}"), ("Count", f"@{count_col}{{0,0}}")])
        p.add_tools(hover)

        return p

    def _create_type_plot(self, type_stats: pd.DataFrame):
        """Helper method to create property type plot"""
        data = type_stats.head(10).reset_index()
        type_col = data.columns[0]
        count_col = data.columns[1]

        p = figure(
            y_range=data[type_col].tolist()[::-1],  # Reverse for top-to-bottom
            height=350,
            title="Property Types Distribution",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        p.hbar(
            y=type_col,
            right=count_col,
            height=0.8,
            source=ColumnDataSource(data),
            fill_color='#31a354',
            line_color='white'
        )

        p.ygrid.grid_line_color = None
        p.x_range.start = 0

        hover = HoverTool(tooltips=[(f"{type_col}", f"@{type_col}"), ("Count", f"@{count_col}{{0,0}}")])
        p.add_tools(hover)

        return p

    def _create_trends_plot(self, trends: pd.DataFrame):
        """Helper method to create trends plot"""
        data = trends.reset_index()
        data['date_str'] = data['year_month'].astype(str)

        p = figure(
            x_range=data['date_str'].tolist(),
            height=350,
            title="Transaction Trends",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        if 'transaction_count' in data.columns:
            p.line(
                x='date_str',
                y='transaction_count',
                source=ColumnDataSource(data),
                line_width=2,
                color='#e34a33',
                legend_label='Transactions'
            )

            p.circle(
                x='date_str',
                y='transaction_count',
                source=ColumnDataSource(data),
                size=5,
                color='#e34a33'
            )

        p.xaxis.major_label_orientation = math.pi/4
        p.legend.location = "top_left"

        hover = HoverTool(tooltips=[("Period", "@date_str"), ("Count", "@transaction_count{0,0}")])
        p.add_tools(hover)

        return p
