Perfect — here's a cheat-sheet you can use while we read. I'll split it into the two topics we covered:

## Search Engines

### How it works

| Term | What it means |
| --- | --- |
| **Crawling** | Bots (also called spiders / crawlers) follow links and download pages from the web |
| **Crawler / Spider / Bot** | The automated program that discovers pages — e.g. Googlebot |
| **Indexing** | Analyzing a crawled page and storing what it learned in a giant database — the index |
| **Index** | The search engine's copy of the web, not the live web itself |
| **Ranking** | Deciding which pages from the index to show first for a query, and in what order |
| **Query** | What you type into the search box |
| **Search Intent** | What you *actually* want — information, to buy something, to go to a specific site, etc. |
| **SERP** | Search Engine Results Page — the page of results you see |
| **Algorithm** | The set of rules / systems that decides ranking |
| **Relevance** | How well a page matches the query |
| **Authority** | How trustworthy / important a page or site is seen to be, often from links |

### SEO — getting found

| Term | What it means |
| --- | --- |
| **SEO** | Search Engine Optimization — making a page easier to find and rank |
| **On-page SEO** | Things on the page itself: title, headings, content, images |
| **Off-page SEO** | Things outside the page: mainly links from other sites |
| **Technical SEO** | Making sure crawlers can find, load, and understand your site — speed, mobile, sitemaps |
| **Backlink** | A link from another site to yours — often treated as a vote of confidence |
| **PageRank** | Google's original idea: a link = a vote, votes from important pages count more |
| **Keyword** | The word/phrase people search for that a page targets |
| **Keyword Density** | Old idea: how often a keyword appears. Much less important now than covering a topic well |
| **E-E-A-T** | Experience, Expertise, Authoritativeness, Trustworthiness — how Google judges quality |
| **Core Web Vitals** | Speed / stability measures: LCP, INP, CLS |
| **AI Overviews** | Google's AI-generated summary at the top of some results |
| **AEO / GEO** | Answer Engine Optimization / Generative Engine Optimization — getting cited inside AI answers, not just in blue links |

### History / types

| Term | What it means |
| --- | --- |
| **Archie** | 1990, first search tool — indexed FTP file names, not web pages |
| **Directory** | Early human-curated list of sites, like early Yahoo |
| **Crawler-based engine** | Engine that finds pages automatically, like Lycos, AltaVista, Google |
| **Semantic Search** | Understanding *meaning*, not just matching exact words |
| **Personalization** | Results tailored to you — location, history, device |
| **Vertical Search** | Search for one type of thing only — e.g. images, shopping, travel, video |

## LLMs in General

### Core ideas

| Term | What it means |
| --- | --- |
| **LLM** | Large Language Model — a very large neural network trained on huge amounts of text |
| **Neural Network** | A system of layers of adjustable numbers that learns patterns from data |
| **Parameter** | One adjustable number in the model where what it learned is stored. GPT-3 had 175 billion |
| **Token** | A chunk of text the model reads/writes — a word, part of a word, or punctuation. About 3/4 of a word on average |
| **Context Window** | How much text (in tokens) the model can look at at once — e.g. 1M tokens |
| **Next-token Prediction** | The core job: given text so far, predict what token comes next, repeat |
| **Prompt** | The text / instruction you give the model |
| **Completion / Response** | The text the model generates after your prompt |
| **Hallucination** | When the model generates something fluent but false — it predicted plausible text, not looked it up |
| **Inference** | Using a trained model to generate an answer (vs. training it) |

### How they're built

| Term | What it means |
| --- | --- |
| **Transformer** | The 2017 architecture behind almost all modern LLMs — based on attention |
| **Attention** | Mechanism that lets the model weigh which other words in the text matter most for each word |
| **Pre-training** | Stage 1: read trillions of tokens and learn to predict the next token |
| **Fine-tuning** | Stage 2: adapt the pre-trained model to specific tasks / instructions |
| **RLHF** | Reinforcement Learning from Human Feedback — humans rank answers, model learns to prefer better ones |
| **Alignment** | Training the model to be helpful, honest, and safe to use |
| **Encoder** | Part that reads/understands text — BERT used this |
| **Decoder** | Part that generates text left-to-right — GPT models use this |
| **Scaling Laws** | Observation: bigger models + more data + more compute = generally better performance |
| **Few-shot Learning** | Model learns a task from just a few examples in the prompt, without retraining |

### Using them

| Term | What it means |
| --- | --- |
| **Benchmark** | A standardized test to compare models — e.g. coding, math, reasoning |
| **Leaderboard** | Public ranking from benchmarks or human votes, like LMArena |
| **Agent / Agentic AI** | An LLM that doesn't just answer, but takes steps — uses tools, runs code, completes tasks |
| **Multimodal** | Model that handles more than text — images, audio, video, code |
| **Open-weight / Open-source** | Model weights are publicly available to download and run, e.g. Llama, Qwen |
| **Closed / Proprietary** | Model only available via a company's app/API, e.g. most flagship GPT / Claude / Gemini models |
| **Temperature** | Setting that controls randomness — low = more predictable, high = more creative/varied |
| **RAG** | Retrieval-Augmented Generation — model looks up real documents first, then answers using them. This makes it more like a search engine |

## Specific LLMs / Model Families

| Term / Model | Who makes it | Known for |
| --- | --- | --- |
| **GPT** | OpenAI | Generative Pre-trained Transformer. Powers ChatGPT. GPT-6 family in 2026 |
| **ChatGPT** | OpenAI | The app/product built on GPT models |
| **Claude** | Anthropic | Strong for writing, long documents, and coding agents. Claude 5.5 / Fable 5.2 in 2026 |
| **Gemini** | Google | Google's model, deeply tied to Gmail, Docs, Drive. Gemini 4 in 2026 |
| **Llama** | Meta | Open-weight family, popular for developers to run / build on |
| **DeepSeek** | DeepSeek | Efficient, lower-cost models that got a lot of attention for strong reasoning |
| **Grok** | xAI | xAI's model, integrated with X |
| **Qwen** | Alibaba | Open-weight family, strong for multilingual and coding |
| **BERT** | Google | 2018 encoder model — not a chatbot, but foundational for understanding text |
| **Bing / Copilot** | Microsoft | Search + AI assistant, historically powered by OpenAI models |
