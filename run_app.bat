@echo off
echo ==========================================
echo   Iniciando Gerador de Graficos (Heatmap)
echo ==========================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado! Por favor, instale o Python antes de continuar.
    pause
    exit /b
)

REM Check if virtual environment exists, if not create it
if not exist "venv" (
    echo [INFO] Criando ambiente virtual...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies
echo [INFO] Verificando e instalando dependencias...
pip install -r requirements.txt

REM Run the app allowing external access
echo [INFO] Iniciando o Streamlit (Acessivel na rede)...
streamlit run Streamlit3.py --server.address 0.0.0.0

pause
