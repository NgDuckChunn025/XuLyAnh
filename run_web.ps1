Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONIOENCODING = 'utf-8'
if (-not (Test-Path -LiteralPath "$PSScriptRoot\venv\Scripts\python.exe")) {
    Write-Error 'Chua co venv. Chay: python -m venv venv; .\venv\Scripts\python.exe -m pip install -r requirements.txt'
    exit 1
}
& "$PSScriptRoot\venv\Scripts\python.exe" -m streamlit run "$PSScriptRoot\streamlit_app.py" --server.address=127.0.0.1 --server.port=8501
