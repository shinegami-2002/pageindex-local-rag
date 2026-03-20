#!/usr/bin/env python3
"""
Local RAG with PageIndex (Open Source)

This script demonstrates vectorless RAG using only the open-source PageIndex package.
Supports both OpenAI and AWS Bedrock as LLM providers.

Usage:
    # OpenAI (default)
    python local_rag.py --pdf document.pdf --query "What are the conclusions?"

    # AWS Bedrock (with API key)
    python local_rag.py --provider bedrock --model us.anthropic.claude-sonnet-4-5-20250929-v1:0 \
        --tree results/doc.json --query "What are the conclusions?"

    # Generate tree only
    python local_rag.py --pdf document.pdf --generate-only

    # Interactive mode
    python local_rag.py --tree results/document_structure.json --interactive

Environment:
    OpenAI:  OPENAI_API_KEY (required for tree generation)
    Bedrock: AWS_BEARER_TOKEN_BEDROCK, AWS_REGION
"""

import argparse
import asyncio
import json
import os
import sys
import textwrap

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path for local pageindex import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pageindex import page_index_main, config
from pageindex.utils import remove_fields


# -----------------------------------------------------------------------------
# LLM Providers
# -----------------------------------------------------------------------------

class LLMProvider:
    """Base class for LLM providers."""

    async def call(self, prompt: str, temperature: float = 0) -> str:
        raise NotImplementedError


class OpenAIProvider(LLMProvider):
    """OpenAI API provider."""

    def __init__(self, model: str = "gpt-4o", api_key: str = None):
        import openai
        self.model = model
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Set OPENAI_API_KEY in .env")
        self.openai = openai

    async def call(self, prompt: str, temperature: float = 0) -> str:
        try:
            client = self.openai.AsyncOpenAI(api_key=self.api_key)
            response = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature
            )
            content = response.choices[0].message.content
            return content.strip() if content else ""
        except self.openai.AuthenticationError:
            print("Error: Invalid OpenAI API key. Check your .env file.")
            sys.exit(1)
        except self.openai.RateLimitError:
            print("Error: OpenAI rate limit exceeded. Wait and try again.")
            raise
        except Exception as e:
            print(f"Error calling OpenAI: {e}")
            raise


class BedrockProvider(LLMProvider):
    """AWS Bedrock provider using the Converse API with API key authentication."""

    def __init__(self, model: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0", region: str = None, api_key: str = None):
        try:
            import boto3
            from botocore.exceptions import ClientError
            self.ClientError = ClientError
        except ImportError:
            print("Error: boto3 not installed. Run: pip install boto3")
            sys.exit(1)

        self.model = model
        self.region = region or os.getenv('AWS_REGION') or os.getenv('AWS_DEFAULT_REGION') or 'us-east-1'

        # Set API key in environment if provided (boto3 picks it up automatically)
        if api_key:
            os.environ['AWS_BEARER_TOKEN_BEDROCK'] = api_key
        elif not os.getenv('AWS_BEARER_TOKEN_BEDROCK'):
            print("Error: Bedrock API key not found.")
            print("Set AWS_BEARER_TOKEN_BEDROCK in your .env file")
            print("Get an API key from: https://console.aws.amazon.com/bedrock/")
            sys.exit(1)

        # Create Bedrock client (boto3 uses AWS_BEARER_TOKEN_BEDROCK automatically)
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=self.region
        )
        print(f"Using Bedrock in region: {self.region}")

    async def call(self, prompt: str, temperature: float = 0) -> str:
        # Run synchronous boto3 call in executor to not block event loop
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._call_sync, prompt, temperature)

    def _call_sync(self, prompt: str, temperature: float = 0) -> str:
        try:
            response = self.client.converse(
                modelId=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": prompt}]
                    }
                ],
                inferenceConfig={
                    "temperature": temperature,
                    "maxTokens": 4096
                }
            )

            # Extract text from response
            output = response.get('output', {})
            message = output.get('message', {})
            content = message.get('content', [])

            if content and len(content) > 0:
                return content[0].get('text', '').strip()
            return ""

        except self.ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                print(f"Error: Access denied to model {self.model}")
                print("Check your API key and ensure the model is enabled.")
                sys.exit(1)
            elif error_code == 'ValidationException':
                print(f"Error: Invalid model ID: {self.model}")
                sys.exit(1)
            else:
                print(f"Error calling Bedrock: {e}")
                raise
        except Exception as e:
            print(f"Error calling Bedrock: {e}")
            raise


