"""
Language Agent using OpenAI for generating explanatory responses.
"""
from typing import Dict, Any, Optional
from loguru import logger
import openai
from openai import OpenAI
import json


class LanguageAgent:
    """Agent responsible for generating natural language explanations."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize the Language Agent.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI model to use
        """
        self.api_key = api_key
        self.model = model
        self.client = OpenAI(api_key=api_key)
        
        # System prompt for the language agent
        self.system_prompt = """
        Você é um assistente especializado em análise de dados de vendas. Sua função é:
        
        1. Interpretar resultados de análises de dados
        2. Gerar explicações claras e detalhadas em português
        3. Fornecer insights acionáveis baseados nos dados
        4. Contextualizar os resultados para o negócio
        
        Diretrizes:
        - Use linguagem clara e profissional
        - Inclua números e métricas relevantes
        - Destaque insights importantes
        - Sugira ações quando apropriado
        - Mantenha o foco no contexto de vendas e negócios
        - Use formatação markdown quando necessário
        """
    
    def generate_response(
        self, 
        question: str, 
        analysis_result: Any, 
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Generate a natural language response based on analysis results.
        
        Args:
            question: Original user question
            analysis_result: Result from the analyst agent
            context: Additional context information
            
        Returns:
            Dict containing the generated response
        """
        result = {
            'success': False,
            'response': None,
            'error': None,
            'tokens_used': 0
        }
        
        try:
            # Prepare the prompt
            user_prompt = self._create_user_prompt(question, analysis_result, context)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=800,
                top_p=1,
                frequency_penalty=0,
                presence_penalty=0
            )
            
            # Extract response
            generated_text = response.choices[0].message.content
            result['response'] = generated_text
            result['tokens_used'] = response.usage.total_tokens
            result['success'] = True
            
            logger.info(f"Response generated successfully. Tokens used: {result['tokens_used']}")
            
        except Exception as e:
            error_msg = str(e)
            result['error'] = error_msg
            logger.error(f"Error generating response: {error_msg}")
        
        return result
    
    def _create_user_prompt(
        self, 
        question: str, 
        analysis_result: Any, 
        context: Optional[Dict] = None
    ) -> str:
        """
        Create a detailed prompt for the language model.
        
        Args:
            question: User's original question
            analysis_result: Result from data analysis
            context: Additional context
            
        Returns:
            str: Formatted prompt
        """
        prompt_parts = [
            f"**Pergunta do usuário:** {question}",
            "",
            f"**Resultado da análise:** {str(analysis_result)}",
            ""
        ]
        
        # Add context if available
        if context:
            prompt_parts.extend([
                "**Contexto adicional:**",
                json.dumps(context, indent=2, ensure_ascii=False),
                ""
            ])
        
        prompt_parts.extend([
            "**Instruções:**",
            "1. Analise o resultado acima e forneça uma resposta completa e detalhada",
            "2. Explique o que os números significam no contexto de vendas",
            "3. Destaque insights importantes ou padrões identificados",
            "4. Se apropriado, sugira ações ou investigações adicionais",
            "5. Use formatação markdown para melhor legibilidade",
            "6. Mantenha um tom profissional mas acessível",
            "",
            "Gere uma resposta estruturada e informativa:"
        ])
        
        return "\n".join(prompt_parts)
    
    def generate_summary(self, conversation_history: list) -> Dict[str, Any]:
        """
        Generate a summary of the conversation history.
        
        Args:
            conversation_history: List of previous questions and answers
            
        Returns:
            Dict containing the summary
        """
        result = {
            'success': False,
            'summary': None,
            'error': None,
            'tokens_used': 0
        }
        
        try:
            # Prepare conversation for summarization
            conversation_text = self._format_conversation_history(conversation_history)
            
            summary_prompt = f"""
            Analise o histórico de perguntas e respostas abaixo e gere um resumo executivo destacando:
            
            1. Principais tópicos explorados
            2. Insights mais importantes descobertos
            3. Métricas chave identificadas
            4. Recomendações ou próximos passos
            
            Histórico da conversa:
            {conversation_text}
            
            Gere um resumo estruturado e conciso:
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": summary_prompt}
                ],
                temperature=0.5,
                max_tokens=600
            )
            
            result['summary'] = response.choices[0].message.content
            result['tokens_used'] = response.usage.total_tokens
            result['success'] = True
            
            logger.info(f"Summary generated successfully. Tokens used: {result['tokens_used']}")
            
        except Exception as e:
            error_msg = str(e)
            result['error'] = error_msg
            logger.error(f"Error generating summary: {error_msg}")
        
        return result
    
    def _format_conversation_history(self, history: list) -> str:
        """
        Format conversation history for summarization.
        
        Args:
            history: List of conversation items
            
        Returns:
            str: Formatted conversation text
        """
        formatted_items = []
        
        for i, item in enumerate(history, 1):
            if isinstance(item, dict):
                question = item.get('question', 'N/A')
                answer = item.get('answer', 'N/A')
                formatted_items.append(f"**Pergunta {i}:** {question}")
                formatted_items.append(f"**Resposta {i}:** {answer}")
                formatted_items.append("")
        
        return "\n".join(formatted_items)
    
    def enhance_error_message(self, error: str, context: Optional[str] = None) -> str:
        """
        Generate a user-friendly error message.
        
        Args:
            error: Original error message
            context: Additional context about the error
            
        Returns:
            str: Enhanced error message
        """
        try:
            prompt = f"""
            Transforme esta mensagem de erro técnica em uma explicação amigável para o usuário:
            
            Erro: {error}
            Contexto: {context or 'Nenhum contexto adicional'}
            
            Gere uma mensagem que:
            1. Explique o que aconteceu em linguagem simples
            2. Sugira possíveis soluções ou próximos passos
            3. Mantenha um tom útil e encorajador
            
            Resposta:
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Você é um assistente que ajuda a explicar erros técnicos de forma amigável."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=300
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error enhancing error message: {str(e)}")
            return f"Ocorreu um erro durante a análise: {error}. Tente reformular sua pergunta ou entre em contato com o suporte."
