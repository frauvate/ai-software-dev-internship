# text_processor.py
"""Process a text file with an LLM API from the command line."""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

from llm_client import CLIENTS, LLMError
from mock_server import MOCK_KEY, start_mock_server
from prompts import CATEGORIES, build_prompt

BASE_DIR = Path(__file__).parent
ENV_FILE = BASE_DIR.parent.parent / ".env"
DEFAULT_INPUT = BASE_DIR / "data" / "feedback.txt"


def parse_category(text):
    """Return the category from a JSON answer, or raise LLMError."""
    # Models sometimes place JSON inside a markdown code block
    start, end = text.find("{"), text.rfind("}")
    try:
        category = json.loads(text[start:end + 1])["category"]
    except (json.JSONDecodeError, KeyError) as error:
        raise LLMError(f"invalid classification: {text}") from error
    if category not in CATEGORIES:
        raise LLMError(f"unknown category: {category}")
    return category


def create_client(provider, model, mock):
    """Create a client for the real API or for the local mock server."""
    client_class = CLIENTS[provider]
    if not mock:
        load_dotenv(ENV_FILE)
        return client_class(os.getenv(client_class.key_name), model)
    port = start_mock_server().server_port
    path = urlparse(client_class.url).path
    return client_class(MOCK_KEY, model, url=f"http://127.0.0.1:{port}{path}")


def parse_arguments():
    """Read the command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["summarize", "classify", "diagnose"])
    parser.add_argument("--provider", choices=CLIENTS, default="gemini")
    parser.add_argument("--model", help="replace the default model")
    parser.add_argument("--file", type=Path, default=DEFAULT_INPUT)
    parser.add_argument(
        "--mock", action="store_true", help="use fixed replies, without a key"
    )
    return parser.parse_args()


def main():
    """Send the text to the selected provider and print the answer."""
    # Prevent a crash if the terminal cannot display a character
    sys.stdout.reconfigure(errors="replace")
    args = parse_arguments()
    try:
        text = args.file.read_text(encoding="utf-8")
        client = create_client(args.provider, args.model, args.mock)
        mode = "local mock server" if args.mock else "real API"
        print(f"Provider: {args.provider} ({mode})")
        print(f"Model: {client.model}")

        system, messages = build_prompt(args.task, text)
        response = client.ask(system, messages)
        answer = response.text
        if args.task == "classify":
            answer = f"Category: {parse_category(answer)}"
    except (OSError, UnicodeDecodeError, LLMError) as error:
        sys.exit(f"Error: {error}")

    print(f"\n{answer}\n")
    if response.truncated:
        print("Warning: the answer reached the token limit")
    unit = "Words (mock)" if args.mock else "Tokens"
    print(f"{unit}: {response.input_tokens} in, {response.output_tokens} out")


if __name__ == "__main__":
    main()
