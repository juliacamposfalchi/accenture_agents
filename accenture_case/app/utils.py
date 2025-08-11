"""
Utility functions for the data analyzer application.
"""
import os
import re
import ast
import sys
from typing import Any, Dict, List, Optional
from loguru import logger
import streamlit as st
from datetime import datetime
import pandas as pd


def setup_logging(log_level: str = "INFO", log_file: str = "app.log"):
    """
    Setup logging configuration.
    
    Args:
        log_level: Logging level
        log_file: Log file path
    """
    logger.remove()  # Remove default handler
    
    # Add file handler
    logger.add(
        log_file,
        rotation="10 MB",
        retention="7 days",
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}"
    )
    
    # Add console handler for development
    logger.add(
        sys.stderr,
        level=log_level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
    )


def load_env_vars() -> Dict[str, str]:
    """
    Load environment variables from .env file.
    
    Returns:
        Dict[str, str]: Environment variables
    """
    env_vars = {}
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        env_vars = {
            'OPENAI_API_KEY': os.getenv('OPENAI_API_KEY', ''),
            'APP_TITLE': os.getenv('APP_TITLE', 'Data Analyzer Agent'),
            'APP_DESCRIPTION': os.getenv('APP_DESCRIPTION', 'AI-powered data analysis'),
            'DEBUG_MODE': os.getenv('DEBUG_MODE', 'False').lower() == 'true',
            'LOG_LEVEL': os.getenv('LOG_LEVEL', 'INFO'),
            'LOG_FILE': os.getenv('LOG_FILE', 'app.log')
        }
        
        logger.info("Environment variables loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading environment variables: {str(e)}")
        
    return env_vars


def validate_api_keys(env_vars: Dict[str, str]) -> Dict[str, bool]:
    """
    Validate that required API keys are present.
    
    Args:
        env_vars: Environment variables dictionary
        
    Returns:
        Dict[str, bool]: Validation results
    """
    validation = {
        'openai': bool(env_vars.get('OPENAI_API_KEY')),
        'pandasai': bool(env_vars.get('PANDASAI_API_KEY'))
    }
    
    return validation


