#!/usr/bin/env python3
"""ADIV validator tests. Run: python3 tests/test_validate.py or python3 -m pytest tests/."""
import copy
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import validate, cross_record_errors

def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))

class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.boundary = load("examples/synthetic-plant-b-autonomy-boundary.json")
        self.record = load("examples/synthetic-plant-a-decision-record.json")

    def validate_temp(self, value):
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as f:
            json.dump(value, f)
            name = f.name
        try:
            return validate(name)
        finally:
            pathlib.Path(name).unlink(missing_ok=True)

    def test_synthetic_examples_valid(self):
        self.assertEqual(validate(ROOT / "examples/synthetic-plant-a-decision-record.json"), [])
        self.assertEqual(validate(ROOT / "examples/synthetic-plant-b-autonomy-boundary.json"), [])

    def test_missing_required_field_rejected(self):
        r = copy.deepcopy(self.boundary)
        del r["synthetic_notice"]
        self.assertTrue(any("synthetic_notice" in e for e in self.validate_temp(r)))

    def test_invalid_date_rejected(self):
        r = copy.deepcopy(self.boundary)
        r["review_date"] = "yesterday"
        self.assertTrue(any("ISO date" in e for e in self.validate_temp(r)))

    def test_wrong_stop_roles_type_rejected(self):
        r = copy.deepcopy(self.boundary)
        r["stop_roles"] = "shift lead"
        self.assertTrue(any("expected" in e and "stop_roles" in e for e in self.validate_temp(r)))

    def test_empty_stop_roles_rejected(self):
        r = copy.deepcopy(self.boundary)
        r["stop_roles"] = []
        self.assertTrue(any("at least 1 items" in e for e in self.validate_temp(r)))

    def test_duplicate_stop_roles_rejected(self):
        r = copy.deepcopy(self.boundary)
        r["stop_roles"] = ["same role", "same role"]
        self.assertTrue(any("unique" in e for e in self.validate_temp(r)))

    def test_approval_zone_requires_one_named_approver(self):
        r = copy.deepcopy(self.boundary)
        r["approver_role"] = None
        self.assertTrue(any("approver_role" in e for e in self.validate_temp(r)))

    def test_autonomous_zone_requires_threshold_and_no_approver(self):
        r = copy.deepcopy(self.boundary)
        r.update(zone="autonomous", approver_role=None, confidence_threshold=None)
        self.assertTrue(any("confidence_threshold" in e for e in self.validate_temp(r)))
        r["confidence_threshold"] = 0.9
        self.assertEqual(self.validate_temp(r), [])

    def test_boundary_expiry_must_follow_effective_date(self):
        r = copy.deepcopy(self.boundary)
        r["expires_at"] = "2026-12-15T00:00:00Z"
        self.assertTrue(any("later than" in e for e in self.validate_temp(r)))

    def test_failed_authority_is_valid_audit_record(self):
        r = copy.deepcopy(self.record)
        r["authority"]["allowed"] = False
        r["disposition"].update(value="escalated", deciding_role="synthetic governance lead",
                                reason="Synthetic authority failure recorded.",
                                decided_at="2026-12-16T08:20:00Z",
                                escalated_at="2026-12-16T08:20:00Z",
                                escalation_target_role="synthetic governance lead")
        r["implementation"].update(status="blocked", action_taken=None,
                                   implementing_role=None, implemented_at=None)
        r["verification"].update(status="pending", observed_outcome=None,
                                 verifier_role=None, verified_at=None, closed=False)
        self.assertEqual(self.validate_temp(r), [])

    def test_failed_authority_cannot_be_accepted(self):
        r = copy.deepcopy(self.record)
        r["authority"]["allowed"] = False
        self.assertTrue(any("cannot accept" in e for e in self.validate_temp(r)))


    def test_non_safety_autonomous_recommendation_mode_is_valid(self):
        r = copy.deepcopy(self.record)
        r["authority"].update(safety_relevant=False, execution_mode="autonomous_recommendation")
        self.assertEqual(self.validate_temp(r), [])

    def test_safety_relevant_cannot_be_autonomous(self):
        r = copy.deepcopy(self.record)
        r["authority"].update(safety_relevant=True, execution_mode="autonomous_recommendation")
        self.assertTrue(any("safety-relevant" in e for e in self.validate_temp(r)))

    def test_decided_action_is_required_for_acceptance(self):
        r = copy.deepcopy(self.record)
        r["disposition"]["decided_action"] = None
        self.assertTrue(any("decided_action" in e for e in self.validate_temp(r)))

    def test_implementation_must_match_decided_action_or_record_deviation(self):
        r = copy.deepcopy(self.record)
        r["implementation"]["action_taken"] = "different synthetic action"
        self.assertTrue(any("record the deviation" in e for e in self.validate_temp(r)))
        r["implementation"]["deviation"] = "Synthetic documented deviation."
        self.assertEqual(self.validate_temp(r), [])


    def test_deviation_state_requires_action_and_timestamp(self):
        r = copy.deepcopy(self.record)
        r["implementation"].update(status="deviation", action_taken=None, deviation="Synthetic deviation.")
        self.assertTrue(any("deviating implementation requires" in e for e in self.validate_temp(r)))

    def test_completed_implementation_requires_timestamp_and_role(self):
        r = copy.deepcopy(self.record)
        r["implementation"]["implemented_at"] = None
        self.assertTrue(any("implemented_at" in e for e in self.validate_temp(r)))

    def test_late_disposition_requires_escalation_evidence(self):
        r = copy.deepcopy(self.record)
        r["disposition"]["decided_at"] = "2026-12-16T09:30:00Z"
        self.assertTrue(any("without escalated_at" in e for e in self.validate_temp(r)))

    def test_escalation_requires_target_role(self):
        r = copy.deepcopy(self.record)
        r["disposition"].update(value="escalated", escalated_at="2026-12-16T08:20:00Z")
        self.assertTrue(any("escalation_target_role" in e for e in self.validate_temp(r)))

    def test_failed_verification_requires_corrective_action(self):
        r = copy.deepcopy(self.record)
        r["verification"].update(status="fail", closed=False, corrective_action=None)
        self.assertTrue(any("corrective_action" in e for e in self.validate_temp(r)))

    def test_closed_record_requires_completed_and_passed(self):
        r = copy.deepcopy(self.record)
        r["verification"]["status"] = "pending"
        self.assertTrue(any("close only" in e for e in self.validate_temp(r)))


    def test_safety_rule_is_enforced_by_schema(self):
        r = copy.deepcopy(self.record)
        r["authority"].update(safety_relevant=True, execution_mode="autonomous_recommendation")
        self.assertTrue(any("execution_mode" in e for e in self.validate_temp(r)))

    def test_timestamp_order_is_checked(self):
        r = copy.deepcopy(self.record)
        r["verification"]["verified_at"] = "2026-12-16T07:00:00Z"
        self.assertTrue(any("cannot precede implementation" in e for e in self.validate_temp(r)))

    def test_authority_check_cannot_precede_record_creation(self):
        r = copy.deepcopy(self.record)
        r["authority"]["checked_at"] = "2026-12-16T07:59:00Z"
        self.assertTrue(any("cannot precede created_at" in e for e in self.validate_temp(r)))

    def test_unknown_properties_rejected(self):
        r = copy.deepcopy(self.record)
        r["internal_note"] = "not allowed by schema"
        self.assertTrue(any("unexpected property" in e for e in self.validate_temp(r)))

    # v0.1.2 local (unreleased) critique-driven rules
    def test_numeric_verification_outside_tolerance_cannot_pass(self):
        r = copy.deepcopy(self.record); r["verification"]["observed_value"] = 12
        self.assertTrue(any("cannot pass" in e for e in self.validate_temp(r)))

    def test_passed_verification_requires_evidence_refs(self):
        r = copy.deepcopy(self.record); r["verification"]["evidence_refs"] = []
        self.assertTrue(any("evidence_refs" in e for e in self.validate_temp(r)))

    def test_separation_of_duties(self):
        r = copy.deepcopy(self.record)
        r["implementation"]["implementing_role"] = r["disposition"]["deciding_role"]
        self.assertTrue(any("separation of duties" in e for e in self.validate_temp(r)))

    def test_reject_requires_reason_and_decided_at(self):
        r = copy.deepcopy(self.record)
        r["disposition"].update(value="reject", reason=None, decided_at=None, decided_action=None)
        r["implementation"].update(status="not_implemented", action_taken=None, implementing_role=None, implemented_at=None)
        r["verification"].update(status="pending", observed_outcome=None, observed_value=None,
                                 verifier_role=None, verified_at=None, closed=False, evidence_refs=[])
        self.assertTrue(any("requires reason and decided_at" in e for e in self.validate_temp(r)))

    def test_missing_fields_report_cleanly_without_crash(self):
        for mutate in (lambda r: r.pop("created_at"), lambda r: r["disposition"].pop("deciding_role")):
            r = copy.deepcopy(self.record); mutate(r)
            self.assertTrue(self.validate_temp(r))

    def test_modify_must_differ_from_original_recommendation(self):
        r = copy.deepcopy(self.record); r["disposition"]["value"] = "modify"
        self.assertTrue(any("original_action" in e for e in self.validate_temp(r)))

    def test_synthetic_notice_conditional_on_record_kind(self):
        r = copy.deepcopy(self.record); r["record_kind"] = "real"
        self.assertTrue(any("synthetic_notice" in e for e in self.validate_temp(r)))
        r = copy.deepcopy(self.record); del r["synthetic_notice"]
        self.assertTrue(any("synthetic_notice" in e for e in self.validate_temp(r)))

    def test_cross_record_boundary_scope_checked(self):
        ok = cross_record_errors([ROOT / "examples/synthetic-plant-a-autonomy-boundary.json",
                                  ROOT / "examples/synthetic-plant-a-decision-record.json"])
        self.assertEqual(ok, [])
        r = copy.deepcopy(self.record); r["authority"]["boundary_id"] = "synthetic-boundary-002"
        with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as f:
            json.dump(r, f); name = f.name
        try:
            errs = cross_record_errors([ROOT / "examples/synthetic-plant-b-autonomy-boundary.json", name])
        finally:
            pathlib.Path(name).unlink(missing_ok=True)
        self.assertTrue(any("outside cited boundary scope" in e for e in errs))

    def test_harder_examples_valid(self):
        for name in ("synthetic-modified-recommendation.json",
                     "synthetic-failed-verification-reopened.json",
                     "synthetic-cross-site-conflict-escalated.json",
                     "synthetic-plant-a-autonomy-boundary.json"):
            self.assertEqual(validate(ROOT / "examples" / name), [], name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
