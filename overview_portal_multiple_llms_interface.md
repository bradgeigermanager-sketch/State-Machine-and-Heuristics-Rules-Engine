## What you'll build

A page at `http://127.0.0.1:5000` that looks like this:

> **[Your question box]**
> `[ Ask All 4 ]`
>
> **ChatGPT | Claude | Gemini | Llama**
> ...answers appear in 4 columns...

No terminal typing after you start it.

## Step 1: Install Flask

You already have the other 4 SDKs. Just add this one:

```bash
pip install flask
```

## Step 2: Create `app.py`

Create a new file in your `openai-test` folder called `app.py` and paste this whole thing in:

```python
from flask import Flask, render_template_string, request
import os
import time
import threading

app = Flask(__name__)

# --- Your 4 model functions (same as before) ---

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

def ask_gemini(q):
    from google import genai
    client = genai.Client()
    resp = client.models.generate_content(model="gemini-3-flash", contents=q)
    return resp.text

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

MODELS = [
    ("ChatGPT", "OPENAI_API_KEY", ask_chatgpt),
    ("Claude", "ANTHROPIC_API_KEY", ask_claude),
    ("Gemini", "GEMINI_API_KEY", ask_gemini),
    ("Llama", "GROQ_API_KEY", ask_llama),
]

# --- The webpage ---

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Compare All 4 LLMs</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f6f6f6; }
  h1 { text-align: center; }
  form { background: white; padding: 20px; border-radius: 12px; text-align: center; }
  textarea { width: 90%; height: 70px; font-size: 16px; padding: 10px; border-radius: 8px; }
  button { margin-top: 12px; padding: 12px 28px; font-size: 16px; border: none; background: black; color: white; border-radius: 8px; cursor: pointer; }
  button:hover { opacity: 0.85; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 20px; }
  .card { background: white; padding: 16px; border-radius: 12px; white-space: pre-wrap; }
  .card h2 { margin-top: 0; font-size: 18px; }
  .time { color: #666; font-size: 13px; }
  .error { color: #b00020; }
  @media (max-width: 700px) { .grid { grid-template-columns: 1fr; } }
</style>
</head>
<body>
  <h1>🤖 Compare All 4 LLMs</h1>
  <form method="POST">
    <textarea name="question" placeholder="Ask all 4 models the same question...">{{ question }}</textarea><br>
    <button type="submit">Ask All 4 →</button>
  </form>

  {% if results %}
  <div class="grid">
    {% for name, answer, elapsed in results %}
    <div class="card">
      <h2>{{ name }}</h2>
      <p class="time">{% if elapsed %}Took {{ elapsed }}s{% endif %}</p>
      <p {% if answer.startswith('ERROR') or answer.startswith('SKIPPED') %}class="error"{% endif %}>{{ answer }}</p>
    </div>
    {% endfor %}
  </div>
  {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    results = []

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if not question:
            question = "Give me 3 business ideas for a small town in Wyoming, each in 1 sentence."

        # Run each model in a thread so they load in parallel
        def run_one(name, env_var, func, out_list, index):
            if not os.environ.get(env_var):
                out_list[index] = (name, f"SKIPPED: {env_var} not set", "")
                return
            start = time.time()
            try:
                answer = func(question)
                out_list[index] = (name, answer, f"{time.time() - start:.1f}")
            except Exception as e:
                out_list[index] = (name, f"ERROR: {e}", "")

        out = [None] * len(MODELS)
        threads = []
        for i, (name, env_var, func) in enumerate(MODELS):
            t = threading.Thread(target=run_one, args=(name, env_var, func, out, i))
            t.start()
            threads.append(t)
        for t in threads:
            t.join()

        results = out

        # Save to file
        with open("compare-log.txt", "a", encoding="utf-8") as f:
            f.write(f"\n\nQUESTION: {question}\n")
            for name, answer, _ in results:
                f.write(f"\n--- {name} ---\n{answer}\n")

    return render_template_string(HTML, question=question, results=results)

if __name__ == "__main__":
    app.run(debug=True)
```

## Step 3: Set your keys + run it

**Mac:**

```bash
cd ~/Desktop/openai-test
export OPENAI_API_KEY="paste-your-openai-key"
export ANTHROPIC_API_KEY="paste-your-claude-key"
export GEMINI_API_KEY="paste-your-gemini-key"
export GROQ_API_KEY="paste-your-groq-key"
python3 app.py
```

**Windows PowerShell:**

```powershell
cd Desktop\openai-test
$env:OPENAI_API_KEY="paste-your-openai-key"
$env:ANTHROPIC_API_KEY="paste-your-claude-key"
$env:GEMINI_API_KEY="paste-your-gemini-key"
$env:GROQ_API_KEY="paste-your-groq-key"
python app.py
```

You'll see something like:

```
* Running on http://127.0.0.1:5000
```

Now open your browser and go to:
**http://127.0.0.1:5000**

Type a question, hit **Ask All 4**, and watch all 4 cards fill in.

## Try these in the browser

1. `Give me a business idea for Sheridan, Wyoming I can start this weekend for under $500`
2. `Explain how a toaster works like I'm 5`
3. `Write a haiku about winter in Wyoming`

## What's new in this version vs. the terminal one?

- **Parallel:** It uses `threading`, so all 4 models run at the same time instead of one-by-one. Much faster.
- **2-column grid:** On desktop you see 2x2, on your phone it stacks to 1 column.
- **Still saves:** Every question + all 4 answers still goes to `compare-log.txt`.

## Common fix

**`Address already in use` / port 5000 busy**
You already have it running in another terminal. Close that terminal window, or change the last line to:

```python
app.run(debug=True, port=5001)
```

...and then go to `http://127.0.0.1:5001`

---
