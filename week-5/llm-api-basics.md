# LLM API Basics Report

## AI-Assisted Software Development Internship

**Week 5 – AI-Assisted Development & Prompt Engineering: Working with LLM APIs**

---

# Objective

The objective of this activity was to understand how a Python program communicates with an LLM through a web API. This report covers HTTP requests, JSON payloads, tokens, error codes, rate limits, and the safe storage of API keys.

---

# HTTP Requests

An LLM API works through HTTP. The program sends a request and the server returns a response.

| Part | Purpose | Example |
| ---- | ------- | ------- |
| Method | The type of action | `POST` |
| URL | The address of the service | `https://api.anthropic.com/v1/messages` |
| Headers | Authentication and metadata | `x-api-key: ...` |
| Body | The data being sent, usually JSON | Model, prompt, and limits |
| Status code | The result of the request | `200`, `401`, `429` |

The `requests` library handles these parts in Python. The following example shows the basic structure:

```python
import requests

response = requests.post(
    "https://api.anthropic.com/v1/messages",
    headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
    json={
        "model": "claude-sonnet-5",
        "max_tokens": 2048,
        "messages": [{"role": "user", "content": "What is a REST API?"}],
    },
    timeout=(10, 40),
)
data = response.json()
```

The `json` parameter converts the dictionary to JSON and sets the `Content-Type` header. A timeout is important because `requests` waits without a limit by default.

---

# Comparing the APIs

The project uses the Gemini API through its OpenAI-compatible endpoint, which follows the Chat Completions format. The table compares this format with the Anthropic Messages API to show how providers can differ.

| Element | Anthropic Messages | OpenAI Chat Completions |
| ------- | ------------------ | ----------------------- |
| Authentication | `x-api-key` header | `Authorization: Bearer` header |
| Version header | `anthropic-version` | Not required |
| System prompt | Separate `system` field | First message in the list |
| Output limit | `max_tokens` (required) | `max_completion_tokens` (optional) |
| Answer text | `content` blocks of type `text` | `choices[0].message.content` |
| Input tokens | `usage.input_tokens` | `usage.prompt_tokens` |
| Output tokens | `usage.output_tokens` | `usage.completion_tokens` |
| Limit reached | `stop_reason` is `max_tokens` | `finish_reason` is `length` |

OpenAI also offers the newer Responses API. Chat Completions was chosen because the same format works with Gemini.

---

# Tokens

A token is a small unit of text, such as a word or a part of a word. Tokens matter for three reasons:

* **Cost:** Providers charge separately for input and output tokens.
* **Context window:** The input and output must fit into the model's limit.
* **Output limit:** The answer is cut off when the limit is reached.

Internal reasoning also uses output tokens. A very small limit can therefore end the response before any visible text is written.

Settings such as `temperature` were not used. Newer Claude models, including Claude Sonnet 5 and Claude Opus 5, return an error if it is set to a non-default value.

---

# Error Codes

| Status Code | Meaning | Suitable Reaction |
| ----------- | ------- | ----------------- |
| `400` | Invalid request | Correct the request |
| `401` | Missing or invalid API key | Check the key |
| `403` | No permission | Check the account settings |
| `404` | Unknown address or model | Check the URL and model name |
| `429` | Rate limit or spending limit reached | Wait, or check the billing settings |
| `500`, `503` | Server problem | Retry after a delay |
| `529` | Anthropic API overloaded | Retry after a delay |

The details can differ. For example, an invalid key returned `401` from Anthropic and OpenAI but `400` from Gemini when it was tested in this project.

---

# Handling Rate Limits

A rate limit restricts the number of requests or tokens in a period of time. When it is exceeded, the API returns status code `429`.

The project follows these steps:

1. If the response contains a `Retry-After` header, wait for the given number of seconds.
2. Otherwise, use **exponential backoff**: about 1, 2, and 4 seconds.
3. Add a small random delay, called **jitter**, so that many clients do not retry at the same moment.
4. Stop after three retries.

The same procedure is used for temporary server errors such as `503`. A request that times out is repeated immediately, because the client has already waited.

Not every `429` is temporary. It can also mean that the account has no credit left. Retrying cannot solve this, so the client checks the error code and stops immediately.

---

# Protecting API Keys

An API key works like a password, and anyone who has it can create costs. The project stores keys in a `.env` file:

```text
GEMINI_API_KEY=your-key
```

The `python-dotenv` package loads the file into environment variables:

```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
```

* `.env` is listed in `.gitignore`, so Git does not track it.
* `.env.example` contains only the variable names and can be committed safely.
* A key that has been published must be revoked. Deleting it in a later commit is not enough, because it remains in the Git history.

---

# Free Access Options

The following options for free API access were compared:

| Option | Result |
| ------ | ------ |
| Anthropic API | No free tier was found |
| OpenAI API | No free access to GPT-5.6 was found |
| GitHub Models | Fully retired on July 30, 2026 |
| Gemini API | Free tier available for selected models, including Gemini 3.6 Flash |

Gemini was selected for the project because of its free tier. Two conditions are important:

* Google can use content from the free tier to improve its products, so private data must not be sent.
* According to the terms, applications made available to users in the European Economic Area, Switzerland, or the United Kingdom must use the paid service. The free tier is therefore not suitable for publishing this project as a service there.

---

# Learning Outcomes

This activity covered the following skills:

* Identifying the parts of an HTTP request and response.
* Comparing the request formats of different LLM providers.
* Understanding the effect of tokens on cost and output length.
* Distinguishing temporary errors from permanent ones.
* Handling rate limits with controlled retries.
* Storing API keys outside the source code.

---

# Conclusion

LLM providers use similar concepts but different formats. Understanding the HTTP layer makes these differences visible and makes errors easier to diagnose. The next report applies this knowledge in a working client.

---

# References

* [Claude API Errors](https://platform.claude.com/docs/en/api/errors)
* [OpenAI Rate Limits](https://developers.openai.com/api/docs/guides/rate-limits)
* [OpenAI Error Codes](https://developers.openai.com/api/docs/guides/error-codes)
* [Gemini API: OpenAI Compatibility](https://ai.google.dev/gemini-api/docs/openai)
* [Gemini API Pricing](https://ai.google.dev/gemini-api/docs/pricing)
* [Gemini API Terms](https://ai.google.dev/gemini-api/terms)
* [GitHub Models retirement notice](https://docs.github.com/en/github-models/quickstart)
* [Requests Documentation](https://requests.readthedocs.io/)
