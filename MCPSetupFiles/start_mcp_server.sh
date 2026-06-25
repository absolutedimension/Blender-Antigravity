#!/bin/bash

# Blender MCP Server Startup Script
# This script starts the MCP server for Blender-Cursor connection

echo "================================================"
echo "  Starting Blender MCP Server for Cursor"
echo "================================================"
echo ""

# Check if uv is installed
if ! command -v uvx &> /dev/null; then
    echo "❌ Error: 'uv' is not installed!"
    echo ""
    echo "Please install it first:"
    echo "  macOS:   brew install uv"
    echo "  Linux:   curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo ""
    exit 1
fi

echo "✓ Found uv package manager"
echo ""
echo "Starting MCP server..."
echo "Default port: 9876"
echo ""
echo "Keep this terminal open while working with Blender!"
echo "Press Ctrl+C to stop the server"
echo ""
echo "================================================"
echo ""

# Add UV to PATH
export PATH="$HOME/.local/bin:$PATH"

# Start the MCP server
uvx blender-mcp

# This line will only execute if the server stops
echo ""
echo "MCP Server stopped."

