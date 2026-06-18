@echo off
echo [SentimentCI] Arret des anciens processus...
taskkill /F /IM python.exe /T >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8004 "') do taskkill /F /PID %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173 "') do taskkill /F /PID %%a >nul 2>&1
timeout /t 2 /nobreak >nul
echo [SentimentCI] Demarrage API...
start "API SentimentCI" cmd /k "cd /d %~dp0mon_projet && C:\Python314\python.exe -m uvicorn api.app:app --port 8004"
timeout /t 3 /nobreak >nul
echo [SentimentCI] Demarrage Frontend...
start "Frontend SentimentCI" cmd /k "cd /d %~dp0frontend && npm run dev"
echo [SentimentCI] Pret sur http://localhost:5173
