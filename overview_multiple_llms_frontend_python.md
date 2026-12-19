One script, same question, 4 answers side-by-side.

Save this as `compare-all.py` in that same `openai-test` folder.

## Step 1: Install all 4 SDKs

```bash
pip install openai anthropic google-genai groq
```

## Step 2: Set all 4 keys

**On Mac (in the same Terminal window you'll run it from):**

```bash
export OPENAI_API_KEY="paste-your-openai-key"
export ANTHROPIC_API_KEY="paste-your-claude-key"
export GEMINI_API_KEY="paste-your-gemini-key"
export GROQ_API_KEY="paste-your-groq-key"
```

**On Windows PowerShell:**

```powershell
$env:OPENAI_API_KEY="paste-your-openai-key"
$env:ANTHROPIC_API_KEY="paste-your-claude-key"
$env:GEMINI_API_KEY="paste-your-gemini-key"
$env:GROQ_API_KEY="paste-your-groq-key"
```

If you don't have one of the keys yet, that's fine — the script will skip that model and tell you why, instead of crashing.

## Step 3: The full `compare-all.py`

```python
import os
import time

# --- 1. Ask the user for the question ONCE ---
question = input("Ask all 4 models the same question: ").strip()
if not question:
    question = "Give me 3 business ideas for a small town in Wyoming, each in 1 sentence."

print(f"\nAsking: {question}\n")
print("=" * 70)

results = {}

# --- 2. ChatGPT (OpenAI) ---
def ask_chatgpt(q):
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are helpful and concise."},
            {"role": "user", "content": q}
        ]
    )
    return resp.choices[0].message.content

# --- 3. Claude (Anthropic) ---
def ask_claude(q):
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=300,
        system="You are helpful and concise.",
        messages=[{"role": "user", "content": q}]
    )
    return msg.content[0].text

# --- 4. Gemini (Google) ---
def ask_gemini(q):
    from google import genai
    client = genai.Client()
    resp = client.models.generate_content(
        model="gemini-3-flash",
        contents=q
    )
    return resp.text

# --- 5. Llama via Groq (Meta) ---
def ask_llama(q):
    from groq import Groq
    client = Groq()
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are helpful and concise."},
            {"role": "user", "content": q}
        ]
    )
    return resp.choices[0].message.content

# --- 6. Run them one by one ---
models = [
    ("ChatGPT (OpenAI)", "OPENAI_API_KEY", ask_chatgpt),
    ("Claude (Anthropic)", "ANTHROPIC_API_KEY", ask_claude),
    ("Gemini (Google)", "GEMINI_API_KEY", ask_gemini),
    ("Llama via Groq (Meta)", "GROQ_API_KEY", ask_llama),
]

for name, env_var, func in models:
    print(f"\n--- {name} ---")
    if not os.environ.get(env_var):
        print(f"SKIPPED: {env_var} not set")
        continue

    start = time.time()
    try:
        answer = func(question)
        elapsed = time.time() - start
        print(answer)
        print(f"\n[Took {elapsed:.1f}s]")
        results[name] = answer
    except Exception as e:
        print(f"ERROR: {e}")
        print("Tip: Check your key, billing, and model name for this provider.")

# --- 7. Save all answers to a file ---
with open("compare-log.txt", "a", encoding="utf-8") as f:
    f.write(f"\n\nQUESTION: {question}\n")
    f.write("=" * 70 + "\n")
    for name, answer in results.items():
        f.write(f"\n--- {name} ---\n{answer}\n")

print("\nDone! Saved to compare-log.txt")
```

## Step 4: Run it

**Mac:**

```bash
cd ~/Desktop/openai-test
python3 compare-all.py
```

**Windows:**

```powershell
cd Desktop\openai-test
python compare-all.py
```

## Try these questions to see the differences

Don't just try the Wyoming one — try these to see personality:

1. `Explain how a toaster works like I'm 5`
2. `Write a haiku about winter in Wyoming`
3. `I have $500 and a garage. What's the best side hustle to start this weekend? Give me a 3-step plan.`

You'll notice pretty quickly:
- **Llama via Groq** is usually fastest
- **Claude** is usually longest / most careful
- **Gemini** is often best if you have a free tier and want to experiment a lot
- **ChatGPT** is the most balanced

## If one fails

Paste me the exact line it prints, e.g. `ERROR: ...` — 90% of the time it's one of these:

- **Model not found** → that provider renamed the model. Go to their console/docs, copy the current model name, and replace it in the script.
- **Incorrect API key** → you copied the wrong key or added a space.
- **Insufficient quota** → you need to add billing/credits for that provider.
