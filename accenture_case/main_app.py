"""
Simplified Streamlit application for the Data Analyzer Agent.
This version resolves import issues by using a single file approach.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import sys
import openai
from openai import OpenAI
import json
from typing import Dict, Any, Optional, List
from loguru import logger
import time

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'app'))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Configure page
st.set_page_config(
    page_title="Accenture Data Analyzer Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'df' not in st.session_state:
    st.session_state.df = pd.DataFrame()
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False

class SimpleAnalyzer:
    """Simplified analyzer for data questions."""
    
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
    
    def analyze_question(self, df: pd.DataFrame, question: str) -> Dict[str, Any]:
        """Analyze data based on user question."""
        result = {
            'success': False,
            'answer': None,
            'error': None,
            'method': 'fallback'
        }
        
        try:
            # Simple pattern matching for common questions
            question_lower = question.lower()
            
            if any(word in question_lower for word in ['produto', 'mais vendido', 'top produto']):
                analysis = df.groupby('product_id')['actual_quantity'].sum().sort_values(ascending=False).head(10)
                result['answer'] = f"Os produtos mais vendidos são:\n\n{analysis.to_string()}"
                result['success'] = True
                
            elif any(word in question_lower for word in ['local', 'maior volume', 'vendas por local']):
                analysis = df.groupby('local')['actual_quantity'].sum().sort_values(ascending=False)
                result['answer'] = f"Vendas por local:\n\n{analysis.to_string()}"
                result['success'] = True
                
            elif any(word in question_lower for word in ['total', 'vendas', 'receita']):
                total_revenue = (df['actual_quantity'] * df['actual_price']).sum()
                total_quantity = df['actual_quantity'].sum()
                result['answer'] = f"**Resumo de Vendas:**\n\n- Receita Total: R$ {total_revenue:,.2f}\n- Quantidade Total: {total_quantity:,.0f} unidades"
                result['success'] = True
                
            elif any(word in question_lower for word in ['diferença', 'planejado', 'realizado', 'variação']):
                df_temp = df.copy()
                df_temp['quantity_variance'] = df_temp['actual_quantity'] - df_temp['planned_quantity']
                df_temp['price_variance'] = df_temp['actual_price'] - df_temp['planned_price']
                
                avg_qty_var = df_temp['quantity_variance'].mean()
                avg_price_var = df_temp['price_variance'].mean()
                
                result['answer'] = f"**Análise de Variações:**\n\n- Variação média de quantidade: {avg_qty_var:.2f}\n- Variação média de preço: R$ {avg_price_var:.2f}"
                result['success'] = True
                
            elif any(word in question_lower for word in ['promoção', 'promocao', 'impacto']):
                promo_analysis = df.groupby('promotion_type').agg({
                    'actual_quantity': 'sum',
                    'actual_price': 'mean'
                }).round(2)
                result['answer'] = f"**Análise de Promoções:**\n\n{promo_analysis.to_string()}"
                result['success'] = True
                
            else:
                # Generate response using OpenAI
                response = self._generate_ai_response(df, question)
                result['answer'] = response
                result['success'] = True
                result['method'] = 'openai'
                
        except Exception as e:
            result['error'] = str(e)
            
        return result
    
    def _generate_ai_response(self, df: pd.DataFrame, question: str) -> str:
        """Generate AI response using OpenAI."""
        try:
            # Create data summary
            summary = f"""
            Dataset com {len(df)} registros e {len(df.columns)} colunas.
            Colunas: {', '.join(df.columns)}
            
            Estatísticas básicas:
            - Produtos únicos: {df['product_id'].nunique()}
            - Locais únicos: {df['local'].nunique()}
            - Receita total: R$ {(df['actual_quantity'] * df['actual_price']).sum():,.2f}
            - Quantidade total vendida: {df['actual_quantity'].sum():,.0f}
            """
            
            prompt = f"""
            Você é um analista de dados especializado em vendas. Com base no seguinte dataset:
            
            {summary}
            
            Responda à pergunta: {question}
            
            Forneça uma resposta clara, objetiva e com insights acionáveis.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Você é um analista de dados especializado em vendas."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Não foi possível gerar uma resposta detalhada. Erro: {str(e)}"

