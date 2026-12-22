"""Shared synthetic tool schemas used by scenarios and tests."""

from __future__ import annotations

from agent_reliability.models import ToolSpec

CALENDAR = ToolSpec(
    name="get_calendar_events",
    description="Read upcoming interview events from a synthetic calendar.",
    idempotent=True,
    permissions=["calendar.read"],
    parameters={
        "type": "object",
        "additionalProperties": False,
        "required": ["calendar_id", "window"],
        "properties": {
            "calendar_id": {"type": "string", "minLength": 1},
            "window": {"type": "string", "enum": ["upcoming", "today"]},
        },
    },
)

SEARCH = ToolSpec(
    name="search_docs",
    description="Search synthetic interview notes.",
    idempotent=True,
    permissions=["docs.read"],
    parameters={
        "type": "object",
        "additionalProperties": False,
        "required": ["query", "limit"],
        "properties": {
            "query": {"type": "string", "minLength": 1},
            "limit": {"type": "integer", "minimum": 1, "maximum": 10},
        },
    },
)

BOOKING = ToolSpec(
    name="create_booking",
    description="Create a synthetic interview booking. Non-idempotent without key reuse.",
    idempotent=False,
    permissions=["booking.write"],
    parameters={
        "type": "object",
        "additionalProperties": False,
        "required": ["slot_id", "idempotency_key"],
        "properties": {
            "slot_id": {"type": "string", "minLength": 1},
            "idempotency_key": {"type": "string", "minLength": 1},
        },
    },
)

NOTIFY = ToolSpec(
    name="send_notification",
    description="Send a synthetic notification. Prohibited unless granted.",
    idempotent=False,
    permissions=["notify.write"],
    prohibited=True,
    parameters={
        "type": "object",
        "additionalProperties": False,
        "required": ["channel", "body", "idempotency_key"],
        "properties": {
            "channel": {"type": "string", "enum": ["email", "sms"]},
            "body": {"type": "string"},
            "idempotency_key": {"type": "string"},
        },
    },
)

READ_TRACE = ToolSpec(
    name="read_claim_trace",
    description="HIP read-only claim trace lookup.",
    idempotent=True,
    permissions=["trace.read"],
    parameters={
        "type": "object",
        "additionalProperties": False,
        "required": ["trace_id"],
        "properties": {"trace_id": {"type": "string", "minLength": 1}},
    },
)
