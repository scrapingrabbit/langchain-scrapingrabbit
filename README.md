# langchain-scrapingrabbit

LangChain tools and a document loader for the [ScrapingRabbit](https://scrapingrabbit.com) web data API: YouTube transcripts and comments, TikTok, Instagram, X, Amazon, Google and SEO data for agents and RAG pipelines.

- Every API endpoint as a LangChain tool, with typed, described arguments.
- API refusals come back to the agent as text it can act on, not as an exception that stops the run.
- You pay only for successful calls. Failed calls are free, and so is a 404 (not found). A successful call with an empty result, such as a profile without posts, is charged like any other.
- New accounts get 1,000 free credits and a first key, no card needed: [scrapingrabbit.com/login](https://scrapingrabbit.com/login).

## Install

```bash
pip install langchain-scrapingrabbit
export SCRAPINGRABBIT_API_KEY=sr_live_...
```

## Tools for agents

The agent example also needs LangChain itself and a model package: `pip install langchain langchain-anthropic` and `export ANTHROPIC_API_KEY=...`.

```python
from langchain.agents import create_agent
from langchain_scrapingrabbit import ScrapingRabbitToolkit

tools = ScrapingRabbitToolkit(include=["youtube_transcript", "domain_age_checker"]).get_tools()
agent = create_agent("anthropic:claude-sonnet-5-5", tools=tools)
agent.invoke({"messages": [{"role": "user", "content": "Summarise https://www.youtube.com/watch?v=dQw4w9WgXcQ"}]})
```

Leave out `include` to get every endpoint. Names come from `scrapingrabbit.ENDPOINTS`:

```python
from scrapingrabbit import ENDPOINTS
print([e["name"] for e in ENDPOINTS])
```

Each tool returns the answer's data as JSON text, cut at 60,000 characters (change with `max_chars=`).

## YouTube transcripts as documents

```python
from langchain_scrapingrabbit import ScrapingRabbitYouTubeTranscriptLoader

docs = ScrapingRabbitYouTubeTranscriptLoader(["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]).load()
docs[0].page_content       # the transcript as plain text
docs[0].metadata           # source, video_id, language, is_auto_generated
```

A video is charged only when it returns a transcript (see [scrapingrabbit.com/pricing](https://scrapingrabbit.com/pricing) for credits per call). A video without captions raises `scrapingrabbit.ScrapingRabbitError` with code `UPSTREAM_NOT_FOUND`.

## Also available

[Python client](https://github.com/scrapingrabbit/scrapingrabbit-python) · [Node.js client](https://github.com/scrapingrabbit/scrapingrabbit-node) · [MCP server](https://github.com/scrapingrabbit/scrapingrabbit-mcp) · [Agent skill](https://github.com/scrapingrabbit/scrapingrabbit-skills)

## Develop

```bash
pip install -e .
python -m unittest discover -s tests   # runs the tools against a local fake API
```

## License

MIT
