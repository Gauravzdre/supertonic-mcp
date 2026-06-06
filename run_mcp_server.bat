@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%CD%"
set "SUPERTONIC_MCP_OUTPUT_DIR=%CD%\outputs\mcp"
set "FASTMCP_SHOW_SERVER_BANNER=false"
python -u -m mcp_server