class OllamaProvider(LLMProvider):
    """Ollama local provider using OpenAI-compatible API."""

    def __init__(self, model: str = None, base_url: str = None):
        import openai
        self.model = model or os.getenv('OLLAMA_MODEL', 'qwen2.5:32b')
        self.base_url = base_url or os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1')
        self.openai = openai

    async def call(self, prompt: str, temperature: float = 0) -> str:
        try:
            client = self.openai.AsyncOpenAI(
                base_url=self.base_url,
                api_key="ollama"  # Ollama doesn't need a real key
            )
            response = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature
            )
            content = response.choices[0].message.content
            return content.strip() if content else ""
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            raise


def get_provider(provider_name: str, model: str, region: str = None, api_key: str = None) -> LLMProvider:
    """Factory function to get the appropriate LLM provider."""
    if provider_name == "openai":
        return OpenAIProvider(model=model)
    elif provider_name == "bedrock":
        return BedrockProvider(model=model, region=region, api_key=api_key)
    elif provider_name == "ollama":
        return OllamaProvider(model=model)
    else:
        raise ValueError(f"Unknown provider: {provider_name}")


# -----------------------------------------------------------------------------
# Helper Functions
# -----------------------------------------------------------------------------

def create_node_mapping(tree_structure):
    """Create a flat mapping of node_id -> node for easy lookup."""
    node_map = {}

    def traverse(nodes):
        if isinstance(nodes, dict):
            nodes = [nodes]
        for node in nodes:
            if 'node_id' in node:
                node['page_index'] = node.get('start_index')
                node_map[node['node_id']] = node
            if 'nodes' in node:
                traverse(node['nodes'])

    traverse(tree_structure)
    return node_map


def print_tree(tree_structure, indent=0, max_title_len=60):
    """Pretty print the tree structure."""
    if isinstance(tree_structure, dict):
        tree_structure = [tree_structure]

    for node in tree_structure:
        title = node.get('title', 'Untitled')
        if len(title) > max_title_len:
            title = title[:max_title_len] + '...'

        node_id = node.get('node_id', '?')
        pages = f"p.{node.get('start_index')}-{node.get('end_index')}"

        print('  ' * indent + f"[{node_id}] {title} ({pages})")

        if 'nodes' in node and node['nodes']:
            print_tree(node['nodes'], indent + 1, max_title_len)


def print_wrapped(text, width=100):
    """Print text with word wrapping."""
    print(textwrap.fill(text, width=width))


def extract_json_from_response(content):
    """Extract JSON from LLM response, handling markdown code blocks."""
    if not content:
        return None

    # Try to extract JSON from markdown code block
    if "```json" in content:
        start_idx = content.find("```json") + 7
        end_idx = content.rfind("```")
        if end_idx > start_idx:
            content = content[start_idx:end_idx].strip()
    elif "```" in content:
        start_idx = content.find("```") + 3
        end_idx = content.rfind("```")
        if end_idx > start_idx:
            content = content[start_idx:end_idx].strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return None


# -----------------------------------------------------------------------------
# Core Functions
# -----------------------------------------------------------------------------

def generate_tree(pdf_path, model="gpt-4o-2024-11-20", include_text=True):
    """Generate PageIndex tree structure from a PDF.

    Note: Tree generation always uses OpenAI (pageindex requirement).
    """
    opt = config(
        model=model,
        toc_check_page_num=20,
        max_page_num_each_node=10,
        max_token_num_each_node=20000,
        if_add_node_id='yes',
        if_add_node_summary='yes',
        if_add_doc_description='yes',
        if_add_node_text='yes' if include_text else 'no'
    )

    print(f"Generating tree structure for: {pdf_path}")
    print(f"Using model: {model}")
    print("(This may take a few minutes...)")

    tree_result = page_index_main(pdf_path, opt)

    return tree_result


def load_tree(json_path):
    """Load a pre-generated tree from JSON."""
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_tree(tree_result, output_path):
    """Save tree structure to JSON."""
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(tree_result, f, indent=2, ensure_ascii=False)
    print(f"Tree saved to: {output_path}")


async def tree_search(query, tree_structure, provider: LLMProvider, max_retries=3):
    """Use LLM to find relevant nodes in the tree."""
    tree_for_search = remove_fields(tree_structure.copy(), fields=['text'])

    search_prompt = f"""
You are given a question and a tree structure of a document.
Each node contains a node id, node title, and a corresponding summary.
Your task is to find all nodes that are likely to contain the answer to the question.

Question: {query}

Document tree structure:
{json.dumps(tree_for_search, indent=2)}

Please reply in the following JSON format:
{{
    "thinking": "<Your thinking process on which nodes are relevant to the question>",
    "node_list": ["node_id_1", "node_id_2", ..., "node_id_n"]
}}
Directly return the final JSON structure. Do not output anything else.
"""

    for attempt in range(max_retries):
        try:
            result = await provider.call(search_prompt)

            if not result:
                print(f"  Warning: Empty response from LLM (attempt {attempt + 1}/{max_retries})")
                continue

            parsed = extract_json_from_response(result)
            if parsed and 'node_list' in parsed:
                return parsed

            print(f"  Warning: Invalid JSON response (attempt {attempt + 1}/{max_retries})")

        except Exception as e:
            print(f"  Warning: API error: {e} (attempt {attempt + 1}/{max_retries})")

    # Return empty result if all retries failed
    print("  Error: Failed to get valid response after retries")
    return {"thinking": "Failed to parse LLM response", "node_list": []}


