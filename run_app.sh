#!/bin/bash

echo "=========================================="
echo "  Iniciando Gerador de Graficos (Heatmap)"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "[ERRO] Python3 não encontrado! Por favor, instale o Python3 antes de continuar."
    exit 1
fi

# Check if virtual environment exists, if not create it
if [ ! -d "venv" ]; then
    echo "[INFO] Criando ambiente virtual..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "[INFO] Verificando e instalando dependencias..."
pip install -r requirements.txt

# Run the app allowing external access
echo "[INFO] Iniciando o Streamlit..."
streamlit run Streamlit3.py --server.address 0.0.0.0
