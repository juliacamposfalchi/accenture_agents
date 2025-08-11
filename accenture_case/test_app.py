import streamlit as st
import pandas as pd
import os

# Simple test app
st.title("🧪 Test - Accenture Data Analyzer")
st.write("Se você está vendo isso, o Streamlit está funcionando!")

# Test data loading
try:
    df = pd.read_csv("sales.csv")
    st.success(f"✅ Dados carregados: {df.shape[0]} registros, {df.shape[1]} colunas")
    st.dataframe(df.head())
except Exception as e:
    st.error(f"❌ Erro ao carregar dados: {str(e)}")

# Test API key
api_key = os.getenv('OPENAI_API_KEY', '')
if api_key:
    st.success("✅ Chave OpenAI configurada")
else:
    st.warning("⚠️ Chave OpenAI não encontrada")

st.write("**Próximo passo:** Se este teste funcionar, vamos corrigir a aplicação principal!")
