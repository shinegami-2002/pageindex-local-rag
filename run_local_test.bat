@echo off
setlocal enabledelayedexpansion

:: Load .env file if it exists
if exist .env (
    for /f "usebackq tokens=1,* delims==" %%a in (".env") do (
        set "line=%%a"
        if not "!line:~0,1!"=="#" (
            if not "%%a"=="" set "%%a=%%b"
        )
    )
)

:: Set defaults
if not defined OLLAMA_MODEL set OLLAMA_MODEL=qwen2.5:32b
if not defined OLLAMA_BASE_URL set OLLAMA_BASE_URL=http://localhost:11434/v1

:: Check if a file path was provided
if "%~1"=="" (
    echo Usage: run_local_test.bat ^<path-to-pdf-or-md^>
    echo Example: run_local_test.bat test_data\pokemon_guide.md
    echo Example: run_local_test.bat mydoc.pdf
    exit /b 1
)

set "FILE_PATH=%~1"

if not exist "%FILE_PATH%" (
    echo Error: File not found: %FILE_PATH%
    exit /b 1
)

:: Check if Ollama is running
echo Checking Ollama...
curl -s http://localhost:11434 >nul 2>&1
if errorlevel 1 (
    echo Error: Ollama is not running.
    echo Start it with: ollama serve
    echo Then pull a model: ollama pull %OLLAMA_MODEL%
    exit /b 1
)
echo Ollama is running.

:: Determine file type
set "EXT=%~x1"
if /i "%EXT%"==".pdf" (
    set "FILE_FLAG=--pdf_path"
    set "RAG_FLAG=--pdf"
) else if /i "%EXT%"==".md" (
    set "FILE_FLAG=--md_path"
    set "RAG_FLAG=--tree"
) else if /i "%EXT%"==".markdown" (
    set "FILE_FLAG=--md_path"
    set "RAG_FLAG=--tree"
) else (
    echo Error: Unsupported file type. Use .pdf or .md
    exit /b 1
)

:: Step 1: Generate tree
echo.
echo === Step 1: Generating tree structure ===
echo Model: %OLLAMA_MODEL%
echo File: %FILE_PATH%
echo.

python run_pageindex.py %FILE_FLAG% "%FILE_PATH%" --model %OLLAMA_MODEL% --if-add-node-text yes

:: Step 2: Find the latest generated tree JSON
set "TREE_FILE="
for /f "delims=" %%f in ('dir /b /o-d results\*_structure.json 2^>nul') do (
    if not defined TREE_FILE set "TREE_FILE=results\%%f"
)

if not defined TREE_FILE (
    echo Error: No tree JSON found in results\
    exit /b 1
)

:: Step 3: Interactive query mode
echo.
echo === Step 2: Interactive query mode ===
echo Tree: %TREE_FILE%
echo.

python local_rag.py --provider ollama --model %OLLAMA_MODEL% --tree "%TREE_FILE%" --interactive

endlocal
