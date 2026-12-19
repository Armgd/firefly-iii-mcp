import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize(
    ("tool", "args", "method", "raw_path"),
    [
        ("get_tag", {"tag": "50% off?"}, "GET", b"/api/v1/tags/50%25%20off%3F"),
        (
            "delete_tag",
            {"tag": "x?objects=transactions#"},
            "DELETE",
            b"/api/v1/tags/x%3Fobjects%3Dtransactions%23",
        ),
    ],
)
async def test_identifiers_stay_in_their_path_segment(
    firefly, mcp_client, tool, args, method, raw_path
):
    await mcp_client.call_tool(tool, args, raise_on_error=False)

    assert firefly.last.method == method
    assert firefly.last.url.raw_path == raw_path


@pytest.mark.parametrize(
    "tag", ["..", ".", "", "food/drinks", "../data/destroy", "EUR/USD", "3\\limits"]
)
async def test_dot_segments_are_refused(firefly, mcp_client, tag):
    result = await mcp_client.call_tool("delete_tag", {"tag": tag}, raise_on_error=False)

    assert result.is_error
    assert firefly.calls == []


def test_every_path_placeholder_goes_through_segment():
    tools = Path(__file__).parent.parent / "firefly_mcp" / "tools"
    raw = [
        f"{source.name}: {placeholder}"
        for source in sorted(tools.glob("*.py"))
        for path in re.findall(r'f"(/v1/[^"]*)"', source.read_text())
        for placeholder in re.findall(r"\{([^}]*)\}", path)
        if not placeholder.startswith("segment(")
    ]

    assert raw == []
