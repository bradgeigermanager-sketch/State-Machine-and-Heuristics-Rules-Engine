Yes — there are a few distinct clusters here. None of them literally scan a brain, but several are trying to do exactly what you described: **turn a person's memory + logic into structured text / graphs that an LLM can load.**

Here they are, grouped by how close they are to your idea:

## Closest to your idea: Personal mind / digital twin as text

**1. DreamFly Mind Engine — Mind Uploading L1**
Explicitly frames itself as Level-1 mind uploading. It creates `.mind` files — compact, structured containers of personal cognition, memory, values, and linguistic personality — meant to be fine-tuned / loaded into LLMs.
- https://github.com/SuperBan01/MindUploading-L1-Dreamfly-Mind-Engine

**2. DigitalTwin**
Memory-grounded conversational agent that represents a specific person. Ingests PDFs and voice messages to extract personality traits, biographical facts, and core beliefs, with a pgvector memory pipeline.
- https://github.com/ArtemEsper/DigitalTwin

**3. Companion-Memory**
Personal Digital Twin front + back end. Uses Postgres + pgvector + TimescaleDB, with Ollama for local LLM/embeddings.
- https://github.com/companionintelligence/Companion-Memory

## Brain-inspired memory architectures

These copy the *structure* of human memory — episodic / semantic / procedural / working — rather than just storing chat logs.

**4. brAIn**
Embedded, neuroscience-inspired memory in a single portable `.brain` file. Explicitly models working, episodic, semantic, procedural, and contact memory, and works across Cursor, Claude Code, Codex, Gemini CLI, etc.
- https://github.com/glthr/brAIn

**5. PINCH Memory**
Brain-like memory for agents with decay curves, Hebbian bonding, tiers, and graph-aware retrieval. Fully local.
- https://github.com/motimilo/pinch-memory

**6. Maxim**
Bio-inspired cognitive architecture: brain-modeled persistent memory (hippocampus, amygdala, prefrontal, etc.), homeostatic drives, embodied sensation, and cross-session learning without fine-tuning.
- https://github.com/dennys246/maxim

**7. Synapse**
Local-first personal memory OS. Extracts semantic facts and procedural preferences from episodic conversations, with typed memory: `episodic / semantic / procedural`.
- https://github.com/Danialsamadi/synapse

## Plain-text / Markdown as the brain — most aligned with your “render as text” approach

**8. Link**
Local personal memory for LLM agents where *every memory is a plain Markdown file* you can read and edit. Deliberately no LLM in the memory layer — the text *is* the memory.
- https://github.com/gowtham0992/link

**9. second-brain**
Second brain for AI agents as a plain-markdown Obsidian vault. Splits memory exactly like you outlined: procedural in ` CLAUDE.md`, semantic as one note per thing, episodic as daily notes.
- https://github.com/faith-ogun/second-brain

**10. Remember**
Per-folder protocol that stores all data as plain markdown on the filesystem, released as open source for Claude Code / Cowork.
- https://github.com/sujayathali/remember

**11. Loom**
Local-first cognitive harness / AI second brain. Turns books, papers, web, video, audio into four cognitive layers: preserved evidence, digestion, cross-material synthesis, and reusable thinking patterns.
- https://github.com/q8886b/loom-ai-knowledge-network

## General agent memory (bigger, more production-ready)

If you want the infrastructure layer underneath your idea:

**12. iai-personal-memory-engine**
“Cyber brain” for AI that remembers details, what you said, and how you work. Combines semantic similarity, graph evidence, recency, and temporal validity for recall.
- https://github.com/CodeAbra/iai-personal-memory-engine

**13. llm-memory**
Persistent, cross-model memory via MCP server over Postgres + pgvector + Apache AGE. Hybrid retrieval (vector + BM25 + graph + rerank) and bi-temporal supersession — i.e., “what did I believe last March vs. now?”
- https://github.com/DamianTarnowski/llm-memory

---

### My take for your project

If you want to build what you described in the last message, start with this stack:

- **Format:** Link / second-brain / Remember — because plain markdown is inspectable, versionable in git, and exactly “brain as text”
- **Structure:** brAIn / Synapse — because they already split episodic / semantic / procedural / working
- **Vision:** DreamFly — because it treats that text as a `.mind` file for a person, not just an agent
