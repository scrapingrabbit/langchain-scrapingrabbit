"""One LangChain tool per ScrapingRabbit endpoint, built from the SDK's ENDPOINTS list.

A new API endpoint shows up here after `pip install -U scrapingrabbit`; nothing in this package lists endpoints by hand.
"""
import json
from typing import Any, Dict, List, Optional

from langchain_core.tools import BaseTool, BaseToolkit, StructuredTool, ToolException
from pydantic import ConfigDict, Field, create_model
from scrapingrabbit import ENDPOINTS, ScrapingRabbit, ScrapingRabbitError

# Long answers (a full transcript, a big search page) are cut here so one call cannot flood the model's context.
DEFAULT_MAX_CHARS = 60_000
TOOL_PREFIX = "scrapingrabbit_"


def _input_model(endpoint: Dict[str, Any]) -> Any:
    fields: Dict[str, Any] = {}
    for param in endpoint["params"]:
        if param["required"]:
            fields[param["name"]] = (str, Field(..., description=param["description"]))
        else:
            fields[param["name"]] = (Optional[str], Field(None, description=param["description"]))
    model_name = "".join(part.capitalize() for part in endpoint["name"].split("_")) + "Input"
    return create_model(model_name, **fields)


def _as_text(data: Any, max_chars: int) -> str:
    text = json.dumps(data, ensure_ascii=False)
    if len(text) > max_chars:
        return f"{text[:max_chars]}\n[cut at {max_chars} characters]"
    return text


def build_tool(client: Any, endpoint: Dict[str, Any], max_chars: int = DEFAULT_MAX_CHARS) -> BaseTool:
    """A StructuredTool that calls one endpoint. API refusals come back to the agent as text, not as a crash."""
    method = getattr(client, endpoint["name"])

    def run(**kwargs: Any) -> str:
        try:
            data = method(**{name: value for name, value in kwargs.items() if value is not None})
        except ScrapingRabbitError as error:
            raise ToolException(f"{error.code}: {error.message} (failed calls are not charged)") from error
        return _as_text(data, max_chars)

    return StructuredTool(
        name=TOOL_PREFIX + endpoint["name"],
        description=endpoint["description"],
        args_schema=_input_model(endpoint),
        func=run,
        handle_tool_error=True,
        # A missing or wrong argument goes back to the model as text instead of raising in hand-written agent loops.
        handle_validation_error=True,
    )


class ScrapingRabbitToolkit(BaseToolkit):
    """Every ScrapingRabbit endpoint as a LangChain tool.

    `ScrapingRabbitToolkit().get_tools()` reads SCRAPINGRABBIT_API_KEY. Pass `include=["youtube_transcript", ...]`
    (endpoint names from `scrapingrabbit.ENDPOINTS`) to give the agent only some of them.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    api_key: Optional[str] = None
    include: Optional[List[str]] = None
    max_chars: int = DEFAULT_MAX_CHARS
    client: Optional[Any] = Field(default=None, description="A configured scrapingrabbit.ScrapingRabbit to reuse.")

    def get_tools(self) -> List[BaseTool]:
        known = {endpoint["name"] for endpoint in ENDPOINTS}
        if self.include is not None:
            unknown = sorted(set(self.include) - known)
            if unknown:
                raise ValueError(f"Unknown ScrapingRabbit endpoints: {', '.join(unknown)}. Valid names are in scrapingrabbit.ENDPOINTS.")
        client = self.client or ScrapingRabbit(api_key=self.api_key)
        chosen = [e for e in ENDPOINTS if self.include is None or e["name"] in self.include]
        return [build_tool(client, endpoint, self.max_chars) for endpoint in chosen]
