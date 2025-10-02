@echo off
title Bybit Trading Bot
color 0a

:: Устанавливаем кодировку UTF-8
chcp 65001 >nul

echo.
echo Запуск торгового бота для Bybit Testnet...
echo.

:: Проверяем, установлен ли Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python не найден. Убедитесь, что Python 3.12+ установлен и добавлен в PATH.
    pause
    exit /b 1
)

:: Переходим в папку проекта
cd /d "C:\Users\AMD AM4 B550\Desktop\crypto_trading_bot"

:: Проверяем наличие requirements.txt
if not exist "requirements.txt" (
    echo Файл requirements.txt не найден.
    pause
    exit /b 1
)

:: Устанавливаем зависимости (если ещё не установлены)
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo Ошибка при установке зависимостей.
    pause
    exit /b 1
)

echo.
echo Зависимости установлены или уже актуальны.
echo.

:: Запускаем бота
echo Запуск бота... (нажмите Ctrl+C для остановки)
python bot.py

echo.
echo Бот остановлен.
pause