#!/usr/bin/env python3
"""Regression tests for adaptive routing embedded in intake_report.json."""
import unittest
from intake_contract import validate_routing, validate_intake

def sample():
    return {
        "contract_version":1,"task_type":"new_design","task_sequence":["new_design"],
        "assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":["single module"]},
        "route":{"base_mode":"fast","risk_overlay":"none","risk_scopes":[],"rationale":["clear low-risk scope"]},
        "execution_plan":{"requirement_perception":"compact","business_testability":"required","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"},
        "constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},
        "escalation_triggers":["source_conflict","high_risk_behavior_found"],
        "history":[],
        "usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}
    }

class RoutingTests(unittest.TestCase):
    def test_valid_fast_route(self): self.assertEqual(validate_routing(sample()),[])
    def test_large_scope_alone_can_use_standard(self):
        r=sample(); r["assessment"]["scope"]="large"; r["route"]["base_mode"]="standard"
        self.assertEqual(validate_routing(r),[])
    def test_fast_requires_all_safe_signals(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["risk_overlay"]="risk_enhanced"
        self.assertTrue(any("fast route" in x for x in validate_routing(r)))
    def test_high_risk_requires_overlay(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["base_mode"]="standard"
        self.assertTrue(any("high or unknown risk requires" in x for x in validate_routing(r)))
    def test_quality_gates_cannot_be_skipped(self):
        r=sample(); r["execution_plan"]["coverage_check"]="skipped"
        self.assertTrue(any("coverage_check" in x for x in validate_routing(r)))
    def test_unknown_input_cannot_use_fast(self):
        r=sample(); r["assessment"]["input_quality"]="unknown"
        self.assertTrue(any("fast route" in x for x in validate_routing(r)))
    def test_negative_usage_rejected(self):
        r=sample(); r["usage"]["input_tokens"]=-1
        self.assertTrue(any("non-negative" in x for x in validate_routing(r)))
    def test_high_complexity_requires_deep(self):
        r=sample(); r["assessment"]["complexity"]="high"
        self.assertTrue(any("high complexity or explicit deep trigger requires deep mode" in x for x in validate_routing(r)))
    def test_critical_conflict_blocks_fast(self):
        r=sample(); r["assessment"]["signals"]=["source_conflict"]
        self.assertTrue(any("prohibited by unresolved" in x for x in validate_routing(r)))
    def test_risk_overlay_requires_deep_risk_review(self):
        r=sample(); r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=["REQ-1"]
        self.assertTrue(any("risk_analysis" in x for x in validate_routing(r)))
    def test_unknown_risk_requires_scoped_overlay(self):
        r=sample(); r["assessment"]["risk"]="unknown"; r["route"]["base_mode"]="standard"; r["route"]["risk_overlay"]="risk_enhanced"
        r["route"]["risk_scopes"]=["REQ-1"]; r["execution_plan"]["risk_analysis"]="required"
        r["execution_plan"]["semantic_review"]="deep"
        self.assertEqual(validate_routing(r),[])
    def test_fast_cannot_combine_with_risk_overlay(self):
        r=sample(); r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=["REQ-1"]
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        self.assertTrue(any("fast mode cannot" in x for x in validate_routing(r)))
    def test_risk_overlay_requires_scope(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["risk_overlay"]="risk_enhanced"
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        self.assertTrue(any("risk_scopes" in x for x in validate_routing(r)))
    def test_unknown_risk_cannot_use_none(self):
        r=sample(); r["assessment"]["risk"]="unknown"
        self.assertTrue(any("high or unknown risk requires" in x for x in validate_routing(r)))
    def test_explicit_interacting_rules_require_deep(self):
        r=sample(); r["assessment"]["signals"]=["interacting_state_rules"]
        self.assertTrue(any("deep trigger" in x for x in validate_routing(r)))
    def test_composite_review_revision_sequence(self):
        r=sample(); r["task_type"]="revision"; r["task_sequence"]=["review","revision"]
        self.assertEqual(validate_routing(r),[])
    def test_export_only_has_no_design_mode(self):
        r=sample(); r["task_type"]="export_only"; r["task_sequence"]=["export_only"]
        r["route"]["base_mode"]="not_applicable"
        r["execution_plan"]["business_testability"]="skipped"; r["execution_plan"]["functional_cases"]="skipped"
        r["execution_plan"]["requirement_perception"]="skipped"; r["execution_plan"]["req_tmp_analysis"]="skipped"
        self.assertEqual(validate_routing(r),[])
    def test_task_type_must_be_in_sequence(self):
        r=sample(); r["task_sequence"]=["review"]
        self.assertTrue(any("must be included in task_sequence" in x for x in validate_routing(r)))
    def test_overlay_history_requires_evidence_reason(self):
        r=sample(); r["history"]=[{"from_mode":"standard","to_mode":"standard","reason":"risk evidence changed","affected_scopes":["REQ-1"],"recomputed_stages":["risk_analysis"],"from_overlay":"risk_enhanced","to_overlay":"none"}]
        self.assertTrue(any("overlay transition requires" in x for x in validate_routing(r)))
    def test_missing_history_is_rejected(self):
        r=sample(); r.pop("history",None)
        self.assertTrue(any("history is required" in x for x in validate_routing(r)))
    def test_deep_mode_requires_deep_analysis_stages(self):
        r=sample(); r["route"]["base_mode"]="deep"
        r["execution_plan"]["semantic_review"]="deep"
        self.assertTrue(any("requirement_perception=required" in x for x in validate_routing(r)))
        self.assertTrue(any("req_tmp_analysis=required" in x for x in validate_routing(r)))
    def test_standard_mode_cannot_skip_analysis(self):
        r=sample(); r["route"]["base_mode"]="standard"
        r["execution_plan"]["requirement_perception"]="skipped"
        self.assertTrue(any("standard mode cannot skip" in x for x in validate_routing(r)))
    def test_routing_history_shape(self):
        r=sample(); r["history"]=[{"from_mode":"fast","to_mode":"deep","reason":"发现跨模块依赖","affected_scopes":["REQ-2"],"recomputed_stages":["TMP","cases","coverage"]}]
        self.assertEqual(validate_routing(r),[])
    def test_malformed_routing_history_rejected(self):
        r=sample(); r["history"]=[{"from_mode":"fast"}]
        self.assertTrue(validate_routing(r))

    def test_unhashable_enum_values_return_validation_errors(self):
        r=sample(); r["assessment"]["scope"]=[]
        r["assessment"]["signals"]=[{"unexpected":"object"}]
        self.assertTrue(validate_routing(r))
    def test_unhashable_task_type_returns_validation_error(self):
        r=sample(); r["task_type"]=[]
        self.assertTrue(validate_routing(r))
    def test_unhashable_risk_returns_validation_error(self):
        r=sample(); r["assessment"]["risk"]=[]
        self.assertTrue(validate_routing(r))

if __name__=="__main__": unittest.main(verbosity=2)
