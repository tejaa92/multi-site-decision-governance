#!/usr/bin/env python3
"""Validate ADIV JSON records against the repository schemas and governance rules.

Standard-library only. Structural/schema errors and governance-rule errors are
reported together. A record may be structurally valid while one or more ADIV
gates fail; failed gates remain valid, reviewable records.
Usage: python tools/validate.py <record.json> [<record.json> ...]
"""
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMAS = {
    "boundary": ROOT / "schema" / "autonomy-boundary.schema.json",
    "decision": ROOT / "schema" / "decision-record.schema.json",
}

def _type_ok(value, expected):
    types = expected if isinstance(expected, list) else [expected]
    for t in types:
        if t == "null" and value is None: return True
        if t == "object" and isinstance(value, dict): return True
        if t == "array" and isinstance(value, list): return True
        if t == "string" and isinstance(value, str): return True
        if t == "boolean" and isinstance(value, bool): return True
        if t == "integer" and isinstance(value, int) and not isinstance(value, bool): return True
        if t == "number" and isinstance(value, (int, float)) and not isinstance(value, bool): return True
    return False

def _date_format(value, fmt):
    if not isinstance(value, str): return False
    try:
        if fmt == "date":
            dt.date.fromisoformat(value)
        elif fmt == "date-time":
            parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None: return False
        else:
            return True
        return True
    except ValueError:
        return False

def _matches(value, condition):
    if "const" in condition and value != condition["const"]:
        return False
    if "enum" in condition and value not in condition["enum"]:
        return False
    if "type" in condition and not _type_ok(value, condition["type"]):
        return False
    if isinstance(value, dict):
        if any(key not in value for key in condition.get("required", [])):
            return False
        for key, child in condition.get("properties", {}).items():
            if key in value and not _matches(value[key], child):
                return False
    return True