def safe_execute_code(code: str, df: pd.DataFrame, globals_dict: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Safely execute generated pandas code.
    
    Args:
        code: Python code to execute
        df: DataFrame to operate on
        globals_dict: Additional global variables
        
    Returns:
        Dict containing result, error, and execution info
    """
    result = {
        'success': False,
        'result': None,
        'error': None,
        'execution_time': None,
        'code_executed': code
    }
    
    try:
        # Validate code safety
        if not is_code_safe(code):
            result['error'] = "Código considerado inseguro para execução"
            return result
        
        # Setup execution environment
        safe_globals = {
            'pd': pd,
            'df': df,
            'len': len,
            'sum': sum,
            'max': max,
            'min': min,
            'abs': abs,
            'round': round,
            '__builtins__': {
                'len': len,
                'sum': sum,
                'max': max,
                'min': min,
                'abs': abs,
                'round': round,
                'range': range,
                'enumerate': enumerate,
                'zip': zip,
                'list': list,
                'dict': dict,
                'str': str,
                'int': int,
                'float': float,
                'bool': bool
            }
        }
        
        if globals_dict:
            safe_globals.update(globals_dict)
        
        # Execute code
        start_time = datetime.now()
        
        # Compile and execute
        compiled_code = compile(code, '<string>', 'exec')
        exec(compiled_code, safe_globals)
        
        # Get result (assume last line is the result)
        lines = code.strip().split('\n')
        if lines:
            last_line = lines[-1].strip()
            if not last_line.startswith(('print', 'df =', 'result =')):
                try:
                    result['result'] = eval(last_line, safe_globals)
                except:
                    # If eval fails, try to get 'result' variable
                    result['result'] = safe_globals.get('result', safe_globals.get('df', None))
            else:
                result['result'] = safe_globals.get('result', safe_globals.get('df', None))
        
        end_time = datetime.now()
        result['execution_time'] = (end_time - start_time).total_seconds()
        result['success'] = True
        
        logger.info(f"Code executed successfully in {result['execution_time']:.3f}s")
        
    except Exception as e:
        result['error'] = str(e)
        logger.error(f"Error executing code: {str(e)}")
    
    return result


def is_code_safe(code: str) -> bool:
    """
    Check if the generated code is safe to execute.
    
    Args:
        code: Python code to validate
        
    Returns:
        bool: True if code is considered safe
    """
    # List of dangerous patterns
    dangerous_patterns = [
        r'import\s+os',
        r'import\s+sys',
        r'import\s+subprocess',
        r'__import__',
        r'eval\s*\(',
        r'exec\s*\(',
        r'open\s*\(',
        r'file\s*\(',
        r'input\s*\(',
        r'raw_input\s*\(',
        r'compile\s*\(',
        r'reload\s*\(',
        r'\.system\s*\(',
        r'\.popen\s*\(',
        r'\.call\s*\(',
        r'\.run\s*\(',
        r'rm\s+',
        r'del\s+',
        r'\.remove\s*\(',
        r'\.delete\s*\(',
        r'\.drop\s*\(',
        r'\.to_sql\s*\(',
        r'\.to_pickle\s*\(',
        r'\.to_csv\s*\(',
        r'\.to_excel\s*\('
    ]
    
    # Check for dangerous patterns
    for pattern in dangerous_patterns:
        if re.search(pattern, code, re.IGNORECASE):
            logger.warning(f"Dangerous pattern detected: {pattern}")
            return False
    
    # Try to parse the code to check for syntax errors
    try:
        ast.parse(code)
    except SyntaxError:
        logger.warning("Code has syntax errors")
        return False
    
    return True


def format_dataframe_result(result: Any) -> str:
    """
    Format DataFrame or other results for display.
    
    Args:
        result: Result to format
        
    Returns:
        str: Formatted result
    """
    if isinstance(result, pd.DataFrame):
        if len(result) > 10:
            return f"DataFrame com {len(result)} linhas e {len(result.columns)} colunas:\n\n{result.head(10).to_string()}\n\n... (mostrando apenas as primeiras 10 linhas)"
        else:
            return result.to_string()
    elif isinstance(result, pd.Series):
        if len(result) > 10:
            return f"Series com {len(result)} valores:\n\n{result.head(10).to_string()}\n\n... (mostrando apenas os primeiros 10 valores)"
        else:
            return result.to_string()
    elif isinstance(result, (int, float)):
        return f"{result:,.2f}" if isinstance(result, float) else f"{result:,}"
    else:
        return str(result)


def get_sample_questions() -> List[str]:
    """
    Get a list of sample questions for the chatbot.
    
    Returns:
        List[str]: Sample questions
    """
    return [
        "Qual produto foi mais vendido?",
        "Qual local teve maior volume de vendas?",
        "Qual foi o total de vendas no último mês?",
        "Qual a diferença entre quantidade planejada e realizada?",
        "Qual o impacto das promoções no preço?",
        "Quais produtos tiveram maior variação de preço?",
        "Qual o produto com melhor performance de vendas?",
        "Como está a distribuição de vendas por local?",
        "Qual o período com maiores vendas?",
        "Quais promoções foram mais efetivas?"
    ]


def display_metrics_sidebar(df: pd.DataFrame):
    """
    Display key metrics in the Streamlit sidebar.
    
    Args:
        df: DataFrame with sales data
    """
    if df.empty:
        return
        
    with st.sidebar:
        st.subheader("📊 Métricas Gerais")
        
        # Basic metrics
        total_revenue = df['revenue'].sum() if 'revenue' in df.columns else 0
        total_quantity = df['actual_quantity'].sum() if 'actual_quantity' in df.columns else 0
        unique_products = df['product_id'].nunique() if 'product_id' in df.columns else 0
        unique_locations = df['local'].nunique() if 'local' in df.columns else 0
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Receita Total", f"R$ {total_revenue:,.2f}")
            st.metric("Produtos", unique_products)
        
        with col2:
            st.metric("Qtd. Vendida", f"{total_quantity:,.0f}")
            st.metric("Locais", unique_locations)
        
        # Date range
        if 'date' in df.columns:
            date_min = df['date'].min()
            date_max = df['date'].max()
            st.write(f"**Período:** {date_min.strftime('%d/%m/%Y')} - {date_max.strftime('%d/%m/%Y')}")
