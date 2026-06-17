@echo off
chcp 65001
echo ========================================
echo 🚀 Consul 服务发现启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo ✅ Python检查通过

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 检查虚拟环境
if not exist "venv\" (
    echo 📦 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ 虚拟环境创建失败
        pause
        pause
        exit /b 1
    )
)

echo 📦 激活虚拟环境...
call venv\Scripts\activate

echo 📦 安装依赖...
pip install -r requirements.txt

echo.
echo ========================================
echo 🏥 启动健康检查服务...
echo ========================================
start "健康检查服务" cmd /k "python health_check.py"

REM 等待一下让健康检查服务启动
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo 🤖 启动服务发现...
echo ========================================
python service_discovery.py

pause

