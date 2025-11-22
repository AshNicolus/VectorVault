<#
Quickstart helper for VectorVault (PowerShell)

Usage examples (run from project root):

# Install dependencies only
.\quickstart.ps1 -InstallOnly

# Create venv, install deps and start both Streamlit and FastAPI in new windows
.\quickstart.ps1 -RunBoth

# Start only Streamlit (after installing)
.\quickstart.ps1 -RunStreamlit

# Start only FastAPI (after installing)
.\quickstart.ps1 -RunAPI

Note: PowerShell may block script execution; to run just for this process use:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
# then run the script.
#
# This script will:
# - create a `.venv` virtual environment if missing
# - install packages from requirements.txt into the venv
# - optionally open new PowerShell windows to run Streamlit and/or Uvicorn
#
#
Param(
    [switch]$InstallOnly,
    [switch]$RunStreamlit,
    [switch]$RunAPI,
    [switch]$RunBoth
)

$root = Split-Path -Parent $MyInvocation.MyCommand.Definition
Write-Host "Project root: $root"

Set-Location $root

if (-not (Test-Path (Join-Path $root ".venv"))) {
    Write-Host "Creating virtual environment at $root\.venv ..."
    python -m venv (Join-Path $root ".venv") | Out-Null
} else {
    Write-Host "Virtual environment already exists: $root\.venv"
}

$pipPath = Join-Path $root ".venv\Scripts\pip.exe"
if (-not (Test-Path $pipPath)) {
    Write-Host "pip not found in venv; installing requirements using python -m pip ..."
    python -m pip install --upgrade pip
    python -m pip install -r (Join-Path $root "requirements.txt")
} else {
    Write-Host "Installing requirements into venv..."
    & $pipPath install --upgrade pip
    & $pipPath install -r (Join-Path $root "requirements.txt")
}

if ($InstallOnly) {
    Write-Host "Install-only mode complete. Activate the venv with: .\\.venv\\Scripts\\Activate.ps1"
    exit 0
}

if ($RunBoth) { $RunStreamlit = $true; $RunAPI = $true }

if ($RunStreamlit) {
    $streamlitCmd = "& '$root\\.venv\\Scripts\\Activate.ps1'; cd '$root'; streamlit run app.py"
    Start-Process -FilePath "pwsh" -ArgumentList "-NoExit", "-Command", $streamlitCmd
    Write-Host "Started Streamlit in a new PowerShell window."
}

if ($RunAPI) {
    $apiCmd = "& '$root\\.venv\\Scripts\\Activate.ps1'; cd '$root'; uvicorn src.api:app --reload --port 8000"
    Start-Process -FilePath "pwsh" -ArgumentList "-NoExit", "-Command", $apiCmd
    Write-Host "Started FastAPI (uvicorn) in a new PowerShell window."
}

if (-not $RunStreamlit -and -not $RunAPI) {
    Write-Host "No run flags provided. If you want to start the apps, re-run with -RunStreamlit, -RunAPI or -RunBoth."
}

Write-Host "Quickstart script finished."
