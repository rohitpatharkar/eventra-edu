@echo off
title Eventra Live Server Launcher
echo ======================================================================
echo                Eventra - College Event Management System
echo                Starting Localhost & Live Client Tunnel
echo ======================================================================
echo.

:: Start Streamlit server in the background
echo [1/2] Starting Streamlit App on port 8501...
start "Eventra Streamlit" py -m streamlit run app.py --server.port 8501 --server.headless true

:: Wait 3 seconds for Streamlit to initialize
timeout /t 3 /nobreak >nul

:: Start Cloudflare live tunnel
echo [2/2] Generating Live Public URL for Clients...
echo (Share the https://*.trycloudflare.com link shown below with your client)
echo.
C:\Users\ROHIT\cloudflared.exe tunnel --url http://localhost:8501

pause
