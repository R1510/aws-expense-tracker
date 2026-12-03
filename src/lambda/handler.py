"""API Gateway → Lambda entrypoint for the expense tracker."""

from __future__ import annotations

import json
import logging
from typing import Any

from expenses import create_expense, delete_expense, get_expense, list_expenses

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def _response(status: int, body: Any) -> dict[str, Any]:
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }


def _parse_body(event: dict[str, Any]) -> dict[str, Any]:
    raw = event.get("body")
    if not raw:
        return {}
    if event.get("isBase64Encoded"):
        import base64

        raw = base64.b64decode(raw).decode("utf-8")
    if isinstance(raw, dict):
        return raw
    return json.loads(raw)


def lambda_handler(event: dict[str, Any], _context: Any) -> dict[str, Any]:
    method = (event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method") or "GET").upper()
    path = event.get("path") or event.get("rawPath") or "/"
    path_params = event.get("pathParameters") or {}

    logger.info("request method=%s path=%s", method, path)

    try:
        # Routes: /expenses and /expenses/{id}
        if path.rstrip("/").endswith("/expenses") or path.rstrip("/") == "/expenses":
            if method == "GET":
                return _response(200, {"items": list_expenses()})
            if method == "POST":
                body = _parse_body(event)
                item = create_expense(body)
                return _response(201, item)
            return _response(405, {"error": "Method not allowed"})

        expense_id = path_params.get("id") or path_params.get("expense_id")
        if not expense_id and "/expenses/" in path:
            expense_id = path.rstrip("/").split("/")[-1]

        if expense_id:
            if method == "GET":
                item = get_expense(expense_id)
                if not item:
                    return _response(404, {"error": "Expense not found"})
                return _response(200, item)
            if method == "DELETE":
                deleted = delete_expense(expense_id)
                if not deleted:
                    return _response(404, {"error": "Expense not found"})
                return _response(200, {"deleted": True, "expense_id": expense_id})
            return _response(405, {"error": "Method not allowed"})

        return _response(404, {"error": "Not found", "path": path})
    except ValueError as exc:
        return _response(400, {"error": str(exc)})
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})
    except Exception:
        logger.exception("unhandled error")
        return _response(500, {"error": "Internal server error"})