async def generate_answer(query, context, provider: LLMProvider):
    """Generate an answer based on retrieved context."""
    answer_prompt = f"""
Answer the question based on the context:

Question: {query}

Context: {context}

Provide a clear, concise answer based only on the context provided.
"""

    return await provider.call(answer_prompt)


async def rag_query(query, tree_result, provider: LLMProvider, verbose=True):
    """
    Full RAG pipeline: tree search -> extract content -> generate answer.

    Returns:
        dict with 'answer', 'reasoning', 'retrieved_nodes', 'context'
    """
    node_map = create_node_mapping(tree_result['structure'])

    # Step 1: Tree search
    if verbose:
        print(f"\nQuery: {query}")
        print(f"Provider: {provider.__class__.__name__}")
        print(f"Model: {provider.model}")
        print("-" * 60)
        print("Searching tree structure...")

    search_result = await tree_search(query, tree_result['structure'], provider)

    if verbose:
        print("\nReasoning:")
        print_wrapped(search_result['thinking'])
        print(f"\nRetrieved {len(search_result['node_list'])} nodes:")
        for node_id in search_result['node_list']:
            if node_id in node_map:
                node = node_map[node_id]
                title = node['title'][:50] + '...' if len(node['title']) > 50 else node['title']
                print(f"  [{node_id}] {title} (p.{node['start_index']}-{node['end_index']})")

    # Step 2: Extract content
    context = ""
    for node_id in search_result['node_list']:
        if node_id in node_map and 'text' in node_map[node_id]:
            context += f"\n\n--- Section: {node_map[node_id]['title']} ---\n"
            context += node_map[node_id]['text']

    if not context.strip():
        return {
            'answer': "No relevant content found. Make sure the tree was generated with --include-text.",
            'reasoning': search_result['thinking'],
            'retrieved_nodes': search_result['node_list'],
            'context': ''
        }

    # Step 3: Generate answer
    if verbose:
        print("\nGenerating answer...")

    answer = await generate_answer(query, context, provider)

    if verbose:
        print("\n" + "=" * 60)
        print("ANSWER:")
        print("=" * 60)
        print_wrapped(answer)

    return {
        'answer': answer,
        'reasoning': search_result['thinking'],
        'retrieved_nodes': search_result['node_list'],
        'context': context
    }


