# ============================================================
#  AI Debate Bot — lanzador para Windows (PowerShell)
#  1. Pega tus API keys debajo.
#  2. Ejecuta LANZAR.bat (o este script directamente).
# ============================================================

# --- PEGA TUS API KEYS AQUI ---------------------------------
$env:ANTHROPIC_API_KEY = "TU_API_KEY_DE_ANTHROPIC"
$env:GOOGLE_API_KEY    = ""   # opcional: solo para el agente Gemini
# ------------------------------------------------------------

if ($env:ANTHROPIC_API_KEY -eq "TU_API_KEY_DE_ANTHROPIC") {
    Write-Host "AVISO: edita run.ps1 y pega tu API key de Anthropic." -ForegroundColor Yellow
}

Write-Host "Instalando dependencias..." -ForegroundColor Cyan
python -m pip install -q -r "$PSScriptRoot\requirements.txt"

Write-Host "Lanzando AI Debate Bot en http://localhost:8501 ..." -ForegroundColor Green
python -m streamlit run "$PSScriptRoot\app.py"
