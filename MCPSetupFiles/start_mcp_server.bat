@echo off
REM Blender MCP Server Startup Script for Windows
REM This script starts the MCP server for Blender-Cursor connection

echo ================================================
echo   Starting Blender MCP Server for Cursor
echo ================================================
echo.

REM Check if uvx is available
where uvx >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: 'uv' is not installed!
    echo.
    echo Please install it first:
    echo   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
    echo.
    pause
    exit /b 1
)

echo Found uv package manager
echo.
echo Starting MCP server...
echo Default port: 9876
echo.
echo Keep this terminal open while working with Blender!
echo Press Ctrl+C to stop the server
echo.
echo ================================================
echo.

REM Start the MCP server
uvx blender-mcp

echo.
echo MCP Server stopped.
pause

