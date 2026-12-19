import json

import pytest

pytestmark = pytest.mark.anyio


def _group(*journal_ids):
    return {
        "data": {
            "attributes": {"transactions": [{"transaction_journal_id": j} for j in journal_ids]}
        }
    }


async def test_update_targets_the_given_split_and_keeps_the_others(firefly, mcp_client):
    firefly.payload = _group("77", "78")

    await mcp_client.call_tool(
        "update_transaction",
        {"id": "42", "category_name": "Groceries", "transaction_journal_id": "77"},
    )

    assert firefly.last.method == "PUT"
    assert json.loads(firefly.last.content) == {
        "transactions": [
            {"category_name": "Groceries", "transaction_journal_id": "77"},
            {"transaction_journal_id": "78"},
        ]
    }


async def test_update_of_a_split_group_without_split_id_is_refused(firefly, mcp_client):
    firefly.payload = _group("77", "78")

    result = await mcp_client.call_tool(
        "update_transaction", {"id": "42", "category_name": "Groceries"}, raise_on_error=False
    )

    assert result.is_error
    assert "77, 78" in result.content[0].text
    assert [r.method for r in firefly.calls] == ["GET"]


async def test_update_of_a_single_split_needs_no_split_id(firefly, mcp_client):
    firefly.payload = _group("77")

    await mcp_client.call_tool("update_transaction", {"id": "42", "category_name": "Groceries"})

    assert json.loads(firefly.last.content) == {
        "transactions": [{"category_name": "Groceries", "transaction_journal_id": "77"}]
    }
