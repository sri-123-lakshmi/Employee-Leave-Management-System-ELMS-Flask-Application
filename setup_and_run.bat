@echo off
echo ===============================================
echo Employee Leave Management System (ELMS) Setup
echo ===============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

echo Installing dependencies...
echo This may take a few minutes...
echo.

REM Upgrade pip first
python -m pip install --upgrade pip

REM Install dependencies one by one to avoid build issues
python -m pip install Flask==2.3.3
python -m pip install Flask-SQLAlchemy==3.0.5
python -m pip install Flask-Login==0.6.3
python -m pip install Flask-WTF==1.1.1
python -m pip install WTForms==3.0.1
python -m pip install Werkzeug==2.3.7
python -m pip install python-dateutil==2.8.2
python -m pip install email-validator==2.0.0
python -m pip install python-dotenv==1.0.0

if errorlevel 1 (
    echo ERROR: Failed to install some dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo.
echo Testing setup...
python test_setup.py

if errorlevel 1 (
    echo Setup test failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Setup completed successfully!
echo ===============================================
echo.
echo Starting the application...
echo.

python run.py

pause
