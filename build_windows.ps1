$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

& .\.venv\Scripts\python.exe -m pip install "pyinstaller>=6.10,<7"
if ($LASTEXITCODE -ne 0) { throw "Не удалось установить PyInstaller." }

& .\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --name TaskManager --collect-all django --collect-all tasks --collect-all task_tracker --add-data "templates;templates" desktop_launcher.py
if ($LASTEXITCODE -ne 0) { throw "Сборка TaskManager.exe завершилась с ошибкой." }

$archive = Join-Path $projectRoot "dist\TaskManager-Windows.zip"
if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive -Force }
Compress-Archive -Path (Join-Path $projectRoot "dist\TaskManager\*") -DestinationPath $archive
Write-Host "Готово: $archive"
Write-Host "Для переноса скопируйте ZIP на другой Windows-компьютер, распакуйте его и запустите TaskManager.exe."
