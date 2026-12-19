import json

import pytest
from fastmcp import FastMCP

from firefly_mcp.tools import autocomplete, insights

pytestmark = pytest.mark.anyio

ROW = {"id": "1", "name": "Groceries", "difference": "-12.50", "currency_code": "EUR"}


async def _tool_names(module) -> list[str]:
    scratch = FastMCP("scratch")
    module.register(scratch)
    return [t.name for t in await scratch.list_tools()]


async def _required_args(mcp_client, name: str) -> dict:
    tool = next(t for t in await mcp_client.list_tools() if t.name == name)
    values = {"string": "2026-01-01", "integer": 1, "array": [1]}
    schema = tool.input_schema
    return {
        arg: values.get(schema["properties"][arg].get("type"), "2026-01-01")
        for arg in schema.get("required", [])
    }


@pytest.mark.parametrize("module", [insights, autocomplete])
async def test_tools_return_firefly_array_responses(firefly, mcp_client, module):
    firefly.payload = [ROW]
    names = [n for n in await _tool_names(module) if n != "get_basic_summary"]
    assert names
    for name in names:
        result = await mcp_client.call_tool(
            name, await _required_args(mcp_client, name), raise_on_error=False
        )
        assert not result.is_error, name
        assert json.loads(result.content[0].text) == [ROW], name