@st.cache_data
def load_data():
    """Load and cache the sales data."""
    try:
        df = pd.read_csv("sales.csv", sep=";")
        
        # Basic preprocessing
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        numeric_columns = ['planned_quantity', 'actual_quantity', 'planned_price', 'actual_price']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    except Exception as e:
        st.error(f"Erro ao carregar dados: {str(e)}")
        return pd.DataFrame()

def main():
    """Main application function."""
    
    # Header
    st.title("📊 Accenture Data Analyzer Agent")
    st.markdown("**Chatbot inteligente para análise de dados de vendas**")
    
    # Check API key
    api_key = os.getenv('OPENAI_API_KEY', '')
    if not api_key:
        st.error("🔑 **Chave da API OpenAI não configurada!**")
        st.info("Configure a variável OPENAI_API_KEY no arquivo .env")
        return
    
    # Load data
    if not st.session_state.data_loaded:
        with st.spinner("Carregando dados de vendas..."):
            st.session_state.df = load_data()
            if not st.session_state.df.empty:
                st.session_state.data_loaded = True
                st.success(f"✅ Dados carregados: {st.session_state.df.shape[0]} registros")
            else:
                st.error("❌ Erro ao carregar dados")
                return
    
    # Initialize analyzer
    analyzer = SimpleAnalyzer(api_key)
    
    # Sidebar with metrics
    with st.sidebar:
        st.subheader("📊 Métricas Gerais")
        
        if not st.session_state.df.empty:
            total_revenue = (st.session_state.df['actual_quantity'] * st.session_state.df['actual_price']).sum()
            total_quantity = st.session_state.df['actual_quantity'].sum()
            unique_products = st.session_state.df['product_id'].nunique()
            unique_locations = st.session_state.df['local'].nunique()
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Receita Total", f"R$ {total_revenue:,.2f}")
                st.metric("Produtos", unique_products)
            with col2:
                st.metric("Qtd. Vendida", f"{total_quantity:,.0f}")
                st.metric("Locais", unique_locations)
        
        st.subheader("💡 Perguntas de Exemplo")
        sample_questions = [
            "Qual produto foi mais vendido?",
            "Qual local teve maior volume de vendas?",
            "Qual foi o total de vendas?",
            "Qual a diferença entre planejado e realizado?",
            "Qual o impacto das promoções?"
        ]
        
        for i, question in enumerate(sample_questions):
            if st.button(question, key=f"sample_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                st.rerun()
    
    # Main chat interface
    tab1, tab2 = st.tabs(["💬 Chat", "📊 Analytics"])
    
    with tab1:
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Faça sua pergunta sobre os dados de vendas..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate response
            with st.chat_message("assistant"):
                with st.spinner("Analisando dados..."):
                    response = analyzer.analyze_question(st.session_state.df, prompt)
                    
                    if response['success']:
                        st.markdown(response['answer'])
                        
                        # Add assistant response to messages
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": response['answer']
                        })
                    else:
                        error_msg = response.get('error', 'Erro desconhecido')
                        st.error(f"❌ {error_msg}")
    
    with tab2:
        # Analytics tab
        if st.session_state.df.empty:
            st.warning("Carregue os dados primeiro para ver as análises.")
            return
        
        st.subheader("📈 Análises Visuais")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_revenue = (st.session_state.df['actual_quantity'] * st.session_state.df['actual_price']).sum()
            st.metric("Receita Total", f"R$ {total_revenue:,.2f}")
        
        with col2:
            total_quantity = st.session_state.df['actual_quantity'].sum()
            st.metric("Quantidade Vendida", f"{total_quantity:,.0f}")
        
        with col3:
            avg_price = st.session_state.df['actual_price'].mean()
            st.metric("Preço Médio", f"R$ {avg_price:.2f}")
        
        with col4:
            unique_products = st.session_state.df['product_id'].nunique()
            st.metric("Produtos Únicos", unique_products)
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Top 10 Produtos por Vendas")
            top_products = st.session_state.df.groupby('product_id')['actual_quantity'].sum().sort_values(ascending=False).head(10)
            fig = px.bar(x=top_products.index, y=top_products.values, 
                         labels={'x': 'Product ID', 'y': 'Quantidade Vendida'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Vendas por Local")
            sales_by_location = st.session_state.df.groupby('local')['actual_quantity'].sum()
            fig = px.pie(values=sales_by_location.values, names=sales_by_location.index)
            st.plotly_chart(fig, use_container_width=True)

if __name__ == "__main__":
    main()
