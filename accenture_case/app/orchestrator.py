"""
Orchestrator module that coordinates the analyst and language agents.
"""
import pandas as pd
from typing import Dict, Any, Optional, List
from loguru import logger
import time
from datetime import datetime

from agents.analyst_agent import AnalystAgent
from agents.language_agent import LanguageAgent
from utils import safe_execute_code, format_dataframe_result


class DataAnalysisOrchestrator:
    """Orchestrates the interaction between analyst and language agents."""
    
    def __init__(self, openai_api_key: str):
        """
        Initialize the orchestrator with both agents.
        
        Args:
            openai_api_key: OpenAI API key (used for both PandasAI and language generation)
        """
        self.openai_api_key = openai_api_key
        
        # Initialize agents (both use OpenAI API key)
        self.analyst_agent = AnalystAgent(api_key=openai_api_key)
        self.language_agent = LanguageAgent(api_key=openai_api_key)
        
        # Conversation history
        self.conversation_history: List[Dict] = []
        
        logger.info("DataAnalysisOrchestrator initialized successfully")
    
    def process_question(
        self, 
        question: str, 
        df: pd.DataFrame, 
        use_fallback: bool = True
    ) -> Dict[str, Any]:
        """
        Process a user question through both agents.
        
        Args:
            question: User's question
            df: DataFrame to analyze
            use_fallback: Whether to use fallback analysis if PandasAI fails
            
        Returns:
            Dict containing the complete response
        """
        start_time = time.time()
        
        response = {
            'success': False,
            'question': question,
            'analysis_result': None,
            'final_response': None,
            'code_generated': None,
            'execution_time': None,
            'tokens_used': 0,
            'error': None,
            'method_used': None,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            logger.info(f"Processing question: {question}")
            
            # Step 1: Validate question
            validation = self.analyst_agent.validate_question(question)
            if not validation['is_valid']:
                response['error'] = "Pergunta não é válida para análise de dados"
                return response
            
            # Step 2: Try analysis with PandasAI
            analysis_result = self.analyst_agent.analyze_data(df, question)
            
            if analysis_result['success']:
                response['analysis_result'] = analysis_result['answer']
                response['code_generated'] = analysis_result.get('code_generated')
                response['method_used'] = 'pandasai'
                
                # Step 3: Generate natural language response
                context = {
                    'dataset_info': {
                        'shape': df.shape,
                        'columns': df.columns.tolist(),
                        'date_range': {
                            'min': str(df['date'].min()) if 'date' in df.columns else None,
                            'max': str(df['date'].max()) if 'date' in df.columns else None
                        }
                    },
                    'code_generated': response['code_generated'],
                    'execution_time': analysis_result.get('execution_time')
                }
                
                language_result = self.language_agent.generate_response(
                    question, 
                    analysis_result['answer'], 
                    context
                )
                
                if language_result['success']:
                    response['final_response'] = language_result['response']
                    response['tokens_used'] = language_result['tokens_used']
                    response['success'] = True
                else:
                    # Fallback to raw analysis result
                    response['final_response'] = self._format_raw_result(analysis_result['answer'])
                    response['success'] = True
            
            elif use_fallback:
                # Step 4: Fallback to manual analysis
                logger.info("PandasAI failed, trying fallback analysis")
                fallback_result = self._fallback_analysis(question, df)
                
                if fallback_result['success']:
                    response['analysis_result'] = fallback_result['result']
                    response['code_generated'] = fallback_result.get('code_executed')
                    response['method_used'] = 'fallback'
                    
                    # Generate language response for fallback
                    language_result = self.language_agent.generate_response(
                        question, 
                        fallback_result['result']
                    )
                    
                    if language_result['success']:
                        response['final_response'] = language_result['response']
                        response['tokens_used'] = language_result['tokens_used']
                        response['success'] = True
                    else:
                        response['final_response'] = self._format_raw_result(fallback_result['result'])
                        response['success'] = True
                else:
                    response['error'] = fallback_result.get('error', 'Análise falhou')
            else:
                response['error'] = analysis_result.get('error', 'Análise com PandasAI falhou')
        
        except Exception as e:
            error_msg = str(e)
            response['error'] = error_msg
            logger.error(f"Error in orchestrator: {error_msg}")
            
            # Try to generate a helpful error message
            try:
                enhanced_error = self.language_agent.enhance_error_message(error_msg, question)
                response['final_response'] = enhanced_error
            except:
                response['final_response'] = f"Desculpe, ocorreu um erro ao processar sua pergunta: {error_msg}"
        
        finally:
            response['execution_time'] = time.time() - start_time
            
            # Add to conversation history
            if response['success']:
                self.conversation_history.append({
                    'question': question,
                    'answer': response['final_response'],
                    'timestamp': response['timestamp'],
                    'method': response['method_used']
                })
        
        logger.info(f"Question processed in {response['execution_time']:.3f}s")
        return response
    
    def _fallback_analysis(self, question: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Fallback analysis using predefined patterns and pandas operations.
        
        Args:
            question: User question
            df: DataFrame to analyze
            
        Returns:
            Dict containing analysis result
        """
        result = {
            'success': False,
            'result': None,
            'error': None,
            'code_executed': None
        }
        
        try:
            question_lower = question.lower()
            
            # Pattern matching for common questions
            if any(word in question_lower for word in ['produto', 'mais vendido', 'top produto']):
                code = """
result = df.groupby('product_id')['actual_quantity'].sum().sort_values(ascending=False).head(10)
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
            
            elif any(word in question_lower for word in ['local', 'maior volume', 'vendas por local']):
                code = """
result = df.groupby('local')['actual_quantity'].sum().sort_values(ascending=False)
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
            
            elif any(word in question_lower for word in ['total', 'vendas', 'receita']):
                code = """
total_revenue = df['revenue'].sum() if 'revenue' in df.columns else (df['actual_quantity'] * df['actual_price']).sum()
total_quantity = df['actual_quantity'].sum()
result = f"Receita total: R$ {total_revenue:,.2f}, Quantidade total: {total_quantity:,.0f}"
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
            
            elif any(word in question_lower for word in ['diferença', 'planejado', 'realizado', 'variação']):
                code = """
df['quantity_variance'] = df['actual_quantity'] - df['planned_quantity']
df['price_variance'] = df['actual_price'] - df['planned_price']
result = df[['product_id', 'quantity_variance', 'price_variance']].describe()
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
            
            elif any(word in question_lower for word in ['promoção', 'promocao', 'impacto']):
                code = """
promo_analysis = df.groupby('promotion_type').agg({
    'actual_quantity': 'sum',
    'actual_price': 'mean',
    'revenue': 'sum'
}).round(2)
result = promo_analysis
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
            
            else:
                # Generic summary
                code = """
summary = {
    'total_products': df['product_id'].nunique(),
    'total_locations': df['local'].nunique(),
    'total_revenue': df['revenue'].sum() if 'revenue' in df.columns else (df['actual_quantity'] * df['actual_price']).sum(),
    'total_quantity': df['actual_quantity'].sum(),
    'avg_price': df['actual_price'].mean(),
    'date_range': f"{df['date'].min()} até {df['date'].max()}" if 'date' in df.columns else 'N/A'
}
result = summary
result
"""
                exec_result = safe_execute_code(code, df)
                if exec_result['success']:
                    result['result'] = exec_result['result']
                    result['code_executed'] = code
                    result['success'] = True
        
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Error in fallback analysis: {str(e)}")
        
        return result
    
    def _format_raw_result(self, raw_result: Any) -> str:
        """
        Format raw analysis result for display.
        
        Args:
            raw_result: Raw result from analysis
            
        Returns:
            str: Formatted result
        """
        if raw_result is None:
            return "Não foi possível obter um resultado para sua pergunta."
        
        formatted = format_dataframe_result(raw_result)
        
        return f"""
**Resultado da Análise:**

{formatted}

---
*Resultado gerado automaticamente pela análise dos dados.*
"""
    
    def get_conversation_summary(self) -> Optional[str]:
        """
        Get a summary of the conversation history.
        
        Returns:
            Optional[str]: Conversation summary
        """
        if not self.conversation_history:
            return None
        
        try:
            summary_result = self.language_agent.generate_summary(self.conversation_history)
            if summary_result['success']:
                return summary_result['summary']
        except Exception as e:
            logger.error(f"Error generating conversation summary: {str(e)}")
        
        return None
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get orchestrator statistics.
        
        Returns:
            Dict containing usage statistics
        """
        return {
            'total_questions': len(self.conversation_history),
            'methods_used': {
                'pandasai': len([h for h in self.conversation_history if h.get('method') == 'pandasai']),
                'fallback': len([h for h in self.conversation_history if h.get('method') == 'fallback'])
            },
            'conversation_started': self.conversation_history[0]['timestamp'] if self.conversation_history else None,
            'last_interaction': self.conversation_history[-1]['timestamp'] if self.conversation_history else None
        }
