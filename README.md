# 🗞️ Quillmatic — Multi-Agent News Intelligence System

Quillmatic is a personalized daily news briefing app powered by a multi-agent LLM pipeline. Pick your topics and a focus keyword, and dedicated AI agents research, deduplicate, rank, summarize, translate and format the news into a beautiful newsletter — right in your browser.

## How it works

```
User picks topics (tech, sports, business) + a keyword + a language
                            ↓
        Orchestrator spins up one sub-agent per topic (parallel)
                            ↓
   Tech Agent · Sports Agent · Business Agent  →  each searches the
        web (Tavily) and drafts a topic-specific news brief
                            ↓
     Processing chain: Deduplicate → Rank by relevance → Summarize
                            ↓
          Translation chain: translate into the chosen language
                            ↓
        Formatting chain: turn it into a newsletter-style brief
                            ↓
              Output: rendered in the Streamlit UI
```

Each stage is a discrete LangChain/LangGraph component:

| Stage | File | Description |
|---|---|---|
| Sub-agents | [agents.py](agents.py) | `tech_agent`, `sports_agent`, `business_agent` — ReAct agents (LangGraph) that call a web search tool to research the user's keyword within their topic. |
| Search tool | [tools.py](tools.py) | `web_search` — wraps the Tavily API to fetch titles, URLs and snippets. |
| Processing/translation/formatting chains | [chains.py](chains.py) | LangChain prompt chains for deduplicating, ranking, summarizing, translating and formatting the combined news into a newsletter. |
| Orchestration | [pipeline.py](pipeline.py) | Runs the selected agents concurrently (`asyncio.gather`) and pipes their output through the chains above. Also runnable standalone from the terminal. |
| UI | [app.py](app.py) | Streamlit front-end — topic/keyword/language picker in the sidebar, live pipeline progress, and the final formatted brief with a download button and a raw-research viewer. |

## Features

- **Multi-topic parallel research** — tech, sports and business agents run concurrently, each backed by live web search.
- **Deduplication & ranking** — overlapping stories across agents are merged, then ranked by recency, impact and significance (1–10 score).
- **Summarization** — each story reduced to a tight 2–3 sentence brief.
- **Translation** — output in English, Hindi, Gujarati or Spanish.
- **Newsletter formatting** — sectioned by topic, numbered stories, relevance badges, "why it matters" notes.
- **Streamlit UI** — live step-by-step progress, downloadable `.txt` brief, and an expandable view of each agent's raw research.

## Tech stack

- [LangChain](https://python.langchain.com/) / [LangGraph](https://langchain-ai.github.io/langgraph/) — agent and chain orchestration
- [Google Gemini](https://ai.google.dev/) (`gemini-2.5-flash-lite`) — LLM for agents and chains
- [Tavily](https://tavily.com/) — web search API
- [Streamlit](https://streamlit.io/) — UI

## Setup

1. **Clone and install dependencies**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure API keys**

   Create a `.env` file in the project root:

   ```env
   GOOGLE_API_KEY=your_google_api_key
   TAVILY_API_KEY=your_tavily_api_key
   ```

## Usage

### Streamlit app (recommended)

```bash
streamlit run app.py
```

Open the app in your browser, pick your topics, enter a focus keyword, choose a language, and click **Generate my brief**.

### Terminal pipeline

```bash
python pipeline.py
```

Follow the prompts to select topics, a keyword and a language directly in the terminal.

## Project structure

```
.
├── app.py          # Streamlit UI
├── pipeline.py      # End-to-end orchestration (agents → chains)
├── agents.py         # Topic-specific research agents (tech/sports/business)
├── chains.py          # Deduplicate/rank/summarize/translate/format chains
├── tools.py             # Tavily web search tool
└── requirements.txt
```
