@echo off
echo ==========================================
echo    IPL ANALYSIS PROJECT LAUNCHER
echo ==========================================
echo.
echo [1/3] Checking for Python libraries...
pip install streamlit pandas matplotlib seaborn
echo.
echo [2/3] Starting the Dashboard...
echo (A browser window will open automatically)
echo.
streamlit run c:\Users\nagam\OneDrive\Desktop\data\ipl_dashboard_app.py
echo.
echo ==========================================
pause
