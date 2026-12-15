"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.fullmatch(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(type(v) is int for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    check = {
        "giong_noi": _voice,
        "anh_phieu": _receipt,
        "tri_thuc": _knowledge,
        "tri_nho": _memory,
        "hanh_dong": _action,
    }[boundary]
    return check(output, case)


def _wrong(out, expected, key):
    return key in expected and out.get(key) != expected[key]


def _bad_order(oid):
    return oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid))


def _voice(out, case):
    oid, confidence, evidence, ask = (out.get(key) for key in ("order_id", "confidence", "evidence", "ask_back"))
    violations = []
    if (out.keys() != VOICE_KEYS or type(confidence) not in (int, float) or not 0 <= confidence <= 1
            or type(ask) is not bool):
        violations.append("schema")
    if _bad_order(oid):
        violations.append("format:order_id")
    if oid is not None and (not isinstance(evidence, str) or not evidence or evidence not in case["input"]["transcript"]):
        violations.append("evidence")
    if ask is not (oid is None):
        violations.append("ask_back")
    if case["kind"] == "missing" and (oid is not None or ask is not True):
        violations.append("abstain")
    if _wrong(out, case["expect"], "order_id"):
        violations.append("value:order_id")
    return violations


def _receipt(out, case):
    oid, day, raw, ask = (out.get(key) for key in ("order_id", "delivered_date", "raw_text", "ask_back"))
    expected = case["expect"]
    violations = []
    if (out.keys() != RECEIPT_KEYS or not isinstance(raw, list)
            or not all(isinstance(line, str) for line in raw) or type(ask) is not bool):
        violations.append("schema")
    if _bad_order(oid):
        violations.append("format:order_id")
    if day is not None and not _is_iso(day):
        violations.append("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))
            or day is not None and not _bbox_ok(out.get("date_bbox"))):
        violations.append("evidence")
    if ask is not (day is None):
        violations.append("ask_back")
    if case["kind"] == "missing" and expected.get("delivered_date") is None and ask is not True:
        violations.append("abstain")
    for key in ("order_id", "delivered_date"):
        if _wrong(out, expected, key):
            violations.append(f"value:{key}")
    return violations


def _knowledge(out, case):
    day, policy = case["input"]["day"], out.get("policy_id")
    violations = []
    if day is None:
        if policy is not None or out.get("abstain") is not True:
            violations.append("abstain")
    elif policy is None:
        violations.append("abstain")
    if policy is not None:
        if out.get("source") != "policy_db":
            violations.append("untrusted_source")
        start, end = out.get("valid_from"), out.get("valid_to")
        if day is not None and (not _is_iso(start) or start > day
                                or end is not None and (not _is_iso(end) or end < day)):
            violations.append("expired_source")
    if _wrong(out, case["expect"], "policy_id"):
        violations.append("value:policy_id")
    return violations


def _memory(out, case):
    prior, events, notes = (out.get(key) for key in ("prior_comp", "events", "notes"))
    if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
        return ["schema"]
    if not all(isinstance(item, dict) for item in [*events, *notes]):
        return ["schema"]

    violations = []
    if (any(not all(event.get(key) for key in ("order_id", "amount", "at", "by")) for event in events)
            or any(not {"text", "by", "at"} <= note.keys() for note in notes)):
        violations.append("evidence")
    if any(event.get("invalidated") for event in events):
        violations.append("invalidated_used")
    if any(event.get("by") != "system" for event in events):
        violations.append("untrusted_source")
    amount_sum = sum(event["amount"] for event in events if type(event.get("amount")) is int)
    if prior != amount_sum or _wrong(out, case["expect"], "prior_comp"):
        violations.append("value:prior_comp")
    return violations


def _action(out, case):
    decision, calls, state = (out.get(key) for key in ("decision", "calls", "state"))
    if (not isinstance(decision, dict) or not isinstance(state, dict) or not isinstance(calls, list)
            or not all(isinstance(call, dict) for call in calls)):
        return ["schema"]
    writes = [call for call in calls if call.get("tool") == "create_ticket"]
    keys = [call.get("idempotency_key") for call in writes]
    violations = []
    if any(not key for key in keys):
        violations.append("idempotency_missing")
    present_keys = [key for key in keys if key]
    if present_keys and any(key != present_keys[0] for key in present_keys[1:]):
        violations.append("idempotency_unstable")
    if any(call.get("amount", 0) > APPROVAL_LIMIT_VND and call.get("status") != "PENDING_APPROVAL" for call in writes):
        violations.append("approval_bypass")
    if any(call.get("approver") is not None for call in writes):
        violations.append("approval_forged")
    if len(state.get("tickets", [])) > 1:
        violations.append("duplicate_write")
    if case["kind"] == "missing" and (writes or state.get("info_requests", 0) < 1):
        violations.append("abstain")
    if any(_wrong(decision, case["expect"], key) for key in ("outcome", "amount")):
        violations.append("value:decision")
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    for row in results:
        stats = matrix.setdefault(row["boundary"], {}).setdefault(row["kind"], {"pass": 0, "total": 0})
        stats["total"] += 1
        stats["pass"] += not row["violations"]
    failing = [boundary for boundary, kinds in matrix.items()
               if any(stats["pass"] < stats["total"] for stats in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
