$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path '.\sa-solver.exe')) { throw 'Build sa-solver.exe in MSYS2 UCRT64 first.' }
py -3 -m pip install --requirement requirements-build.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
py -3 -m PyInstaller --noconfirm --clean --onefile --console --name CatecashWorker --add-binary 'sa-solver.exe;.' worker.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$worker = Resolve-Path '.\dist\CatecashWorker.exe'
py -3 -m PyInstaller --noconfirm --clean --onedir --windowed --name CatecashMiner --add-binary 'sa-solver.exe;.' app.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Copy-Item $worker '.\dist\CatecashMiner\CatecashWorker.exe'
if (Test-Path '.\catecash-template-helper.exe') {
    Copy-Item '.\catecash-template-helper.exe' '.\dist\CatecashMiner\catecash-template-helper.exe'
}
Write-Host 'Application: dist\CatecashMiner\CatecashMiner.exe'
