"""
Analyst Agent using PandasAI for data analysis.
"""
import pandas as pd
from typing import Dict, Any, Optional
from loguru import logger
import streamlit as st
import pandasai as pai
from pandasai.llm import OpenAI
import os


class AnalystAgent:
    """Agent responsible for data analysis using PandasAI."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize the Analyst Agent.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI model to use
        """
        self.api_key = api_key
        self.model = model
        self.llm = None
        self._setup_agent()
    
    def _setup_agent(self):
        """Setup PandasAI agent with configuration."""
        try:
            # Configure OpenAI LLM
            self.llm = OpenAI(api_token=self.api_key)
            
            # Configure PandasAI globally
            pai.config.set({
                "llm": self.llm,
                "verbose": True,
                "enforce_privacy": True,
                "enable_cache": True,
                "max_retries": 3
            })
            
            logger.info("PandasAI Agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing PandasAI Agent: {str(e)}")
            self.llm = None
    
    def analyze_data(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """
        Analyze data using PandasAI based on user question.
        
        Args:
            df: DataFrame to analyze
            question: User question in natural language
            
        Returns:
            Dict containing analysis results
        """
        result = {
            'success': False,
            'answer': None,
            'code_generated': None,
            'error': None,
            'execution_time': None
        }
        
        try:
            if self.llm is None:
                result['error'] = "Agent não foi inicializado corretamente"
                return result
            
            # Create PandasAI DataFrame
            pai_df = pai.DataFrame(df)
            
            # Enhance question with context
            enhanced_question = self._enhance_question(question, df)
            
            logger.info(f"Analyzing question: {enhanced_question}")
            
            # Get response from PandasAI
            from datetime import datetime
            start_time = datetime.now()
            
            response = pai_df.chat(enhanced_question)
            
            end_time = datetime.now()
            result['execution_time'] = (end_time - start_time).total_seconds()
            
            # Extract generated code if available
            if hasattr(pai_df, 'last_code_generated'):
                result['code_generated'] = pai_df.last_code_generated
            
            result['answer'] = response
            result['success'] = True
            
            logger.info(f"Analysis completed successfully in {result['execution_time']:.3f}s")
            
        except Exception as e:
            error_msg = str(e)
            result['error'] = error_msg
            logger.error(f"Error in data analysis: {error_msg}")
        
        return result
    
    def _enhance_question(self, question: str, df: pd.DataFrame) -> str:
        """
        Enhance user question with context about the dataset.
        
        Args:
            question: Original user question
            df: DataFrame being analyzed
            
        Returns:
            str: Enhanced question with context
        """
        # Add context about available columns
        columns_info = ", ".join(df.columns.tolist())
        
        enhanced = f"""
        Contexto do dataset:
        - Colunas disponíveis: {columns_info}
        - Total de registros: {len(df)}
        - Período dos dados: {df['date'].min()} até {df['date'].max() if 'date' in df.columns else 'N/A'}
        
        Pergunta do usuário: {question}
        
        Por favor, analise os dados e forneça uma resposta precisa. Se necessário, calcule métricas adicionais.
        Retorne apenas o resultado da análise, sem explicações sobre o código.
        """
        
        return enhanced
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Get a comprehensive summary of the dataset.
        
        Args:
            df: DataFrame to summarize
            
        Returns:
            Dict containing dataset summary
        """
        try:
            summary = {
                'shape': df.shape,
                'columns': df.columns.tolist(),
                'dtypes': df.dtypes.to_dict(),
                'missing_values': df.isnull().sum().to_dict(),
                'numeric_summary': {},
                'categorical_summary': {}
            }
            
            # Numeric columns summary
            numeric_cols = df.select_dtypes(include=['number']).columns
            for col in numeric_cols:
                summary['numeric_summary'][col] = {
                    'mean': df[col].mean(),
                    'median': df[col].median(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'count': df[col].count()
                }
            
            # Categorical columns summary
            categorical_cols = df.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                summary['categorical_summary'][col] = {
                    'unique_count': df[col].nunique(),
                    'top_values': df[col].value_counts().head(5).to_dict()
                }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating data summary: {str(e)}")
            return {}
    
    def validate_question(self, question: str) -> Dict[str, Any]:
        """
        Validate if the question can be answered with available data.
        
        Args:
            question: User question
            
        Returns:
            Dict containing validation results
        """
        validation = {
            'is_valid': True,
            'confidence': 1.0,
            'suggestions': [],
            'warnings': []
        }
        
        # Basic validation rules
        question_lower = question.lower()
        
        # Check for data analysis keywords
        analysis_keywords = [
            'qual', 'quanto', 'como', 'onde', 'quando', 'quem',
            'total', 'soma', 'média', 'máximo', 'mínimo',
            'vendas', 'produto', 'local', 'preço', 'quantidade'
        ]
        
        has_analysis_keyword = any(keyword in question_lower for keyword in analysis_keywords)
        
        if not has_analysis_keyword:
            validation['confidence'] = 0.7
            validation['suggestions'].append(
                "Tente fazer perguntas mais específicas sobre vendas, produtos, locais ou métricas."
            )
        
        # Check question length
        if len(question.split()) < 3:
            validation['confidence'] *= 0.8
            validation['warnings'].append(
                "Pergunta muito curta. Seja mais específico para obter melhores resultados."
            )
        
        return validation
