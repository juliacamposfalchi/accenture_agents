# 📊 Accenture Data Analyzer Agent

Um chatbot inteligente para análise de dados de vendas usando agentes de IA com **PandasAI** e **OpenAI**.

## 🎯 Visão Geral

Esta aplicação permite que usuários façam perguntas em linguagem natural sobre dados de vendas e recebam análises detalhadas e insights acionáveis. O sistema utiliza uma arquitetura de múltiplos agentes para processar consultas e gerar respostas explicativas.

## 🏗️ Arquitetura

### Componentes Principais

- **Analyst Agent** (`PandasAI`): Interpreta perguntas em linguagem natural e gera código Python para análise
- **Language Agent** (`OpenAI`): Gera respostas explicativas e insights em linguagem natural
- **Orchestrator**: Coordena a interação entre os agentes
- **Data Loader**: Carrega e preprocessa os dados CSV
- **Streamlit Interface**: Interface web interativa tipo chatbot

### Fluxo de Processamento

```
Pergunta do Usuário → PandasAI → Código Python → Execução → Resultado → OpenAI → Resposta Final
```

## 🚀 Funcionalidades

### ✅ Funcionalidades Implementadas

- 🤖 **Chatbot inteligente** com interface Streamlit
- 📊 **Análise de dados** usando PandasAI
- 💬 **Respostas explicativas** com OpenAI
- 🔄 **Sistema de fallback** para análises manuais
- 📈 **Visualizações interativas** com Plotly
- 🛡️ **Execução segura** de código gerado
- 📝 **Histórico de conversas** e resumos
- 🔧 **Configuração via variáveis de ambiente**
- 🐳 **Containerização** com Docker

### 🎯 Over-Engineering Features

- **Cache inteligente** para otimização de performance
- **Validação e sanitização** do código gerado
- **Logging estruturado** com Loguru
- **Múltiplos métodos de análise** (PandasAI + fallback)
- **Métricas de performance** e estatísticas de uso
- **Interface responsiva** com sidebar informativa
- **Tratamento robusto de erros** com mensagens amigáveis

## 📁 Estrutura do Projeto

```
accenture_multiagent_v3/
├── Dockerfile                  # Container configuration
├── README.md                   # Este arquivo
├── requirements.txt            # Dependências Python
├── .env                        # Variáveis de ambiente (template)
├── sales.csv                   # Dataset de vendas
└── app/
    ├── streamlit_app.py        # ✅ Interface chatbot com Streamlit
    ├── data_loader.py          # Carrega e limpa o DataFrame
    ├── orchestrator.py         # Coordena os dois agentes
    ├── agents/
    │   ├── analyst_agent.py    # PandasAI para análise
    │   └── language_agent.py   # OpenAI para respostas explicativas
    └── utils.py                # Funções auxiliares
```

## 🔧 Configuração e Instalação

### Pré-requisitos

- Python 3.11+
- Chave da API OpenAI
- Chave da API PandasAI (opcional, usa OpenAI como fallback)

### 1. Configuração do Ambiente

```bash
# Clone ou baixe o projeto
cd accenture_multiagent_v3

# Instale as dependências
pip install -r requirements.txt
```

### 2. Configuração das APIs

Edite o arquivo `.env` com suas chaves de API:

```env
# OpenAI API Configuration (OBRIGATÓRIO)
OPENAI_API_KEY=sk-your-openai-api-key-here

# PandasAI API Configuration (OPCIONAL)
PANDASAI_API_KEY=your-pandasai-api-key-here

# Application Configuration
APP_TITLE=Accenture Data Analyzer Agent
APP_DESCRIPTION=AI-powered data analysis chatbot for sales data
DEBUG_MODE=False

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=app.log
```

### 3. Execução Local

```bash
# Execute a aplicação Streamlit
streamlit run app/streamlit_app.py

# A aplicação estará disponível em: http://localhost:8501
```

### 4. Execução com Docker

```bash
# Build da imagem
docker build -t accenture-data-analyzer .

# Execute o container
docker run -p 8501:8501 --env-file .env accenture-data-analyzer

# Acesse: http://localhost:8501
```

## 📊 Dataset

O arquivo `sales.csv` contém dados de vendas com as seguintes colunas:

- **product_id**: Identificador único do produto
- **local**: Local onde a venda foi realizada
- **date**: Data da venda
- **planned_quantity**: Quantidade planejada para venda
- **actual_quantity**: Quantidade realmente vendida
- **planned_price**: Preço planejado do produto
- **promotion_type**: Tipo de promoção aplicada (se houver)
- **actual_price**: Preço real praticado na venda
- **service_level**: Nível de serviço associado à venda

