"""issue_purchase_invoice refuses payloads that are not real invoices (no POST)."""

from __future__ import annotations

import httpx
import pytest
import respx

from manager_mcp.client import ManagerClient
from manager_mcp.scopes import WritePolicy
from manager_mcp.server import _make_create_tool
from manager_mcp.task_tools import issue_purchase_invoice, record_expense

BASE = "http://example.test/api2"

VALID = {
    "IssueDate": "2026-10-06T00:00:00",
    "Reference": "4558889763",
    "Supplier": "00aeadfa-641a-4ba7-96a7-3a6bc4bfd441",
    "Lines": [{"Account": "3540b10d-2dbe-431c-9627-34afbc84c5be", "Qty": 2,
               "PurchaseUnitPrice": 355.68, "LineDescription": "QST 100 180"}],
}


@pytest.fixture(autouse=True)
def _env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MANAGER_API_URL", BASE)
    monkeypatch.setenv("MANAGER_API_KEY", "k")
    monkeypatch.setenv("MANAGER_MCP_WRITE_SCOPES", "purchases")


def _client() -> ManagerClient:
    return ManagerClient(BASE, "k", policy=WritePolicy(frozenset({"purchases"}), frozenset()))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "fields, missing",
    [
        ({}, {"fields"}),
        ({"Lines": []}, {"Supplier", "IssueDate", "Reference", "Lines"}),
        ({**VALID, "Supplier": ""}, {"Supplier"}),
        ({**VALID, "Lines": [{"PurchaseUnitPrice": 1.0}]}, {"Lines[1].Account"}),
        ({**VALID, "Lines": [{"Account": "a", "PurchaseUnitPrice": "355.68"}]},
         {"Lines[1].PurchaseUnitPrice"}),
        ({**VALID, "Lines": [{"Account": "a", "PurchaseUnitPrice": True}]},
         {"Lines[1].PurchaseUnitPrice"}),
    ],
)
@respx.mock
async def test_incomplete_invoice_is_refused_without_posting(fields, missing) -> None:
    route = respx.post(f"{BASE}/purchase-invoice-form").mock(
        return_value=httpx.Response(201, json={"Key": "should-not-happen"}))
    client = _client()
    out = await issue_purchase_invoice(client, client.policy, fields)
    await client.aclose()
    assert out["status"] == "precondition_failed"
    assert {m["name"] for m in out["preconditions"]["missing"]} == missing
    assert not route.called


@pytest.mark.asyncio
@respx.mock
async def test_complete_invoice_is_posted() -> None:
    key = "01a120a8-75f4-7792-84d2-c6eccea9d7d1"  # gitleaks:allow (mocked record key)
    route = respx.post(f"{BASE}/purchase-invoice-form").mock(
        return_value=httpx.Response(201, json={"Key": key, **VALID}))
    respx.get(f"{BASE}/purchase-invoice-form/{key}").mock(
        return_value=httpx.Response(200, json={"Key": key, **VALID}))
    client = _client()
    out = await issue_purchase_invoice(client, client.policy, VALID)
    await client.aclose()
    assert route.called
    assert out["status"] == "ok"
    assert out["keys"]["purchase_invoice"] == key


@pytest.mark.asyncio
@respx.mock
async def test_other_purchase_invoice_routes_refuse_an_empty_payload() -> None:
    route = respx.post(f"{BASE}/purchase-invoice-form")
    client = _client()
    expense = await record_expense(client, client.policy, {})
    await client.aclose()
    created = await _make_create_tool("purchase_invoices")({})
    assert expense["status"] == created["status"] == "precondition_failed"
    assert not route.called