def _schema_errors(value, schema, path="$"):
    errors = []
    expected = schema.get("type")
    if expected and not _type_ok(value, expected):
        return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: must be one of {schema['enum']!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: must contain at least {schema['minLength']} characters")
        if "format" in schema and not _date_format(value, schema["format"]):
            errors.append(f"{path}: must be a valid ISO {schema['format']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: must be >= {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: must be <= {schema['maximum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: must contain at least {schema['minItems']} items")
        if schema.get("uniqueItems") and len(value) != len({json.dumps(x, sort_keys=True) for x in value}):
            errors.append(f"{path}: items must be unique")
        if "items" in schema:
            for i, item in enumerate(value):
                errors.extend(_schema_errors(item, schema["items"], f"{path}[{i}]"))
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value: errors.append(f"{path}: missing required property {key!r}")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props: errors.append(f"{path}: unexpected property {key!r}")
        for key, item in value.items():
            if key in props:
                errors.extend(_schema_errors(item, props[key], f"{path}.{key}"))
    for rule in schema.get("allOf", []):
        if _matches(value, rule.get("if", {})):
            errors.extend(_schema_errors(value, rule.get("then", {}), path))
    return errors

def _parse_ts(value):
    if not isinstance(value, str): return None
    try: return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError: return None

def _business_errors(record, kind):
    errors = []
    # Missing/mistyped fields are schema errors; never crash on them here.
    if kind=="boundary" and not isinstance(record.get("zone"), str):
        return errors
    if kind=="decision" and any(not isinstance(record.get(k), dict) for k in ("authority","disposition","implementation","verification")):
        return errors
    if kind == "boundary":
        zone = record.get("zone")
        if zone == "autonomous":
            if record.get("approver_role") is not None:
                errors.append("autonomous zone must not name an automatic approver; human stop roles remain mandatory")
            if record.get("confidence_threshold") is None:
                errors.append("autonomous zone requires a confidence threshold")
        else:
            if not record.get("approver_role"):
                errors.append(f"{zone} zone requires one named human approver_role")
            if record.get("confidence_threshold") is not None:
                errors.append(f"{zone} zone must not use a confidence threshold as an authorization substitute")
        start, end = _parse_ts(record.get("effective_from")), _parse_ts(record.get("expires_at"))
        if end and start and end <= start:
            errors.append("expires_at must be later than effective_from")
    else:
        auth, disp, impl, ver = (record[x] for x in ("authority","disposition","implementation","verification"))
        # A failed Authority gate is a valid record. It must not be represented as approved execution.
        if not auth.get("allowed") and disp.get("value") in ("accept","modify"):
            errors.append("authority.allowed is false: disposition cannot accept or modify this recommendation")
        if auth.get("safety_relevant") and auth.get("execution_mode") == "autonomous_recommendation":
            errors.append("safety-relevant decisions cannot use autonomous execution; require human approval or block")
        if disp.get("value") in ("accept","modify"):
            if not disp.get("deciding_role") or not disp.get("reason") or not disp.get("decided_at") or not disp.get("decided_action"):
                errors.append("accepted/modified disposition requires human role, reason, decided_at, and decided_action")
        if disp.get("value") in ("reject","defer","escalated") and not disp.get("deciding_role"):
            errors.append("reject/defer/escalated disposition requires a named human deciding_role")
        created = _parse_ts(record.get("created_at"))
        checked = _parse_ts(auth.get("checked_at"))
        deadline, decided, escalated = map(_parse_ts, (disp.get("approval_deadline"), disp.get("decided_at"), disp.get("escalated_at")))
        implemented = _parse_ts(impl.get("implemented_at"))
        verified = _parse_ts(ver.get("verified_at"))
        if created and checked and checked < created:
            errors.append("authority.checked_at cannot precede created_at")
        if created and deadline and deadline < created:
            errors.append("disposition.approval_deadline cannot precede created_at")
        if decided and deadline and decided > deadline and not escalated:
            errors.append("disposition occurred after approval_deadline without escalated_at evidence")
        if decided and created and decided < created:
            errors.append("disposition.decided_at cannot precede created_at")
        if implemented and decided and implemented < decided:
            errors.append("implementation.implemented_at cannot precede disposition.decided_at")
        if verified and implemented and verified < implemented:
            errors.append("verification.verified_at cannot precede implementation.implemented_at")
        if escalated and created and escalated < created:
            errors.append("disposition.escalated_at cannot precede created_at")
        if escalated and not disp.get("escalation_target_role"):
            errors.append("escalated record requires escalation_target_role")
        if impl.get("status") in ("completed", "deviation"):
            if not impl.get("action_taken") or not impl.get("implementing_role") or not impl.get("implemented_at"):
                errors.append("completed/deviating implementation requires action_taken, implementing_role, and implemented_at")
            if disp.get("value") not in ("accept","modify"):
                errors.append("implementation cannot be completed without an accepted or modified disposition")
            if impl.get("action_taken") != disp.get("decided_action") and not impl.get("deviation"):
                errors.append("action_taken differs from decided_action; record the deviation explicitly")
        if impl.get("status") == "deviation" and not impl.get("deviation"):
            errors.append("implementation status deviation requires a deviation description")
        if ver.get("status") in ("pass","fail","reopened"):
            if not ver.get("observed_outcome") or not ver.get("verifier_role") or not ver.get("verified_at"):
                errors.append("verification result requires observed_outcome, verifier_role, and verified_at")
        if ver.get("status") == "fail" and not ver.get("corrective_action"):
            errors.append("failed verification requires corrective_action or an explicit next step")
        if ver.get("status") == "reopened" and ver.get("closed"):
            errors.append("reopened verification cannot be marked closed")
        if ver.get("closed") and (ver.get("status") != "pass" or impl.get("status") != "completed"):
            errors.append("record can close only after completed implementation and passed verification")
        # v0.1.2 (local, unreleased): critique-driven rules.
        if record.get("record_kind") == "synthetic" and not record.get("synthetic_notice"):
            errors.append("synthetic record requires synthetic_notice")
        if record.get("record_kind") == "real" and record.get("synthetic_notice"):
            errors.append("real record must not carry a synthetic_notice")
        rec = record.get("recommendation") or {}
        original = rec.get("original_action")
        if disp.get("value") == "modify" and original and disp.get("decided_action") == original:
            errors.append("modify disposition must differ from recommendation.original_action; use accept if unchanged")
        if disp.get("value") == "accept" and original and disp.get("decided_action") not in (None, original):
            errors.append("accept disposition decided_action differs from recommendation.original_action; record it as modify")
        if disp.get("value") in ("reject","defer","escalated"):
            if not disp.get("reason") or not disp.get("decided_at"):
                errors.append("reject/defer/escalated disposition requires reason and decided_at")
        roles = [("deciding_role", disp.get("deciding_role")),
                 ("implementing_role", impl.get("implementing_role")),
                 ("verifier_role", ver.get("verifier_role"))]
        present = [(n, r) for n, r in roles if r]
        for i in range(len(present)):
            for j in range(i+1, len(present)):
                if present[i][1] == present[j][1]:
                    errors.append(f"separation of duties: {present[i][0]} and {present[j][0]} must be different roles")
        stop = record.get("stop") or {}
        if stop.get("used") and (not stop.get("role") or not stop.get("at") or not stop.get("reason")):
            errors.append("stop.used requires stop role, at, and reason")
        if ver.get("status") == "pass":
            if not ver.get("evidence_refs"):
                errors.append("passed verification requires verification.evidence_refs")
            exp, obs, tol = ver.get("expected_value"), ver.get("observed_value"), ver.get("tolerance")
            if exp is not None and obs is not None:
                if tol is None:
                    errors.append("numeric verification requires tolerance")
                elif abs(obs - exp) > tol:
                    errors.append(f"verification cannot pass: observed_value {obs} differs from expected_value {exp} by more than tolerance {tol}")
    return errors

def validate(path):
    try:
        record = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"not valid JSON: {exc}"]
    if not isinstance(record, dict):
        return ["record root must be a JSON object"]
    if "zone" in record:
        kind = "boundary"
    elif "authority" in record:
        kind = "decision"
    else:
        return ["unrecognised record: expected zone (boundary) or authority (decision)"]
    try:
        schema = json.loads(SCHEMAS[kind].read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"could not load {kind} schema: {exc}"]
    return _schema_errors(record, schema) + _business_errors(record, kind)

