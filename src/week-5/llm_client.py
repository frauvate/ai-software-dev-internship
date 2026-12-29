# llm_client.py
"""A small HTTP client for the Anthropic, OpenAI, and Gemini APIs."""

import random
import time
from dataclasses import dataclass

import requests

RETRY_STATUS_CODES = {429, 500, 502, 503, 504, 529}
# These errors need action from the account owner, so retrying cannot help
BILLING_ERRORS = {
    "billing_not_active",
    "credit_balance_exhausted",
    "enforced_spend_limit_reached",
    "insufficient_quota",
}
MAX_WAIT_SECONDS = 60
TIMEOUT = (10, 40)  # Connection and read timeouts in seconds


class LLMError(Exception):
    """Raised when the API does not return a usable answer."""


@dataclass
class LLMResponse:
    """The parts of an API response used by this project."""

    text: str
    input_tokens: int
    output_tokens: int
    truncated: bool


class LLMClient:
    """Base class with the HTTP and retry logic shared by all providers."""

    url = ""
    default_model = ""
    key_name = ""

    def __init__(self, api_key, model=None, url=None, max_retries=3):
        if not api_key:
            raise LLMError(f"{self.key_name} is not set")
        self._api_key = api_key
        self.model = model or self.default_model
        self.url = url or self.url
        self.max_retries = max_retries

    def ask(self, system, messages, max_tokens=2048):
        """Send a prompt and return an LLMResponse."""
        body = self._build_body(system, messages, max_tokens)
        data = self._post(body)
        try:
            response = self._parse(data)
        except (KeyError, IndexError, TypeError) as error:
            raise LLMError("unexpected response format") from error
        if not response.text:
            raise LLMError("the response contains no text")
        return response

    def _post(self, body):
        """Send a POST request and retry temporary errors."""
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(
                    self.url,
                    headers=self._build_headers(),
                    json=body,
                    timeout=TIMEOUT,
                )
            except requests.Timeout as error:
                if attempt == self.max_retries:
                    raise LLMError("the API did not answer in time") from error
                print("No answer in time: retrying")
                continue
            except requests.RequestException as error:
                raise LLMError(f"request failed: {error}") from error

            if response.ok:
                try:
                    return response.json()
                except ValueError as error:
                    raise LLMError("response is not valid JSON") from error

            if attempt == self.max_retries or not can_retry(response):
                raise LLMError(describe_error(response))
            wait = wait_seconds(response, attempt)
            print(f"HTTP {response.status_code}: retrying in {wait:.1f} s")
            time.sleep(wait)

    def _build_headers(self):
        return {"Authorization": f"Bearer {self._api_key}"}

    def _build_body(self, system, messages, max_tokens):
        raise NotImplementedError

    def _parse(self, data):
        raise NotImplementedError


class AnthropicClient(LLMClient):
    """Client for the Anthropic Messages API."""

    url = "https://api.anthropic.com/v1/messages"
    default_model = "claude-sonnet-5"
    key_name = "ANTHROPIC_API_KEY"

    def _build_headers(self):
        return {
            "x-api-key": self._api_key,
            "anthropic-version": "2023-06-01",
        }

    def _build_body(self, system, messages, max_tokens):
        return {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": messages,
        }

    def _parse(self, data):
        # The content can also include other blocks, such as "thinking"
        text = "".join(
            block["text"]
            for block in data["content"]
            if block["type"] == "text"
        )
        return LLMResponse(
            text=text,
            input_tokens=data["usage"]["input_tokens"],
            output_tokens=data["usage"]["output_tokens"],
            truncated=data["stop_reason"] == "max_tokens",
        )


class OpenAIClient(LLMClient):
    """Client for the OpenAI Chat Completions API."""

    url = "https://api.openai.com/v1/chat/completions"
    default_model = "gpt-5.6-terra"
    key_name = "OPENAI_API_KEY"

    def _build_body(self, system, messages, max_tokens):
        return {
            "model": self.model,
            "max_completion_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, *messages],
        }

    def _parse(self, data):
        choice = data["choices"][0]
        return LLMResponse(
            text=choice["message"]["content"] or "",
            input_tokens=data["usage"]["prompt_tokens"],
            output_tokens=data["usage"]["completion_tokens"],
            truncated=choice["finish_reason"] == "length",
        )


class GeminiClient(OpenAIClient):
    """Client for the OpenAI-compatible endpoint of the Gemini API."""

    url = (
        "https://generativelanguage.googleapis.com"
        "/v1beta/openai/chat/completions"
    )
    default_model = "gemini-3.6-flash"
    key_name = "GEMINI_API_KEY"

    def _build_body(self, system, messages, max_tokens):
        body = super()._build_body(system, messages, max_tokens)
        # The compatibility guide does not document this field
        del body["max_completion_tokens"]
        return body


CLIENTS = {
    "anthropic": AnthropicClient,
    "gemini": GeminiClient,
    "openai": OpenAIClient,
}


def read_error(response):
    """Return the error object of a failed response as a dictionary."""
    try:
        data = response.json()
    except ValueError:
        return {}
    if isinstance(data, list) and data:
        data = data[0]
    error = data.get("error") if isinstance(data, dict) else None
    return error if isinstance(error, dict) else {}


def can_retry(response):
    """Return True if sending the same request again may succeed."""
    if response.status_code not in RETRY_STATUS_CODES:
        return False
    if response.headers.get("x-should-retry") == "false":
        return False
    error = read_error(response)
    details = error.get("details")
    codes = [error.get("type"), error.get("code")]
    if isinstance(details, dict):
        codes.append(details.get("error_code"))
    return not any(code in BILLING_ERRORS for code in codes)


def wait_seconds(response, attempt):
    """Use the Retry-After header or exponential backoff with jitter."""
    try:
        wait = float(response.headers["retry-after"])
    except (KeyError, ValueError):
        wait = 2 ** attempt + random.random()
    return min(max(wait, 0), MAX_WAIT_SECONDS)


def describe_error(response):
    """Return a short message with the status code and API error."""
    message = read_error(response).get("message", "no error message")
    return f"HTTP {response.status_code}: {message}"
