"""
Data Loader module for handling CSV data operations.
"""
import pandas as pd
import streamlit as st
from typing import Optional
from loguru import logger
import os


class DataLoader:
    """Handles loading and preprocessing of sales data."""
    
    def __init__(self, csv_path: str = "sales.csv"):
        self.csv_path = csv_path
        self.df: Optional[pd.DataFrame] = None
        
    @st.cache_data
    def load_data(_self) -> pd.DataFrame:
        """
        Load and cache the sales data from CSV.
        
        Returns:
            pd.DataFrame: Loaded and preprocessed DataFrame
        """
        try:
            # Get absolute path
            if not os.path.isabs(_self.csv_path):
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                csv_path = os.path.join(base_dir, _self.csv_path)
            else:
                csv_path = _self.csv_path
                
            logger.info(f"Loading data from: {csv_path}")
            
            # Load CSV with proper data types and separator
            df = pd.read_csv(csv_path, sep=";")
            
            # Data preprocessing
            df = _self._preprocess_data(df)
            
            logger.info(f"Data loaded successfully. Shape: {df.shape}")
            return df
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            st.error(f"Erro ao carregar dados: {str(e)}")
            return pd.DataFrame()
    
    def _preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Preprocess the loaded data.
        
        Args:
            df: Raw DataFrame
            
        Returns:
            pd.DataFrame: Preprocessed DataFrame
        """
        try:
            # Convert date column to datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
            
            # Ensure numeric columns are properly typed
            numeric_columns = [
                'planned_quantity', 'actual_quantity', 
                'planned_price', 'actual_price'
            ]
            
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Calculate derived metrics
            df['quantity_variance'] = df['actual_quantity'] - df['planned_quantity']
            df['price_variance'] = df['actual_price'] - df['planned_price']
            df['revenue'] = df['actual_quantity'] * df['actual_price']
            df['planned_revenue'] = df['planned_quantity'] * df['planned_price']
            df['revenue_variance'] = df['revenue'] - df['planned_revenue']
            
            # Add percentage calculations
            df['quantity_variance_pct'] = (df['quantity_variance'] / df['planned_quantity'] * 100).round(2)
            df['price_variance_pct'] = (df['price_variance'] / df['planned_price'] * 100).round(2)
            
            logger.info("Data preprocessing completed")
            return df
            
        except Exception as e:
            logger.error(f"Error in data preprocessing: {str(e)}")
            return df
    
    def get_data_info(self) -> dict:
        """
        Get basic information about the dataset.
        
        Returns:
            dict: Dataset information
        """
        if self.df is None:
            self.df = self.load_data()
            
        return {
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "dtypes": self.df.dtypes.to_dict(),
            "null_counts": self.df.isnull().sum().to_dict(),
            "memory_usage": self.df.memory_usage(deep=True).sum(),
            "date_range": {
                "min": self.df['date'].min() if 'date' in self.df.columns else None,
                "max": self.df['date'].max() if 'date' in self.df.columns else None
            }
        }
    
    def get_sample_data(self, n: int = 5) -> pd.DataFrame:
        """
        Get a sample of the data for display.
        
        Args:
            n: Number of rows to sample
            
        Returns:
            pd.DataFrame: Sample data
        """
        if self.df is None:
            self.df = self.load_data()
            
        return self.df.head(n)
