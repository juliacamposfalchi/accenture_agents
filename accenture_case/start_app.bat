@echo off
echo Iniciando Accenture Data Analyzer Agent...
echo.
echo Verificando dependencias...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
)

echo.
echo Iniciando aplicacao Streamlit...
echo Acesse: http://localhost:8501
echo.
echo Para parar a aplicacao, pressione Ctrl+C
echo.

streamlit run app/streamlit_app.py --server.port=8501 --server.address=localhost

pause
