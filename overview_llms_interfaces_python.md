## Quick comparison

| LLM | Get key at | Install | Best for |
| --- | --- | --- | --- |
| **ChatGPT** (OpenAI) | platform.openai.com | `pip install openai` | General, coding, agents |
| **Claude** (Anthropic) | platform.claude.com | `pip install anthropic` | Long writing, careful reasoning, coding |
| **Gemini** (Google) | aistudio.google.com/apikey | `pip install -U google-genai` | Free tier, multimodal, Google ecosystem |
| **Llama** (Meta) | No official API — use Groq or Together AI | `pip install groq` or `pip install openai` | Open weights, super-fast, cheap |

## 1. Claude — Anthropic

Install the official SDK with `pip install anthropic` (Python 3.10 or later), export `ANTHROPIC_API_KEY`, and every call goes through `client.messages.create()`.

**Setup:**

```bash
pip install anthropic
```

**Mac:**

```bash
export ANTHROPIC_API_KEY="paste-your-key-here"
```

**Windows PowerShell:**

```powershell
$env:ANTHROPIC_API_KEY="paste-your-key-here"
```

**Code — `claude-test.py`:**

```python
import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY

message = client.messages.create(
    model="claude-opus-4-5",  # check console for current model names
    max_tokens=300,
    system="You are a helpful, concise assistant.",
    messages=[
        {"role": "user", "content": "Give me 3 business ideas for a small town in Wyoming, each in 1 sentence."}
    ]
)

print(message.content[0].text)
```

**Key difference from OpenAI:** Claude uses `messages.create()`, requires `max_tokens`, and puts `system` as its own parameter, not in the messages list.

## 2. Gemini — Google

Google's current recommended package is `google-genai` (the Google GenAI SDK).  You create a key at `aistudio.google.com/apikey`.

**Setup:**

```bash
pip install -U google-genai
```

**Mac:**

```bash
export GEMINI_API_KEY="paste-your-key-here"
```

**Windows PowerShell:**

```powershell
$env:GEMINI_API_KEY="paste-your-key-here"
```

**Code — `gemini-test.py`:**

```python
from google import genai

client = genai.Client()  # reads GEMINI_API_KEY

response = client.models.generate_content(
    model="gemini-3-flash",  # check AI Studio for current model names
    contents="Give me 3 business ideas for a small town in Wyoming, each in 1 sentence."
)

print(response.text)
```

**Key difference:** Gemini uses `client.models.generate_content()` and `contents=` instead of a `messages=` list. For chat with memory, you'd use `client.chats.create()` — same idea, different name.

## 3. Llama — via Groq (fastest way to try it)

Llama is not a service — there's no Llama API key. You use a third-party provider like Groq or Together AI with the OpenAI SDK by setting `base_url` and `model` parameters.

This is the cool trick: **you can reuse your OpenAI code almost exactly.**

**Setup:**

```bash
pip install groq
# OR just reuse: pip install openai
```

Get a free key at https://console.groq.com/keys

**Mac:**

```bash
export GROQ_API_KEY="paste-your-key-here"
```

**Windows PowerShell:**

```powershell
$env:GROQ_API_KEY="paste-your-key-here"
```

**Code — `llama-test.py` (using Groq SDK):**

```python
from groq import Groq

client = Groq()  # reads GROQ_API_KEY

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",  # verify current list at console.groq.com/docs/models
    messages=[
        {"role": "system", "content": "You are a helpful, concise assistant."},
        {"role": "user", "content": "Give me 3 business ideas for a small town in Wyoming, each in 1 sentence."}
    ]
)

print(response.choices[0].message.content)
```

**Same code, OpenAI-style version:**

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key="paste-your-groq-key-here"  # or use GROQ_API_KEY env var
)
# ... rest is identical to your ChatGPT code
```

## The terminal-chat version for all 3

You already built this for ChatGPT. To convert it, just swap the middle part:

- **Claude:** Replace `client.chat.completions.create(...)` with `client.messages.create(...)` and remember to pull `message.content[0].text`
- **Gemini:** Replace it with `client.models.generate_content(...)` and print `response.text`
- **Llama via Groq:** Keep your ChatGPT code exactly the same, just change the client to `Groq()` and the model name

---