async def interactive_mode(tree_result, provider: LLMProvider):
    """Interactive query mode."""
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE")
    print("=" * 60)
    print(f"Document: {tree_result.get('doc_name', 'Unknown')}")
    print(f"Description: {tree_result.get('doc_description', 'N/A')[:100]}...")
    print(f"Provider: {provider.__class__.__name__} ({provider.model})")
    print("\nType your questions (or 'quit' to exit, 'tree' to show structure):\n")

    while True:
        try:
            query = input("Query> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not query:
            continue
        if query.lower() in ('quit', 'exit', 'q'):
            break
        if query.lower() == 'tree':
            print_tree(tree_result['structure'])
            continue

        await rag_query(query, tree_result, provider)
        print()


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='Local RAG with PageIndex (Open Source)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # OpenAI (default)
  python local_rag.py --pdf document.pdf --query "What are the conclusions?"

  # Ollama (fully local, zero API costs)
  python local_rag.py --provider ollama --pdf document.pdf --query "What are the conclusions?"
  python local_rag.py --provider ollama --tree results/doc.json -i

  # AWS Bedrock with Claude
  python local_rag.py --provider bedrock --model us.anthropic.claude-sonnet-4-5-20250929-v1:0 \\
      --tree results/doc.json --query "What are the conclusions?"

  # Bedrock with specific region
  python local_rag.py --provider bedrock --aws-region us-west-2 \\
      --tree results/doc.json -i

  # Generate tree only
  python local_rag.py --pdf document.pdf --generate-only

  # Interactive mode
  python local_rag.py --tree results/doc_structure.json --interactive

Bedrock Models (use 'us.' prefix for cross-region inference):
  us.anthropic.claude-opus-4-5-20251101-v1:0    (Claude Opus 4.5)
  us.anthropic.claude-sonnet-4-5-20250929-v1:0  (Claude Sonnet 4.5 - default)
  us.anthropic.claude-haiku-4-5-20251001-v1:0   (Claude Haiku 4.5 - fast/cheap)
  us.amazon.nova-pro-v1:0                       (Amazon Nova Pro)
  us.amazon.nova-lite-v1:0                      (Amazon Nova Lite)
        """
    )

    # Input options (mutually exclusive)
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--pdf', type=str, help='Path to PDF file')
    input_group.add_argument('--tree', type=str, help='Path to pre-generated tree JSON')

    # Query options
    parser.add_argument('--query', '-q', type=str, help='Question to ask')
    parser.add_argument('--interactive', '-i', action='store_true',
                        help='Enter interactive query mode')
    parser.add_argument('--generate-only', action='store_true',
                        help='Only generate tree, do not query')

    # Generation options
    parser.add_argument('--output', '-o', type=str,
                        help='Output path for generated tree JSON')
    parser.add_argument('--no-text', action='store_true',
                        help='Do not include text in tree (smaller file, but cannot query)')

    # Provider options
    parser.add_argument('--provider', type=str, default='openai',
                        choices=['openai', 'bedrock', 'ollama'],
                        help='LLM provider (default: openai)')

    # Model options
    parser.add_argument('--model', type=str, default=None,
                        help='Model for tree search and answer generation')
    parser.add_argument('--generation-model', type=str, default='gpt-4o-2024-11-20',
                        help='Model for tree generation - OpenAI only (default: gpt-4o-2024-11-20)')

    # AWS options
    parser.add_argument('--aws-region', type=str,
                        help='AWS region for Bedrock (default: us-east-1 or AWS_REGION env)')

    args = parser.parse_args()

    # Set default model based on provider
    if args.model is None:
        if args.provider == 'openai':
            args.model = 'gpt-4o'
        elif args.provider == 'bedrock':
            args.model = 'us.anthropic.claude-sonnet-4-5-20250929-v1:0'
        elif args.provider == 'ollama':
            args.model = os.getenv('OLLAMA_MODEL', 'qwen2.5:32b')

    # Configure environment for pageindex internals based on provider
    # This ensures tree generation uses the same provider as querying
    os.environ['LLM_PROVIDER'] = args.provider

    if args.provider == 'ollama':
        ollama_base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1')
        os.environ['OLLAMA_BASE_URL'] = ollama_base_url
        os.environ['CHATGPT_API_KEY'] = 'ollama'
        args.generation_model = args.model
    elif args.provider == 'bedrock':
        # Bedrock uses boto3 credentials (AWS_BEARER_TOKEN_BEDROCK or IAM role)
        # Tree generation will use the same Bedrock model end-to-end
        args.generation_model = args.model
        # Set a dummy key so pageindex doesn't complain about missing CHATGPT_API_KEY
        if not os.getenv('CHATGPT_API_KEY'):
            os.environ['CHATGPT_API_KEY'] = 'bedrock'
    else:
        # OpenAI path
        api_key = os.getenv('OPENAI_API_KEY')
        if args.pdf and not api_key:
            print("Error: OPENAI_API_KEY required for tree generation")
            print("Set OPENAI_API_KEY in your .env file")
            sys.exit(1)
        if api_key:
            os.environ['CHATGPT_API_KEY'] = api_key

    # Create provider for queries
    try:
        provider = get_provider(args.provider, args.model, args.aws_region)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    # Load or generate tree
    if args.pdf:
        # Generate tree from PDF (always uses OpenAI)
        if not os.path.isfile(args.pdf):
            print(f"Error: PDF file not found: {args.pdf}")
            sys.exit(1)

        tree_result = generate_tree(
            args.pdf,
            model=args.generation_model,
            include_text=not args.no_text
        )

        # Save tree
        if args.output:
            output_path = args.output
        else:
            pdf_name = os.path.splitext(os.path.basename(args.pdf))[0]
            output_path = f"./results/{pdf_name}_structure.json"

        save_tree(tree_result, output_path)

        if args.generate_only:
            print("\nTree structure:")
            print_tree(tree_result['structure'])
            return
    else:
        # Load existing tree
        if not os.path.isfile(args.tree):
            print(f"Error: Tree file not found: {args.tree}")
            sys.exit(1)

        tree_result = load_tree(args.tree)
        print(f"Loaded tree: {tree_result.get('doc_name', args.tree)}")

    # Query mode
    if args.interactive:
        asyncio.run(interactive_mode(tree_result, provider))
    elif args.query:
        asyncio.run(rag_query(args.query, tree_result, provider))
    elif not args.generate_only:
        print("\nNo query specified. Use --query, --interactive, or --generate-only")
        print("\nTree structure:")
        print_tree(tree_result['structure'])


if __name__ == '__main__':
    main()
