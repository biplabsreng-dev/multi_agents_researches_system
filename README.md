# The Research Desk — Multi-Agent Research Pipeline

A LangChain-based multi-agent research system with a Streamlit UI:

1. **Search agent** (Tavily tool) finds recent, reliable sources on a topic.
2. **Reader agent** (BeautifulSoup tool) scrapes the most relevant source for deeper content.
3. **Writer chain** (LCEL) drafts a structured report from the gathered research.
4. **Critic chain** (LCEL) reviews the report and scores it.

## Project structure

```
.
├── streamlit_app.py     # UI — run this
├── pipeline.py           # Orchestrates the 4-step pipeline, reports live progress
├── agents.py             # Agent + chain builders (search, reader, writer, critic)
├── tools.py              # web_search (Tavily) and scrape_url (BeautifulSoup) tools
├── requirements.txt
└── .env.example          # Copy to .env and fill in your keys
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then edit .env with your real keys
```

You need:
- An **OpenAI API key** (https://platform.openai.com/api-keys)
- A **Tavily API key** (https://tavily.com) for web search

Keys can also be pasted directly into the sidebar of the app if you'd rather not use a `.env` file.

## Run

```bash
streamlit run streamlit_app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`), enter a topic, and click **Open Case**.

## Notes on what changed from the original scripts

- **Bug fix**: in `pipeline.py`, step 2 was building a second *search* agent instead of the *reader* agent (`build_search_agent()` was called twice). It now correctly calls `build_reader_agent()`, so scraping actually uses the `scrape_url` tool.
- `agents.py` and `pipeline.py` now accept a `model` and `temperature`, and `pipeline.py` accepts a `progress_callback` so any UI can report live step-by-step status instead of only printing to the console. The original CLI usage (`python pipeline.py`) still works unchanged.
- `tools.py` is functionally identical, just without the debug `rich` print override.