def cross_record_errors(paths):
    """When boundary and decision files are validated together, the decision
    must cite a boundary that actually covers its site scope and type."""
    boundaries, decisions = {}, []
    for path in paths:
        try:
            record = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(record, dict):
            continue
        if "zone" in record and record.get("boundary_id"):
            boundaries[record.get("boundary_id")] = (path, record)
        elif "authority" in record:
            decisions.append((path, record))
    errors = []
    for path, record in decisions:
        auth = record.get("authority") or {}
        cited = boundaries.get(auth.get("boundary_id"))
        if cited is None:
            if boundaries:
                errors.append(f"{path}: cited boundary {auth.get('boundary_id')!r} not among supplied boundary records")
            continue
        _, boundary = cited
        if boundary.get("boundary_version") != auth.get("boundary_version"):
            errors.append(f"{path}: boundary_version {auth.get('boundary_version')} does not match cited boundary version {boundary.get('boundary_version')}")
        if boundary.get("site_scope") != record.get("site_scope"):
            errors.append(f"{path}: site_scope {record.get('site_scope')!r} is outside cited boundary scope {boundary.get('site_scope')!r}")
        if boundary.get("decision_type") != record.get("decision_type"):
            errors.append(f"{path}: decision_type {record.get('decision_type')!r} does not match cited boundary decision_type {boundary.get('decision_type')!r}")
    return errors

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    failed = 0
    for error in cross_record_errors(sys.argv[1:]):
        failed += 1
        print(f"cross-record: INVALID\n  - {error}")
    for filename in sys.argv[1:]:
        errors = validate(filename)
        if errors:
            failed += 1
            print(f"{filename}: INVALID")
            for error in errors: print(f"  - {error}")
        else:
            print(f"{filename}: STRUCTURALLY VALID; governance rules satisfied for recorded state")
    sys.exit(1 if failed else 0)
