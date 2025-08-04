"""
Utility for data processing and analysis.
"""

import os
import sys
import json
import csv
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List, Optional, Union, Tuple
from pathlib import Path
from utils.logger import setup_logger

# Set up logger
logger = setup_logger("data_processor")

class DataProcessor:
    """
    Class for data processing and analysis.
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the DataProcessor.
        
        Args:
            data_dir (str, optional): Directory for storing data files. Defaults to "data".
        """
        self.data_dir = data_dir
        
        # Create data directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)
    
    def load_csv(self, file_path: str) -> pd.DataFrame:
        """
        Load data from a CSV file.
        
        Args:
            file_path (str): Path to the CSV file.
            
        Returns:
            pd.DataFrame: DataFrame containing the data.
        """
        try:
            df = pd.read_csv(file_path)
            logger.info(f"Loaded CSV file: {file_path}")
            return df
        
        except Exception as e:
            logger.error(f"Error loading CSV file {file_path}: {e}")
            return pd.DataFrame()
    
    def save_csv(self, df: pd.DataFrame, file_path: str) -> bool:
        """
        Save data to a CSV file.
        
        Args:
            df (pd.DataFrame): DataFrame to save.
            file_path (str): Path to save the CSV file.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            df.to_csv(file_path, index=False)
            logger.info(f"Saved CSV file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving CSV file {file_path}: {e}")
            return False
    
    def load_json(self, file_path: str) -> Dict[str, Any]:
        """
        Load data from a JSON file.
        
        Args:
            file_path (str): Path to the JSON file.
            
        Returns:
            Dict[str, Any]: Dictionary containing the data.
        """
        try:
            with open(file_path, "r") as f:
                data = json.load(f)
            
            logger.info(f"Loaded JSON file: {file_path}")
            return data
        
        except Exception as e:
            logger.error(f"Error loading JSON file {file_path}: {e}")
            return {}
    
    def save_json(self, data: Dict[str, Any], file_path: str) -> bool:
        """
        Save data to a JSON file.
        
        Args:
            data (Dict[str, Any]): Data to save.
            file_path (str): Path to save the JSON file.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            with open(file_path, "w") as f:
                json.dump(data, f, indent=4)
            
            logger.info(f"Saved JSON file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving JSON file {file_path}: {e}")
            return False
    
    def load_excel(self, file_path: str, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """
        Load data from an Excel file.
        
        Args:
            file_path (str): Path to the Excel file.
            sheet_name (Optional[str], optional): Name of the sheet to load. Defaults to None.
            
        Returns:
            pd.DataFrame: DataFrame containing the data.
        """
        try:
            if sheet_name:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                df = pd.read_excel(file_path)
            
            logger.info(f"Loaded Excel file: {file_path}")
            return df
        
        except Exception as e:
            logger.error(f"Error loading Excel file {file_path}: {e}")
            return pd.DataFrame()
    
    def save_excel(self, df: pd.DataFrame, file_path: str, sheet_name: str = "Sheet1") -> bool:
        """
        Save data to an Excel file.
        
        Args:
            df (pd.DataFrame): DataFrame to save.
            file_path (str): Path to save the Excel file.
            sheet_name (str, optional): Name of the sheet. Defaults to "Sheet1".
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            df.to_excel(file_path, sheet_name=sheet_name, index=False)
            logger.info(f"Saved Excel file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving Excel file {file_path}: {e}")
            return False
    
    def describe_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate descriptive statistics for a DataFrame.
        
        Args:
            df (pd.DataFrame): DataFrame to describe.
            
        Returns:
            Dict[str, Any]: Dictionary containing descriptive statistics.
        """
        try:
            # Basic information
            info = {
                "shape": df.shape,
                "columns": list(df.columns),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "missing_values": df.isnull().sum().to_dict(),
                "missing_percentage": (df.isnull().sum() / len(df) * 100).to_dict()
            }
            
            # Descriptive statistics for numeric columns
            numeric_cols = df.select_dtypes(include=["number"]).columns
            if len(numeric_cols) > 0:
                info["numeric_stats"] = df[numeric_cols].describe().to_dict()
            
            # Descriptive statistics for categorical columns
            cat_cols = df.select_dtypes(include=["object", "category"]).columns
            if len(cat_cols) > 0:
                info["categorical_stats"] = {
                    col: {
                        "unique_values": df[col].nunique(),
                        "top_values": df[col].value_counts().head(5).to_dict()
                    }
                    for col in cat_cols
                }
            
            return info
        
        except Exception as e:
            logger.error(f"Error describing data: {e}")
            return {}
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean a DataFrame by handling missing values and duplicates.
        
        Args:
            df (pd.DataFrame): DataFrame to clean.
            
        Returns:
            pd.DataFrame: Cleaned DataFrame.
        """
        try:
            # Make a copy to avoid modifying the original DataFrame
            cleaned_df = df.copy()
            
            # Remove duplicates
            initial_rows = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates()
            duplicates_removed = initial_rows - len(cleaned_df)
            
            # Handle missing values
            for col in cleaned_df.columns:
                # For numeric columns, fill with median
                if pd.api.types.is_numeric_dtype(cleaned_df[col]):
                    cleaned_df[col] = cleaned_df[col].fillna(cleaned_df[col].median())
                
                # For categorical columns, fill with mode
                else:
                    cleaned_df[col] = cleaned_df[col].fillna(cleaned_df[col].mode()[0] if not cleaned_df[col].mode().empty else "Unknown")
            
            logger.info(f"Cleaned data: removed {duplicates_removed} duplicates and filled missing values")
            return cleaned_df
        
        except Exception as e:
            logger.error(f"Error cleaning data: {e}")
            return df
    
    def filter_data(self, df: pd.DataFrame, conditions: Dict[str, Any]) -> pd.DataFrame:
        """
        Filter a DataFrame based on conditions.
        
        Args:
            df (pd.DataFrame): DataFrame to filter.
            conditions (Dict[str, Any]): Dictionary of conditions (column: value).
            
        Returns:
            pd.DataFrame: Filtered DataFrame.
        """
        try:
            filtered_df = df.copy()
            
            for col, value in conditions.items():
                if col in filtered_df.columns:
                    if isinstance(value, list):
                        filtered_df = filtered_df[filtered_df[col].isin(value)]
                    else:
                        filtered_df = filtered_df[filtered_df[col] == value]
            
            logger.info(f"Filtered data: {len(df)} rows -> {len(filtered_df)} rows")
            return filtered_df
        
        except Exception as e:
            logger.error(f"Error filtering data: {e}")
            return df
    
    def group_data(self, df: pd.DataFrame, group_by: List[str], agg_funcs: Dict[str, str]) -> pd.DataFrame:
        """
        Group a DataFrame by columns and apply aggregation functions.
        
        Args:
            df (pd.DataFrame): DataFrame to group.
            group_by (List[str]): Columns to group by.
            agg_funcs (Dict[str, str]): Dictionary of aggregation functions (column: function).
            
        Returns:
            pd.DataFrame: Grouped DataFrame.
        """
        try:
            grouped_df = df.groupby(group_by).agg(agg_funcs).reset_index()
            logger.info(f"Grouped data by {group_by}")
            return grouped_df
        
        except Exception as e:
            logger.error(f"Error grouping data: {e}")
            return df
    
    def plot_histogram(self, df: pd.DataFrame, column: str, bins: int = 10, save_path: Optional[str] = None) -> bool:
        """
        Plot a histogram of a column.
        
        Args:
            df (pd.DataFrame): DataFrame containing the data.
            column (str): Column to plot.
            bins (int, optional): Number of bins. Defaults to 10.
            save_path (Optional[str], optional): Path to save the plot. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if column not in df.columns:
                logger.error(f"Column {column} not found in DataFrame")
                return False
            
            plt.figure(figsize=(10, 6))
            sns.histplot(df[column], bins=bins, kde=True)
            plt.title(f"Histogram of {column}")
            plt.xlabel(column)
            plt.ylabel("Frequency")
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved histogram to {save_path}")
            
            plt.close()
            return True
        
        except Exception as e:
            logger.error(f"Error plotting histogram: {e}")
            return False
    
    def plot_bar(self, df: pd.DataFrame, x: str, y: str, save_path: Optional[str] = None) -> bool:
        """
        Plot a bar chart.
        
        Args:
            df (pd.DataFrame): DataFrame containing the data.
            x (str): Column for x-axis.
            y (str): Column for y-axis.
            save_path (Optional[str], optional): Path to save the plot. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if x not in df.columns or y not in df.columns:
                logger.error(f"Column {x} or {y} not found in DataFrame")
                return False
            
            plt.figure(figsize=(10, 6))
            sns.barplot(x=x, y=y, data=df)
            plt.title(f"Bar Chart of {y} by {x}")
            plt.xlabel(x)
            plt.ylabel(y)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved bar chart to {save_path}")
            
            plt.close()
            return True
        
        except Exception as e:
            logger.error(f"Error plotting bar chart: {e}")
            return False
    
    def plot_scatter(self, df: pd.DataFrame, x: str, y: str, hue: Optional[str] = None, save_path: Optional[str] = None) -> bool:
        """
        Plot a scatter plot.
        
        Args:
            df (pd.DataFrame): DataFrame containing the data.
            x (str): Column for x-axis.
            y (str): Column for y-axis.
            hue (Optional[str], optional): Column for color encoding. Defaults to None.
            save_path (Optional[str], optional): Path to save the plot. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if x not in df.columns or y not in df.columns:
                logger.error(f"Column {x} or {y} not found in DataFrame")
                return False
            
            if hue and hue not in df.columns:
                logger.error(f"Column {hue} not found in DataFrame")
                return False
            
            plt.figure(figsize=(10, 6))
            sns.scatterplot(x=x, y=y, hue=hue, data=df)
            plt.title(f"Scatter Plot of {y} vs {x}")
            plt.xlabel(x)
            plt.ylabel(y)
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved scatter plot to {save_path}")
            
            plt.close()
            return True
        
        except Exception as e:
            logger.error(f"Error plotting scatter plot: {e}")
            return False
    
    def plot_line(self, df: pd.DataFrame, x: str, y: str, hue: Optional[str] = None, save_path: Optional[str] = None) -> bool:
        """
        Plot a line chart.
        
        Args:
            df (pd.DataFrame): DataFrame containing the data.
            x (str): Column for x-axis.
            y (str): Column for y-axis.
            hue (Optional[str], optional): Column for color encoding. Defaults to None.
            save_path (Optional[str], optional): Path to save the plot. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            if x not in df.columns or y not in df.columns:
                logger.error(f"Column {x} or {y} not found in DataFrame")
                return False
            
            if hue and hue not in df.columns:
                logger.error(f"Column {hue} not found in DataFrame")
                return False
            
            plt.figure(figsize=(10, 6))
            sns.lineplot(x=x, y=y, hue=hue, data=df)
            plt.title(f"Line Chart of {y} vs {x}")
            plt.xlabel(x)
            plt.ylabel(y)
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved line chart to {save_path}")
            
            plt.close()
            return True
        
        except Exception as e:
            logger.error(f"Error plotting line chart: {e}")
            return False
    
    def plot_heatmap(self, df: pd.DataFrame, save_path: Optional[str] = None) -> bool:
        """
        Plot a correlation heatmap.
        
        Args:
            df (pd.DataFrame): DataFrame containing the data.
            save_path (Optional[str], optional): Path to save the plot. Defaults to None.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            # Select only numeric columns
            numeric_df = df.select_dtypes(include=["number"])
            
            if numeric_df.empty:
                logger.error("No numeric columns found in DataFrame")
                return False
            
            plt.figure(figsize=(12, 10))
            corr = numeric_df.corr()
            sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5)
            plt.title("Correlation Heatmap")
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved heatmap to {save_path}")
            
            plt.close()
            return True
        
        except Exception as e:
            logger.error(f"Error plotting heatmap: {e}")
            return False
    
    def generate_summary_report(self, df: pd.DataFrame, output_dir: str = "reports") -> str:
        """
        Generate a summary report of a DataFrame.
        
        Args:
            df (pd.DataFrame): DataFrame to analyze.
            output_dir (str, optional): Directory to save the report. Defaults to "reports".
            
        Returns:
            str: Path to the report file.
        """
        try:
            # Create output directory if it doesn't exist
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate report filename with timestamp
            timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
            report_file = os.path.join(output_dir, f"data_summary_{timestamp}.md")
            
            # Generate report content
            report = "# Data Summary Report\n\n"
            report += f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            
            # Basic information
            report += "## Basic Information\n\n"
            report += f"- Number of rows: {df.shape[0]}\n"
            report += f"- Number of columns: {df.shape[1]}\n"
            report += f"- Column names: {', '.join(df.columns)}\n\n"
            
            # Data types
            report += "## Data Types\n\n"
            report += "| Column | Type |\n"
            report += "| ------ | ---- |\n"
            for col, dtype in df.dtypes.items():
                report += f"| {col} | {dtype} |\n"
            report += "\n"
            
            # Missing values
            report += "## Missing Values\n\n"
            report += "| Column | Missing Count | Missing Percentage |\n"
            report += "| ------ | ------------- | ------------------ |\n"
            for col in df.columns:
                missing_count = df[col].isnull().sum()
                missing_pct = missing_count / len(df) * 100
                report += f"| {col} | {missing_count} | {missing_pct:.2f}% |\n"
            report += "\n"
            
            # Descriptive statistics for numeric columns
            numeric_cols = df.select_dtypes(include=["number"]).columns
            if len(numeric_cols) > 0:
                report += "## Numeric Columns Statistics\n\n"
                stats_df = df[numeric_cols].describe().T
                stats_df["missing"] = df[numeric_cols].isnull().sum()
                stats_df["missing_pct"] = df[numeric_cols].isnull().sum() / len(df) * 100
                
                report += "| Column | Count | Mean | Std | Min | 25% | 50% | 75% | Max | Missing | Missing % |\n"
                report += "| ------ | ----- | ---- | --- | --- | --- | --- | --- | --- | ------- | --------- |\n"
                
                for col in stats_df.index:
                    report += f"| {col} | {stats_df.loc[col, 'count']:.0f} | {stats_df.loc[col, 'mean']:.2f} | {stats_df.loc[col, 'std']:.2f} | {stats_df.loc[col, 'min']:.2f} | {stats_df.loc[col, '25%']:.2f} | {stats_df.loc[col, '50%']:.2f} | {stats_df.loc[col, '75%']:.2f} | {stats_df.loc[col, 'max']:.2f} | {stats_df.loc[col, 'missing']:.0f} | {stats_df.loc[col, 'missing_pct']:.2f}% |\n"
                
                report += "\n"
            
            # Categorical columns statistics
            cat_cols = df.select_dtypes(include=["object", "category"]).columns
            if len(cat_cols) > 0:
                report += "## Categorical Columns Statistics\n\n"
                
                for col in cat_cols:
                    report += f"### {col}\n\n"
                    value_counts = df[col].value_counts().head(10)
                    unique_count = df[col].nunique()
                    
                    report += f"- Unique values: {unique_count}\n"
                    report += f"- Top {len(value_counts)} values:\n\n"
                    
                    report += "| Value | Count | Percentage |\n"
                    report += "| ----- | ----- | ---------- |\n"
                    
                    for value, count in value_counts.items():
                        pct = count / len(df) * 100
                        report += f"| {value} | {count} | {pct:.2f}% |\n"
                    
                    report += "\n"
            
            # Save report
            with open(report_file, "w") as f:
                f.write(report)
            
            logger.info(f"Generated summary report: {report_file}")
            return report_file
        
        except Exception as e:
            logger.error(f"Error generating summary report: {e}")
            return ""