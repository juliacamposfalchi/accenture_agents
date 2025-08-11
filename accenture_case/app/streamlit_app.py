"""
Streamlit application for the Data Analyzer Agent.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict
import os
import sys

# Add app directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from orchestrator import DataAnalysisOrchestrator
from utils import (
    setup_logging, load_env_vars, validate_api_keys, 
    get_sample_questions, display_metrics_sidebar
)


def initialize_app():
    """Initialize the Streamlit application."""
    # Page configuration
    st.set_page_config(
        page_title="Accenture Data Analyzer Agent",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Load environment variables
    env_vars = load_env_vars()
    
    # Setup logging
    setup_logging(
        log_level=env_vars.get('LOG_LEVEL', 'INFO'),
        log_file=env_vars.get('LOG_FILE', 'app.log')
    )
    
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
        'openai': bool(env_vars.get('OPENAI_API_KEY'))
    }
    
    return validation


def setup_session_state():
    """Initialize session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'orchestrator' not in st.session_state:
        st.session_state.orchestrator = None
    
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    
    if 'df' not in st.session_state:
        st.session_state.df = pd.DataFrame()


def validate_setup(env_vars):
    """Validate that the application is properly configured."""
    api_validation = validate_api_keys(env_vars)
    
    if not api_validation['openai']:
        st.error("🔑 **Chave da API OpenAI não configurada!**")
        st.info("Por favor, configure a variável OPENAI_API_KEY no arquivo .env")
        st.code("OPENAI_API_KEY=sua_chave_aqui")
        return False
    
    st.success("✅ Configuração validada - usando OpenAI para PandasAI e geração de linguagem")
    return True


def load_data():
    """Load and cache the sales data."""
    if not st.session_state.data_loaded:
        with st.spinner("Carregando dados de vendas..."):
            loader = DataLoader()
            st.session_state.df = loader.load_data()
            
            if not st.session_state.df.empty:
                st.session_state.data_loaded = True
                st.success(f"✅ Dados carregados: {st.session_state.df.shape[0]} registros")
            else:
                st.error("❌ Erro ao carregar dados do arquivo sales.csv")
                return False
    
    return True


def initialize_orchestrator(env_vars):
    """Initialize the data analysis orchestrator."""
    if st.session_state.orchestrator is None:
        with st.spinner("Inicializando agentes de IA..."):
            try:
                st.session_state.orchestrator = DataAnalysisOrchestrator(
                    openai_api_key=env_vars['OPENAI_API_KEY']
                )
                st.success("🤖 Agentes inicializados com sucesso! (PandasAI + OpenAI)")
            except Exception as e:
                st.error(f"❌ Erro ao inicializar agentes: {str(e)}")
                return False
    
    return True


def display_header():
    """Display the application header."""
    st.title("📊 Accenture Data Analyzer Agent")
    st.markdown("""
    **Chatbot inteligente para análise de dados de vendas**
    
    Faça perguntas sobre os dados em linguagem natural e receba análises detalhadas!
    """)


def display_data_overview():
    """Display data overview in the sidebar."""
    if not st.session_state.df.empty:
        display_metrics_sidebar(st.session_state.df)
        
        with st.sidebar:
            st.subheader("📋 Informações do Dataset")
            
            # Dataset info
            info_expander = st.expander("Detalhes dos Dados", expanded=False)
            with info_expander:
                st.write(f"**Linhas:** {st.session_state.df.shape[0]:,}")
                st.write(f"**Colunas:** {st.session_state.df.shape[1]}")
                st.write("**Colunas disponíveis:**")
                for col in st.session_state.df.columns:
                    st.write(f"• {col}")
            
            # Sample data
            sample_expander = st.expander("Amostra dos Dados", expanded=False)
            with sample_expander:
                st.dataframe(st.session_state.df.head(3), use_container_width=True)


def display_sample_questions():
    """Display sample questions for user guidance."""
    with st.sidebar:
        st.subheader("💡 Perguntas de Exemplo")
        
        sample_questions = get_sample_questions()
        
        for i, question in enumerate(sample_questions[:5]):
            if st.button(question, key=f"sample_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                st.rerun()


def display_chat_interface():
    """Display the main chat interface."""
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
                response = st.session_state.orchestrator.process_question(
                    prompt, 
                    st.session_state.df
                )
                
                if response['success']:
                    st.markdown(response['final_response'])
                    
                    # Display additional info in expander
                    with st.expander("ℹ️ Detalhes da Análise", expanded=False):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Método:** {response.get('method_used', 'N/A')}")
                            st.write(f"**Tempo:** {response.get('execution_time', 0):.2f}s")
                            st.write(f"**Tokens:** {response.get('tokens_used', 0)}")
                        
                        with col2:
                            if response.get('code_generated'):
                                st.code(response['code_generated'], language='python')
                    
                    # Add assistant response to messages
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": response['final_response']
                    })
                
                else:
                    error_msg = response.get('error', 'Erro desconhecido')
                    st.error(f"❌ {error_msg}")
                    
                    if response.get('final_response'):
                        st.markdown(response['final_response'])
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": response['final_response']
                        })


def display_analytics_tab():
    """Display analytics and visualizations tab."""
    if st.session_state.df.empty:
        st.warning("Carregue os dados primeiro para ver as análises.")
        return
    
    st.subheader("📈 Análises Visuais")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = st.session_state.df['revenue'].sum() if 'revenue' in st.session_state.df.columns else 0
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
    
    # Time series if date column exists
    if 'date' in st.session_state.df.columns:
        st.subheader("Evolução das Vendas no Tempo")
        daily_sales = st.session_state.df.groupby('date')['revenue'].sum().reset_index()
        fig = px.line(daily_sales, x='date', y='revenue', 
                      labels={'date': 'Data', 'revenue': 'Receita'})
        st.plotly_chart(fig, use_container_width=True)


def display_conversation_summary():
    """Display conversation summary."""
    if st.session_state.orchestrator and st.session_state.orchestrator.conversation_history:
        with st.sidebar:
            st.subheader("📝 Resumo da Conversa")
            
            if st.button("Gerar Resumo", use_container_width=True):
                with st.spinner("Gerando resumo..."):
                    summary = st.session_state.orchestrator.get_conversation_summary()
                    if summary:
                        st.markdown(summary)
                    else:
                        st.info("Não foi possível gerar o resumo.")
            
            # Stats
            stats = st.session_state.orchestrator.get_stats()
            st.write(f"**Perguntas:** {stats['total_questions']}")
            
            if st.button("Limpar Histórico", use_container_width=True):
                st.session_state.orchestrator.clear_history()
                st.session_state.messages = []
                st.success("Histórico limpo!")
                st.rerun()


def main():
    """Main application function."""
    # Initialize app
    env_vars = initialize_app()
    setup_session_state()
    
    # Validate setup
    if not validate_setup(env_vars):
        return
    
    # Load data
    if not load_data():
        return
    
    # Initialize orchestrator
    if not initialize_orchestrator(env_vars):
        return
    
    # Display header
    display_header()
    
    # Create tabs
    tab1, tab2 = st.tabs(["💬 Chat", "📊 Analytics"])
    
    with tab1:
        # Main chat interface
        display_chat_interface()
    
    with tab2:
        # Analytics tab
        display_analytics_tab()
    
    # Sidebar content
    display_data_overview()
    display_sample_questions()
    display_conversation_summary()


if __name__ == "__main__":
    main()