### Métricas Calculadas Automaticamente

- **quantity_variance**: Diferença entre quantidade real e planejada
- **price_variance**: Diferença entre preço real e planejado
- **revenue**: Receita (quantidade × preço real)
- **planned_revenue**: Receita planejada
- **revenue_variance**: Diferença entre receita real e planejada

## 💡 Exemplos de Uso

### Perguntas Suportadas

```
✅ "Qual produto foi mais vendido?"
✅ "Qual local teve maior volume de vendas?"
✅ "Qual foi o total de vendas no último mês?"
✅ "Qual a diferença entre quantidade planejada e realizada?"
✅ "Qual o impacto das promoções no preço?"
✅ "Quais produtos tiveram maior variação de preço?"
✅ "Como está a distribuição de vendas por local?"
✅ "Qual o período com maiores vendas?"
✅ "Quais promoções foram mais efetivas?"
```

### Interface do Chatbot

1. **Chat Principal**: Interface conversacional para fazer perguntas
2. **Analytics Tab**: Visualizações e métricas pré-construídas
3. **Sidebar**: Métricas gerais, perguntas de exemplo, e resumos
4. **Histórico**: Acompanhamento de conversas e estatísticas

## 🛠️ Tecnologias Utilizadas

### Core Dependencies
- **Streamlit 1.29.0**: Interface web interativa
- **Pandas 2.1.4**: Manipulação de dados
- **PandasAI 1.5.17**: Análise de dados com IA
- **OpenAI 1.6.1**: Geração de linguagem natural
- **LangChain 0.1.0**: Framework para aplicações de IA

### Visualização
- **Plotly 5.17.0**: Gráficos interativos
- **Matplotlib 3.8.2**: Visualizações estáticas
- **Seaborn 0.13.0**: Visualizações estatísticas

### Utilities
- **Loguru 0.7.2**: Logging estruturado
- **Python-dotenv 1.0.0**: Gerenciamento de variáveis de ambiente
- **Pydantic 2.5.2**: Validação de dados

## 🔒 Segurança

### Medidas Implementadas

- **Validação de código**: Verificação de padrões perigosos antes da execução
- **Ambiente restrito**: Execução em namespace limitado
- **Sanitização de entrada**: Limpeza de inputs maliciosos
- **Usuário não-root**: Container executa com usuário limitado
- **Logs de auditoria**: Rastreamento de todas as operações

### Padrões Bloqueados

```python
# Exemplos de código que é automaticamente bloqueado:
import os                    # ❌ Bloqueado
exec(user_input)            # ❌ Bloqueado
open('/etc/passwd')         # ❌ Bloqueado
df.to_sql()                 # ❌ Bloqueado
```

## 🚀 Deployment

### Opções de Deploy

1. **Local**: `streamlit run app/streamlit_app.py`
2. **Docker**: `docker run -p 8501:8501 accenture-data-analyzer`
3. **Cloud**: Deploy em Streamlit Cloud, Heroku, ou AWS

### Variáveis de Ambiente para Produção

```env
OPENAI_API_KEY=your-production-key
DEBUG_MODE=False
LOG_LEVEL=WARNING
```

## 🧪 Testes

```bash
# Execute os testes (se implementados)
pytest

# Verificação de código
black app/
flake8 app/
```

## 📈 Monitoramento

### Métricas Disponíveis

- **Tempo de resposta** por pergunta
- **Tokens utilizados** por consulta
- **Taxa de sucesso** das análises
- **Métodos utilizados** (PandasAI vs Fallback)
- **Histórico de conversas**

### Logs

```bash
# Visualizar logs em tempo real
tail -f app.log

# Logs estruturados incluem:
# - Timestamp
# - Nível de log
# - Função/linha
# - Mensagem detalhada
```

## 🤝 Contribuição

### Próximas Funcionalidades

- [ ] Suporte a múltiplos datasets
- [ ] Exportação de relatórios
- [ ] Integração com bancos de dados
- [ ] API REST para integração
- [ ] Autenticação de usuários
- [ ] Dashboard administrativo

### Desenvolvimento

```bash
# Setup de desenvolvimento
pip install -r requirements.txt
pip install pytest black flake8

# Executar em modo debug
DEBUG_MODE=True streamlit run app/streamlit_app.py
```

## 📞 Suporte

Para dúvidas ou problemas:

1. Verifique os logs em `app.log`
2. Confirme se as APIs estão configuradas
3. Teste com perguntas simples primeiro
4. Verifique a conectividade de rede

## 📄 Licença

Este projeto foi desenvolvido para o teste prático da Accenture.

---

**Desenvolvido com ❤️ usando Python, Streamlit, PandasAI e OpenAI**
