import json

import pytest

pytestmark = pytest.mark.anyio


async def test_update_targets_the_given_split(firefly, mcp_client):
    await mcp_client.call_tool(
        "update_transaction",
        {"id": "42", "category_name": "Groceries", "transaction_journal_id": "77"},
    )

    assert json.loads(firefly.last.content) == {
        "transactions": [{"category_name": "Groceries", "transaction_journal_id": "77"}]
    }
