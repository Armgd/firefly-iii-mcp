import pytest

pytestmark = pytest.mark.anyio

FORBIDDEN = ("`accounts[]`", "Pass `currency_code` to every insight call")


async def test_macro_rules_only_name_arguments_the_tools_accept(mcp_client):
    prompt = await mcp_client.get_prompt(
        "analyze_trend", {"dimension": "net_worth", "accounts": "[1]", "currency_code": "EUR"}
    )
    text = " ".join(" ".join(m.content.text for m in prompt.messages).split())
    assert not [phrase for phrase in FORBIDDEN if phrase in text]
    overview = next(
        t for t in await mcp_client.list_tools() if t.name == "get_account_overview_chart"
    )
    assert "accounts" not in overview.input_schema["properties"]
    assert "keep only those accounts' series" in text
