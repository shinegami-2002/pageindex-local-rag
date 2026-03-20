#!/usr/bin/env bash
set -euo pipefail

# Load environment variables
if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

OLLAMA_MODEL="${OLLAMA_MODEL:-qwen2.5:32b}"

# Check if a PDF path was provided
if [ -z "${1:-}" ]; then
    echo "Usage: ./run_local_test.sh <path-to-pdf>"
    echo "Example: ./run_local_test.sh mydoc.pdf"
    exit 1
fi

PDF_PATH="$1"

if [ ! -f "$PDF_PATH" ]; then
    echo "Error: File not found: $PDF_PATH"
    exit 1
fi

# Check if Ollama is running
echo "Checking Ollama..."
if ! curl -s http://localhost:11434 > /dev/null 2>&1; then
    echo "Error: Ollama is not running."
    echo "Start it with: ollama serve"
    echo "Then pull a model: ollama pull $OLLAMA_MODEL"
    exit 1
fi
echo "Ollama is running."

# Check if the model is available
echo "Checking model: $OLLAMA_MODEL"
if ! ollama list 2>/dev/null | grep -q "$OLLAMA_MODEL"; then
    echo "Warning: Model '$OLLAMA_MODEL' may not be pulled yet."
    echo "Run: ollama pull $OLLAMA_MODEL"
    echo "Continuing anyway (Ollama will pull automatically if needed)..."
fi

# Step 1: Generate tree
echo ""
echo "=== Step 1: Generating tree structure ==="
echo "Model: $OLLAMA_MODEL"
echo "PDF: $PDF_PATH"
echo ""

python3 run_pageindex.py \
    --pdf_path "$PDF_PATH" \
    --model "$OLLAMA_MODEL" \
    --if-add-node-text yes

# Step 2: Find the latest generated tree JSON
TREE_FILE=$(ls -t results/*_structure.json 2>/dev/null | head -1)

if [ -z "$TREE_FILE" ]; then
    echo "Error: No tree JSON found in results/"
    exit 1
fi

echo ""
echo "=== Step 2: Interactive query mode ==="
echo "Tree: $TREE_FILE"
echo ""

python3 local_rag.py \
    --provider ollama \
    --model "$OLLAMA_MODEL" \
    --tree "$TREE_FILE" \
    --interactive
