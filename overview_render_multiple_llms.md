We'll use **Render** for this because it's the easiest free way to host a Flask app like yours, and it has a place to paste your API keys securely.

> Important: We will **never** put your API keys in your code or on GitHub. We'll put them in Render's dashboard as secret Environment Variables.

## Step 1: Get your project ready for the web

You currently have in `openai-test`:
- `app.py`
- `compare-all.py` / `test.py` (you don't need these online)

We need to add 2 new files.

### 1. `requirements.txt`

Create this file in the same folder. This tells Render what to install:

```txt
flask
openai
anthropic
google-genai
groq
gunicorn
```

### 2. Fix `app.py` for production

Right now the last lines are:

```python
if __name__ == "__main__":
    app.run(debug=True)
```

Change them to this — Render needs to set its own port, and `debug=True` is unsafe online:

```python
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
```

`os` is already imported at the top, so you don't need to add anything else.

Your folder should now look like:

```
openai-test/
  app.py
  requirements.txt
```

## Step 2: Put it on GitHub

**Mac:**

```bash
cd ~/Desktop/openai-test
git init
git add app.py requirements.txt
git commit -m "Compare 4 LLMs web app"
git branch -M main
```

**Windows PowerShell:**

```powershell
cd Desktop\openai-test
git init
git add app.py requirements.txt
git commit -m "Compare 4 LLMs web app"
git branch -M main
```

Then:
1. Go to https://github.com/new
2. Create a repo called `compare-llms` — **make it Private** (so no one else sees it, though it has no keys in it anyway)
3. Don't check any boxes for README / .gitignore
4. Copy the commands GitHub shows you under "push an existing repository" — it will look like:

```bash
git remote add origin https://github.com/YOUR-USERNAME/compare-llms.git
git push -u origin main
```

## Step 3: Deploy on Render

1. Go to https://render.com and sign up with GitHub
2. Click **New +** → **Web Service**
3. Choose your `compare-llms` repo
4. Fill it in like this:

| Setting | What to put |
| --- | --- |
| **Name** | `compare-llms` |
| **Region** | Closest to you, e.g. Oregon |
| **Branch** | `main` |
| **Runtime** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Instance Type** | **Free** |

5. **Before you click Create**, scroll down to **Environment Variables** and add your 4 keys:

```
OPENAI_API_KEY = paste-your-openai-key
ANTHROPIC_API_KEY = paste-your-claude-key
GEMINI_API_KEY = paste-your-gemini-key
GROQ_API_KEY = paste-your-groq-key
```

6. Click **Create Web Service**

Render will build for 1-3 minutes. When it says **Live**, you'll get a URL like:

**https://compare-llms.onrender.com**

Send that to your friend. That's it.

## Step 4: Test it with your friend

Send them this message:

> Try this — I built a site that asks ChatGPT, Claude, Gemini, and Llama the same question at once and shows you all 4 answers. Try: "Give me a business idea for Sheridan, Wyoming I can start for under $500"

## Two things to know about the free tier

1. **It sleeps:** If no one uses it for ∼15 minutes, the first load will take 30-50 seconds to wake up. That's normal on free Render. After that it's fast.
2. **Your keys = your bill:** Anyone with the link can run queries on *your* API keys. For sharing with 1-2 friends, that's fine. Don't post it publicly on Reddit / Twitter unless you set spending limits in each provider's dashboard:
   - OpenAI: platform.openai.com → Billing → Usage limits
   - Anthropic: platform.claude.com → Billing
   - Google: aistudio.google.com → Billing
   - Groq: console.groq.com → Billing

**Pro tip:** Set a $5 limit on each one before you share it.

## If you want it to stay awake / faster

Same code works on **Railway** or **Fly.io** — they have a small paid tier (∼$5/mo) that doesn't sleep. The steps are almost identical: connect GitHub repo, add the same 4 env vars, set start command to `gunicorn app:app`.

---
