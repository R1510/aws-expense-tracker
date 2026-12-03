"""Expense CRUD helpers for DynamoDB."""

from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import boto3
from boto3.dynamodb.conditions import Key

TABLE_NAME = os.environ.get("EXPENSES_TABLE", "expenses")
# Demo user until Cognito (Phase 3). Replace with authenticated user id later.
DEFAULT_USER_ID = os.environ.get("DEFAULT_USER_ID", "demo-user")

_dynamodb = boto3.resource("dynamodb")
_table = _dynamodb.Table(TABLE_NAME)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _to_dynamo(value: Any) -> Any:
    """Convert floats to Decimal (DynamoDB requirement)."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, dict):
        return {k: _to_dynamo(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_dynamo(v) for v in value]
    return value


def _from_dynamo(item: dict[str, Any]) -> dict[str, Any]:
    """Make DynamoDB items JSON-serializable."""
    out: dict[str, Any] = {}
    for key, value in item.items():
        if isinstance(value, Decimal):
            out[key] = float(value) if value % 1 else int(value)
        else:
            out[key] = value
    return out


def create_expense(body: dict[str, Any], user_id: str = DEFAULT_USER_ID) -> dict[str, Any]:
    required = ("amount", "category", "description", "date")
    missing = [field for field in required if field not in body]
    if missing:
        raise ValueError(f"Missing fields: {', '.join(missing)}")

    expense_id = str(uuid.uuid4())
    item = {
        "user_id": user_id,
        "expense_id": expense_id,
        "amount": body["amount"],
        "category": str(body["category"]).strip().lower(),
        "description": str(body["description"]).strip(),
        "date": str(body["date"]),
        "created_at": _now_iso(),
    }
    _table.put_item(Item=_to_dynamo(item))
    return _from_dynamo(item)


def list_expenses(user_id: str = DEFAULT_USER_ID) -> list[dict[str, Any]]:
    response = _table.query(KeyConditionExpression=Key("user_id").eq(user_id))
    items = [_from_dynamo(i) for i in response.get("Items", [])]
    items.sort(key=lambda x: x.get("date", ""), reverse=True)
    return items


def get_expense(expense_id: str, user_id: str = DEFAULT_USER_ID) -> dict[str, Any] | None:
    response = _table.get_item(Key={"user_id": user_id, "expense_id": expense_id})
    item = response.get("Item")
    return _from_dynamo(item) if item else None


def delete_expense(expense_id: str, user_id: str = DEFAULT_USER_ID) -> bool:
    existing = get_expense(expense_id, user_id)
    if not existing:
        return False
    _table.delete_item(Key={"user_id": user_id, "expense_id": expense_id})
    return True
