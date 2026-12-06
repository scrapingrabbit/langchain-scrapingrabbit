"""LangChain's standard tool tests (langchain-tests). Run with pytest; needs `pip install langchain-tests pytest`."""
from langchain_tests.unit_tests import ToolsUnitTests
from scrapingrabbit import ENDPOINTS, ScrapingRabbit

from langchain_scrapingrabbit import build_tool

TRANSCRIPT = next(e for e in ENDPOINTS if e["name"] == "youtube_transcript")


def make_tool(api_key: str):
    return build_tool(ScrapingRabbit(api_key), TRANSCRIPT)


class TestScrapingRabbitToolStandard(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return make_tool

    @property
    def tool_constructor_params(self) -> dict:
        return {"api_key": "sr_live_test_key"}

    @property
    def tool_invoke_params_example(self) -> dict:
        return {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
