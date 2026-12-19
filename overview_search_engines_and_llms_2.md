Done — every term below is now clickable. I linked each one to the glossary / explainer that covers it best, so you can dive deeper on any single term:

## Search Engines

### How it works

| Term | What it means |
| --- | --- |
| [**Crawling**](https://distill.md/how-search-engines-work) | Bots follow links and download pages from the web |
| [**Crawler / Spider / Bot**](https://distill.md/how-search-engines-work) | The automated program that discovers pages — e.g. Googlebot |
| [**Indexing**](https://distill.md/how-search-engines-work) | Analyzing a crawled page and storing what it learned in a giant database — the index |
| [**Index**](https://distill.md/how-search-engines-work) | The search engine's copy of the web, not the live web itself |
| [**Ranking**](https://distill.md/how-search-engines-work) | Deciding which pages from the index to show first for a query, and in what order |
| [**Query**](https://distill.md/how-search-engines-work) | What you type into the search box |
| [**Search Intent**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | What you *actually* want — information, to buy something, to go to a specific site, etc. |
| [**SERP**](https://en.wikipedia.org/wiki/Page_rank) | Search Engine Results Page — the page of results you see |
| [**Algorithm**](https://distill.md/how-search-engines-work) | The set of rules / systems that decides ranking |
| [**Relevance**](https://distill.md/how-search-engines-work) | How well a page matches the query |
| [**Authority**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | How trustworthy / important a page or site is seen to be, often from links |
| [**PageRank**](https://en.wikipedia.org/wiki/Page_rank) | Google's original idea: a link = a vote, votes from important pages count more |

### SEO — getting found

| Term | What it means |
| --- | --- |
| [**SEO**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Search Engine Optimization — making a page easier to find and rank |
| [**On-page SEO**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Things on the page itself: title, headings, content, images |
| [**Off-page SEO**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Things outside the page: mainly links from other sites |
| [**Technical SEO**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Making sure crawlers can find, load, and understand your site — speed, mobile, sitemaps |
| [**Backlink**](https://unfoldcro.com/knowledge/glossary-seo-terms) | A link from another site to yours — often treated as a vote of confidence |
| [**Keyword**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | The word/phrase people search for that a page targets |
| [**Keyword Density**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | Old idea: how often a keyword appears. Much less important now than covering a topic well |
| [**E-E-A-T**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Experience, Expertise, Authoritativeness, Trustworthiness — how Google judges quality |
| [**Core Web Vitals**](https://unfoldcro.com/knowledge/glossary-seo-terms) | Speed / stability measures: LCP, INP, CLS |
| [**AI Overviews**](https://distill.md/how-search-engines-work) | Google's AI-generated summary at the top of some results |
| [**AEO / GEO**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | Answer Engine Optimization / Generative Engine Optimization — getting cited inside AI answers, not just in blue links |

### History / types

| Term | What it means |
| --- | --- |
| [**Archie**](https://optimizationtheory.com/history-of-search-engines/) | 1990, first search tool — indexed FTP file names, not web pages |
| [**Directory**](https://optimizationtheory.com/history-of-search-engines/) | Early human-curated list of sites, like early Yahoo |
| [**Crawler-based engine**](https://distill.md/how-search-engines-work) | Engine that finds pages automatically, like Lycos, AltaVista, Google |
| [**Semantic Search**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | Understanding *meaning*, not just matching exact words |
| [**Personalization**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | Results tailored to you — location, history, device |
| [**Vertical Search**](https://searchsavvy.in/digital-marketing-glossary/seo-glossary/) | Search for one type of thing only — e.g. images, shopping, travel, video |

## LLMs in General

### Core ideas

| Term | What it means |
| --- | --- |
| [**LLM**](https://www.howlanguagemodelswork.com/glossary/) | Large Language Model — a very large neural network trained on huge amounts of text |
| [**Neural Network**](https://www.howlanguagemodelswork.com/glossary/) | A system of layers of adjustable numbers that learns patterns from data |
| [**Parameter**](https://www.howlanguagemodelswork.com/glossary/) | One adjustable number in the model where what it learned is stored. GPT-3 had 175 billion |
| [**Token**](https://www.howlanguagemodelswork.com/glossary/) | A chunk of text the model reads/writes — a word, part of a word, or punctuation. About 3/4 of a word on average |
| [**Context Window**](https://www.howlanguagemodelswork.com/glossary/) | How much text (in tokens) the model can look at at once — e.g. 1M tokens |
| [**Next-token Prediction**](https://cxoacademy.co/ai-encyclopedia/glossary) | The core job: given text so far, predict what token comes next, repeat |
| [**Prompt**](https://cxoacademy.co/ai-encyclopedia/glossary) | The text / instruction you give the model |
| [**Completion / Response**](https://cxoacademy.co/ai-encyclopedia/glossary) | The text the model generates after your prompt |
| [**Hallucination**](https://www.howlanguagemodelswork.com/glossary/) | When the model generates something fluent but false — it predicted plausible text, not looked it up |
| [**Inference**](https://cxoacademy.co/ai-encyclopedia/glossary) | Using a trained model to generate an answer (vs. training it) |

### How they're built

| Term | What it means |
| --- | --- |
| [**Transformer**](https://www.sunqi.org/how-llms-work-technical-guide.html) | The 2017 architecture behind almost all modern LLMs — based on attention |
| [**Attention**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Mechanism that lets the model weigh which other words in the text matter most for each word |
| [**Pre-training**](https://www.timsonaiacademy.com/academy/how-ai-works/module-5) | Stage 1: read trillions of tokens and learn to predict the next token |
| [**Fine-tuning**](https://www.timsonaiacademy.com/academy/how-ai-works/module-5) | Stage 2: adapt the pre-trained model to specific tasks / instructions |
| [**RLHF**](https://www.timsonaiacademy.com/academy/how-ai-works/module-5) | Reinforcement Learning from Human Feedback — humans rank answers, model learns to prefer better ones |
| [**Alignment**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Training the model to be helpful, honest, and safe to use |
| [**Encoder**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Part that reads/understands text — BERT used this |
| [**Decoder**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Part that generates text left-to-right — GPT models use this |
| [**Scaling Laws**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Observation: bigger models + more data + more compute = generally better performance |
| [**Few-shot Learning**](https://cxoacademy.co/ai-encyclopedia/glossary) | Model learns a task from just a few examples in the prompt, without retraining |

### Using them

| Term | What it means |
| --- | --- |
| [**Benchmark**](https://cxoacademy.co/ai-encyclopedia/glossary) | A standardized test to compare models — e.g. coding, math, reasoning |
| [**Leaderboard**](https://cxoacademy.co/ai-encyclopedia/glossary) | Public ranking from benchmarks or human votes, like LMArena |
| [**Agent / Agentic AI**](https://snehalagrawal.com/notes/modern-systems/ai-agentic-systems/) | An LLM that doesn't just answer, but takes steps — uses tools, runs code, completes tasks |
| [**Multimodal**](https://thinkscoopinc.com/glossary) | Model that handles more than text — images, audio, video, code |
| [**Open-weight / Open-source**](https://cxoacademy.co/ai-encyclopedia/glossary) | Model weights are publicly available to download and run, e.g. Llama, Qwen |
| [**Closed / Proprietary**](https://cxoacademy.co/ai-encyclopedia/glossary) | Model only available via a company's app/API, e.g. most flagship GPT / Claude / Gemini models |
| [**Temperature**](https://thinkscoopinc.com/glossary) | Setting that controls randomness — low = more predictable, high = more creative/varied |
| [**RAG**](https://snehalagrawal.com/notes/modern-systems/ai-agentic-systems/) | Retrieval-Augmented Generation — model looks up real documents first, then answers using them. This makes it more like a search engine |

## Specific LLMs / Model Families

| Term / Model | Who makes it | Known for |
| --- | --- | --- |
| [**GPT**](https://invisioned.io/blog/chatgpt-vs-claude-vs-gemini) | OpenAI | Generative Pre-trained Transformer. Powers ChatGPT. GPT-6 family in 2026 |
| [**ChatGPT**](https://invisioned.io/blog/chatgpt-vs-claude-vs-gemini) | OpenAI | The app/product built on GPT models |
| [**Claude**](https://invisioned.io/blog/chatgpt-vs-claude-vs-gemini) | Anthropic | Strong for writing, long documents, and coding agents. Claude 5.5 / Fable 5.2 in 2026 |
| [**Gemini**](https://invisioned.io/blog/chatgpt-vs-claude-vs-gemini) | Google | Google's model, deeply tied to Gmail, Docs, Drive. Gemini 4 in 2026 |
| [**Llama**](https://neochat.app/blog/ai-models-comparison) | Meta | Open-weight family, popular for developers to run / build on |
| [**DeepSeek**](https://neochat.app/blog/ai-models-comparison) | DeepSeek | Efficient, lower-cost models that got a lot of attention for strong reasoning |
| [**Grok**](https://neochat.app/blog/ai-models-comparison) | xAI | xAI's model, integrated with X |
| [**Qwen**](https://neochat.app/blog/ai-models-comparison) | Alibaba | Open-weight family, strong for multilingual and coding |
| [**BERT**](https://www.sunqi.org/how-llms-work-technical-guide.html) | Google | 2018 encoder model — not a chatbot, but foundational for understanding text |
| [**Bing / Copilot**](https://optimizationtheory.com/history-of-search-engines/) | Microsoft | Search + AI assistant, historically powered by OpenAI models |
