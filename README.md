<p align="center">
  <img src="public/logo.svg" alt="Keyless logo" width="120">
</p>

<h1 align="center">Keyless</h1>

<p align="center">
  <em>Use your Claude subscription as a local Anthropic- and OpenAI-compatible API.</em>
</p>

---

Keyless is a small local server that answers Anthropic and OpenAI API requests by running your logged-in `claude` (or `codex`) CLI. Point the official SDKs at it and develop without a paid API key.

> [!WARNING]   
> For local development only. Check your subscription's terms before use.

## Features

- **Two APIs, one server:** Anthropic Messages (`/v1/messages`) and OpenAI Chat Completions (`/v1/chat/completions`).
- **Works with the official SDKs:** change `base_url`, keep your code.
- **Streaming** in both formats.
- **Protected by an API key**, bound to `127.0.0.1` only.
- **Docker** support.

## Installation

You need [Homebrew](https://brew.sh) and a Claude subscription. Install [uv](https://docs.astral.sh/uv/) (it installs the right Python for you) and [Claude Code](https://docs.claude.com/en/docs/claude-code):

```bash
brew install uv
brew install --cask claude-code
claude    # log in, then type /exit
```

Install the project. This creates `.venv/` with Python and all dependencies:

```bash
make install
```

## Quick start

1. Create an API key and paste it into `.env` as `API_KEY=sk-keyless-...`:

```bash
cp .env.example .env
make generate-key
```

2. Start the server:

```bash
make run
```

3. Send a request from another terminal:

```bash
curl http://127.0.0.1:8000/v1/messages \
  -H "x-api-key: sk-keyless-..." \
  -H "content-type: application/json" \
  -d '{"model": "haiku", "max_tokens": 100, "messages": [{"role": "user", "content": "Say hi"}]}'
```

## Usage

Use the official Anthropic or OpenAI SDK in any language: set the base URL to Keyless and use your `API_KEY`.

### Python

**Anthropic SDK** · `pip install anthropic`

```python
import anthropic

client = anthropic.Anthropic(base_url="http://127.0.0.1:8000", api_key="sk-keyless-...")
reply = client.messages.create(
    model="sonnet",
    max_tokens=500,
    messages=[{"role": "user", "content": "Hello!"}],
)
print(reply.content[0].text)
```

**OpenAI SDK** · `pip install openai`

```python
import openai

client = openai.OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="sk-keyless-...")
reply = client.chat.completions.create(
    model="sonnet",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(reply.choices[0].message.content)
```

### TypeScript

**Anthropic SDK** · `npm install @anthropic-ai/sdk`

```ts
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({ baseURL: "http://127.0.0.1:8000", apiKey: "sk-keyless-..." });
const reply = await client.messages.create({
  model: "sonnet",
  max_tokens: 500,
  messages: [{ role: "user", content: "Hello!" }],
});
console.log(reply.content[0].type === "text" ? reply.content[0].text : "");
```

**OpenAI SDK** · `npm install openai`

```ts
import OpenAI from "openai";

const client = new OpenAI({ baseURL: "http://127.0.0.1:8000/v1", apiKey: "sk-keyless-..." });
const reply = await client.chat.completions.create({
  model: "sonnet",
  messages: [{ role: "user", content: "Hello!" }],
});
console.log(reply.choices[0].message.content);
```

Interactive API docs: http://127.0.0.1:8000/docs

## Docker

Docker can't use your local Claude login, so it needs a token. You create it once, and it lasts a long time.

```bash
claude setup-token    # add the value to .env as CLAUDE_CODE_OAUTH_TOKEN=...
make up               # build and start
make logs             # follow logs
make down             # stop
```

The port is published on `127.0.0.1` only. Codex is not included in the image.

## Commands

| Command | Description |
|---|---|
| `make install` | Create `.venv/` and install dependencies |
| `make generate-key` | Print a new API key |
| `make run` | Start the server locally |
| `make up` / `make down` | Start / stop with Docker |
| `make logs` | Follow Docker logs |

## Limitations

- Text only: no images, no tool calling.
- Each request starts a CLI process, so it is slower than the real API.
- Streamed and Codex replies report 0 tokens.
- Codex support is untested.

## Contributing

Read [AGENTS.md](AGENTS.md) for project conventions: naming, structure and testing. It applies to people and AI agents alike.
