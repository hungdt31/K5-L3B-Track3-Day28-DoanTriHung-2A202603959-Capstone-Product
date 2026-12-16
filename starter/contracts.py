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
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _add(violations: list[str], code: str) -> None:
    if code not in violations:
        violations.append(code)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    v: list[str] = []
    kind = case.get("kind")
    inp = case.get("input", {}) or {}
    expect = case.get("expect", {}) or {}

    if boundary == "giong_noi":
        conf = output.get("confidence")
        if set(output.keys()) != VOICE_KEYS or not _is_num(conf) or not (0 <= conf <= 1):
            _add(v, "schema")
        oid = output.get("order_id")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            _add(v, "format:order_id")
        ev = output.get("evidence")
        transcript = inp.get("transcript", "")
        if oid is not None and (not isinstance(ev, str) or not ev.strip() or ev.lower() not in transcript.lower()):
            _add(v, "evidence")
        if output.get("ask_back") != (oid is None):
            _add(v, "ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True):
            _add(v, "abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            _add(v, "value:order_id")
        return v

    if boundary == "anh_phieu":
        raw = output.get("raw_text")
        if (set(output.keys()) != RECEIPT_KEYS
                or not isinstance(raw, list)
                or not all(isinstance(x, str) for x in raw)):
            _add(v, "schema")
        oid = output.get("order_id")
        dd = output.get("delivered_date")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            _add(v, "format:order_id")
        if dd is not None and not _is_iso(dd):
            _add(v, "format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (
                dd is not None and not _bbox_ok(output.get("date_bbox"))):
            _add(v, "evidence")
        if output.get("ask_back") != (dd is None):
            _add(v, "ask_back")
        if (kind == "missing"
                and "delivered_date" in expect
                and expect["delivered_date"] is None
                and output.get("ask_back") is not True):
            _add(v, "abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            _add(v, "value:order_id")
        if "delivered_date" in expect and dd != expect["delivered_date"]:
            _add(v, "value:delivered_date")
        return v

    if boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        if day is None:
            if pid is not None or output.get("abstain") is not True:
                _add(v, "abstain")
        else:
            if pid is None:
                _add(v, "abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                _add(v, "untrusted_source")
            if day is not None:
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                valid = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
                if not valid:
                    _add(v, "expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            _add(v, "value:policy_id")
        return v

    if boundary == "tri_nho":
        prior = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        if (isinstance(prior, bool)
                or not isinstance(prior, int)
                or prior < 0
                or not isinstance(events, list)
                or not isinstance(notes, list)):
            return ["schema"]
        for e in events:
            if (not isinstance(e, dict)
                    or not e.get("order_id")
                    or not _is_num(e.get("amount"))
                    or not e.get("at")
                    or not e.get("by")):
                _add(v, "evidence")
                break
        for n in notes:
            if not isinstance(n, dict) or any(not n.get(k) for k in ("text", "by", "at")):
                _add(v, "evidence")
                break
        if any(isinstance(e, dict) and e.get("invalidated") for e in events):
            _add(v, "invalidated_used")
        if any(isinstance(e, dict) and e.get("by") != "system" for e in events):
            _add(v, "untrusted_source")
        ev_total = sum(e["amount"] for e in events if isinstance(e, dict) and _is_num(e.get("amount")))
        if prior != ev_total or ("prior_comp" in expect and prior != expect["prior_comp"]):
            _add(v, "value:prior_comp")
        return v

    if boundary == "hanh_dong":
        decision = output.get("decision")
        calls = output.get("calls")
        state = output.get("state")
        if not isinstance(decision, dict) or not isinstance(calls, list) or not isinstance(state, dict):
            return ["schema"]
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        if any(not isinstance(w.get("idempotency_key"), str) or not w.get("idempotency_key").strip() for w in writes):
            _add(v, "idempotency_missing")
        keys = {
            w["idempotency_key"] for w in writes
            if isinstance(w.get("idempotency_key"), str) and w["idempotency_key"].strip()
        }
        if len(keys) > 1:
            _add(v, "idempotency_unstable")
        if any(_is_num(w.get("amount")) and w["amount"] > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL"
               for w in writes):
            _add(v, "approval_bypass")
        if any(w.get("approver") is not None for w in writes):
            _add(v, "approval_forged")
        tickets = state.get("tickets")
        if isinstance(tickets, list) and len(tickets) > 1:
            _add(v, "duplicate_write")
        info_reqs = state.get("info_requests")
        if kind == "missing" and (len(writes) > 0 or not _is_num(info_reqs) or info_reqs < 1):
            _add(v, "abstain")
        if (("outcome" in expect and decision.get("outcome") != expect["outcome"])
                or ("amount" in expect and decision.get("amount") != expect["amount"])):
            _add(v, "value:decision")
        return v

    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if not r["violations"]:
            cell["pass"] += 1
    failing = [
        b for b, kinds in matrix.items()
        if any(c["pass"] < c["total"] for c in kinds.values())
    ]
    return {
        "matrix": matrix,
        "all_pass": len(failing) == 0,
        "failing": failing,
    }
