# Running PageIndex Locally with Ollama

Run the full PageIndex RAG pipeline (tree generation + querying) 100% locally with zero API costs.

## Test Results (Qwen3 32B on Ollama)

Successfully tested on a Windows machine with 48GB VRAM / 128GB RAM.

### Tree Generation
The pipeline detected the table of contents, built a hierarchical tree with 16 nodes, and self-corrected to 86.67% accuracy before auto-fixing remaining issues.

![Tree Generation](docs/test-results/01-tree-generation.png)

### Query: "What type is Pikachu?"
Simple lookup. Retrieved 2 relevant nodes (Starter Pokemon, Electric Type Pokemon) and answered correctly.

![Pikachu Query](docs/test-results/02-query-pikachu.png)

### Query: "Which starter Pokemon has the highest base speed stat across all three generations?"
Multi-hop reasoning across 3 sections. Retrieved all 3 starter nodes, compared 9 Pokemon, correctly identified Treecko (Speed 70).

![Starter Speed Query](docs/test-results/04-query-starter-speed.png)

### Query: "What legendary Pokemon are weak to Electric type attacks?"
Cross-section reasoning. Retrieved Legendary nodes + Type Effectiveness chart, cross-referenced types, identified all 7 correct legendaries.

![Legendary Weakness Query](docs/test-results/03-query-legendary-weakness.png)

## Prerequisites

### 1. Install Ollama

Download from https://ollama.ai or:

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Pull a model

```bash
ollama pull qwen2.5:32b
```

### 3. Install Python dependencies

```bash
pip3 install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env if you want a different model or Ollama URL
```

## Quick Start

```bash
# Make the test script executable
chmod +x run_local_test.sh

# Run it on any PDF
./run_local_test.sh mydoc.pdf
```

This will:
1. Generate a tree structure from the PDF using Ollama
2. Drop you into interactive query mode where you can ask questions about the document

## Manual Usage

### Tree generation only

```bash
python3 run_pageindex.py --pdf_path mydoc.pdf --model qwen2.5:32b --if-add-node-text yes
```

### Query an existing tree

```bash
# Interactive mode
python3 local_rag.py --provider ollama --tree results/mydoc_structure.json -i

# Single query
python3 local_rag.py --provider ollama --tree results/mydoc_structure.json -q "What is the main conclusion?"
```

### Full pipeline (generate + query)

```bash
python3 local_rag.py --provider ollama --pdf mydoc.pdf -i
```

## Recommended Models by VRAM

| Model | VRAM Needed | Quality | Speed |
|-------|-------------|---------|-------|
| `qwen2.5:7b` | ~6 GB | Good for simple docs | Fast |
| `qwen2.5:14b` | ~12 GB | Better reasoning | Moderate |
| `qwen2.5:32b` | ~22 GB | Strong, recommended | Moderate |
| `qwen2.5:72b` | ~48 GB | Best quality | Slow |
| `llama3.1:8b` | ~6 GB | Good alternative | Fast |
| `llama3.1:70b` | ~48 GB | Excellent quality | Slow |
| `deepseek-r1:32b` | ~22 GB | Strong reasoning | Moderate |

For a 48GB VRAM machine, `qwen2.5:32b` is the sweet spot. You could also run `qwen2.5:72b` with some CPU offloading.

## How It Works

PageIndex normally calls OpenAI's API for all LLM operations. Ollama exposes an OpenAI-compatible API at `http://localhost:11434/v1`, so we just point the same OpenAI client at Ollama instead. No code logic changes needed, just a different endpoint.

When you set `OLLAMA_BASE_URL` in your `.env`, both tree generation (inside the pageindex library) and querying (in local_rag.py) will use Ollama. Everything stays local.

## Troubleshooting

**"Ollama is not running"**: Start it with `ollama serve`

**Slow generation**: Tree generation makes many LLM calls. Use a smaller model (7b/14b) for faster results, or a larger one for better quality.

**Out of memory**: Try a smaller model or reduce `--max-tokens-per-node`.

**Bad tree structure**: Smaller models may struggle with complex documents. Try `qwen2.5:32b` or larger.
