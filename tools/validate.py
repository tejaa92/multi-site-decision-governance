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
    if kind == "boundary":
        zone = record["zone"]
        if zone == "autonomous":
            if record["approver_role"] is not None:
                errors.append("autonomous zone must not name an automatic approver; human stop roles remain mandatory")
            if record["confidence_threshold"] is None:
                errors.append("autonomous zone requires a confidence threshold")
        else:
            if not record["approver_role"]:
                errors.append(f"{zone} zone requires one named human approver_role")
            if record["confidence_threshold"] is not None:
                errors.append(f"{zone} zone must not use a confidence threshold as an authorization substitute")
        start, end = _parse_ts(record["effective_from"]), _parse_ts(record["expires_at"])
        if end and start and end <= start:
            errors.append("expires_at must be later than effective_from")
    else:
        auth, disp, impl, ver = (record[x] for x in ("authority","disposition","implementation","verification"))
        # A failed Authority gate is a valid record. It must not be represented as approved execution.
        if not auth["allowed"] and disp["value"] in ("accept","modify"):
            errors.append("authority.allowed is false: disposition cannot accept or modify this recommendation")
        if auth["safety_relevant"] and auth["execution_mode"] == "autonomous_recommendation":
            errors.append("safety-relevant decisions cannot use autonomous execution; require human approval or block")
        if disp["value"] in ("accept","modify"):
            if not disp["deciding_role"] or not disp["reason"] or not disp["decided_at"] or not disp["decided_action"]:
                errors.append("accepted/modified disposition requires human role, reason, decided_at, and decided_action")
        if disp["value"] in ("reject","defer","escalated") and not disp["deciding_role"]:
            errors.append("reject/defer/escalated disposition requires a named human deciding_role")
        created = _parse_ts(record["created_at"])
        checked = _parse_ts(auth["checked_at"])
        deadline, decided, escalated = map(_parse_ts, (disp["approval_deadline"], disp["decided_at"], disp["escalated_at"]))
        implemented = _parse_ts(impl["implemented_at"])
        verified = _parse_ts(ver["verified_at"])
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
        if escalated and not disp["escalation_target_role"]:
            errors.append("escalated record requires escalation_target_role")
        if impl["status"] in ("completed", "deviation"):
            if not impl["action_taken"] or not impl["implementing_role"] or not impl["implemented_at"]:
                errors.append("completed/deviating implementation requires action_taken, implementing_role, and implemented_at")
            if disp["value"] not in ("accept","modify"):
                errors.append("implementation cannot be completed without an accepted or modified disposition")
            if impl["action_taken"] != disp["decided_action"] and not impl["deviation"]:
                errors.append("action_taken differs from decided_action; record the deviation explicitly")
        if impl["status"] == "deviation" and not impl["deviation"]:
            errors.append("implementation status deviation requires a deviation description")
        if ver["status"] in ("pass","fail","reopened"):
            if not ver["observed_outcome"] or not ver["verifier_role"] or not ver["verified_at"]:
                errors.append("verification result requires observed_outcome, verifier_role, and verified_at")
        if ver["status"] == "fail" and not ver["corrective_action"]:
            errors.append("failed verification requires corrective_action or an explicit next step")
        if ver["status"] == "reopened" and ver["closed"]:
            errors.append("reopened verification cannot be marked closed")
        if ver["closed"] and (ver["status"] != "pass" or impl["status"] != "completed"):
            errors.append("record can close only after completed implementation and passed verification")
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

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    failed = 0
    for filename in sys.argv[1:]:
        errors = validate(filename)
        if errors:
            failed += 1
            print(f"{filename}: INVALID")
            for error in errors: print(f"  - {error}")
        else:
            print(f"{filename}: STRUCTURALLY VALID; governance rules satisfied for recorded state")
    sys.exit(1 if failed else 0)
