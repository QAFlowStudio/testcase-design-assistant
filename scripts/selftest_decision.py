#!/usr/bin/env python3
"""Regression tests for executable adaptive-routing and intake contracts."""
import unittest
from intake_contract import validate_routing, validate_intake

def sample():
    return {
        "contract_version":1,"task_type":"new_design","task_sequence":["new_design"],
        "assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":["single_module"]},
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
        self.assertTrue(any("deep mode" in x for x in validate_routing(r)))
    def test_critical_conflict_blocks_fast(self):
        r=sample(); r["assessment"]["signals"]=["source_conflict"]
        self.assertTrue(any("prohibited" in x for x in validate_routing(r)))
    def test_unknown_risk_requires_scoped_overlay(self):
        r=sample(); r["assessment"]["risk"]="unknown"; r["route"]["base_mode"]="standard"; r["route"]["risk_overlay"]="risk_enhanced"
        r["route"]["risk_scopes"]=["REQ-1"]; r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        r["scope_execution"]=[{"scope_id":"REQ-1","analysis_depth":"deep","risk_analysis":"required","semantic_review":"deep"}]
        self.assertEqual(validate_routing(r),[])
    def test_fast_cannot_combine_with_risk_overlay(self):
        r=sample(); r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=["REQ-1"]
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        r["scope_execution"]=[{"scope_id":"REQ-1","analysis_depth":"deep","risk_analysis":"required","semantic_review":"deep"}]
        self.assertTrue(any("fast mode cannot" in x for x in validate_routing(r)))
    def test_risk_overlay_requires_scope_and_scope_execution(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["risk_overlay"]="risk_enhanced"
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        self.assertTrue(any("risk_scopes" in x for x in validate_routing(r)))
        r["route"]["risk_scopes"]=["REQ-1"]
        self.assertTrue(any("scope_execution" in x for x in validate_routing(r)))
    def test_unknown_risk_cannot_use_none(self):
        r=sample(); r["assessment"]["risk"]="unknown"
        self.assertTrue(any("risk_enhanced" in x for x in validate_routing(r)))
    def test_medium_risk_high_consequence_requires_overlay(self):
        r=sample(); r["assessment"]["risk"]="medium"; r["assessment"]["signals"]=["irreversible_operation"]
        self.assertTrue(any("medium risk" in x or "high-consequence" in x for x in validate_routing(r)))
    def test_medium_risk_high_consequence_with_scoped_overlay_passes(self):
        r=sample(); r["assessment"]["risk"]="medium"; r["assessment"]["signals"]=["irreversible_operation"]
        r["route"]["base_mode"]="standard"; r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=["REQ-1"]
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        r["scope_execution"]=[{"scope_id":"REQ-1","analysis_depth":"deep","risk_analysis":"required","semantic_review":"deep"}]
        self.assertEqual(validate_routing(r),[])
    def test_explicit_interacting_rules_require_deep(self):
        r=sample(); r["assessment"]["signals"]=["interacting_state_rules"]
        self.assertTrue(any("deep trigger" in x for x in validate_routing(r)))
    def test_composite_review_revision_sequence_requires_per_stage_contract(self):
        r=sample(); r["task_type"]="revision"; r["task_sequence"]=["review","revision"]
        self.assertTrue(any("stage_execution" in x for x in validate_routing(r)))
        r["stage_execution"]=[
            {"task":"review","required_stages":["coverage_check","semantic_review"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]},
            {"task":"revision","required_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"],"skipped_stages":[]}
        ]
        self.assertEqual(validate_routing(r),[])
    def test_composite_order_and_primary_type_are_enforced(self):
        r=sample(); r["task_type"]="compression"; r["task_sequence"]=["export_only","compression"]
        self.assertTrue(validate_routing(r))
    def test_export_only_has_no_design_mode(self):
        r=sample(); r["task_type"]="export_only"; r["task_sequence"]=["export_only"]
        r["route"]["base_mode"]="not_applicable"
        r["execution_plan"].update({"business_testability":"skipped","functional_cases":"skipped","requirement_perception":"skipped","req_tmp_analysis":"skipped","e2e_cases":"skipped","risk_analysis":"skipped","semantic_review":"skipped"})
        self.assertEqual(validate_routing(r),[])
        r["execution_plan"]["semantic_review"]="standard"
        self.assertTrue(any("pure export_only requires semantic_review=skipped" in x for x in validate_routing(r)))
    def test_task_type_must_be_in_sequence(self):
        r=sample(); r["task_sequence"]=["review"]
        self.assertTrue(any("included in task_sequence" in x for x in validate_routing(r)))
    def test_mode_downgrade_requires_evidence_and_recomputations(self):
        r=sample(); r["route"]["base_mode"]="standard"
        r["history"]=[{"from_mode":"deep","to_mode":"standard","reason":"scope reduced","affected_scopes":["REQ-1"],"recomputed_stages":["req_tmp_analysis","coverage_check"],"from_overlay":"none","to_overlay":"none","overlay_reason":"unchanged"}]
        self.assertTrue(any("downgrade requires evidence" in x for x in validate_routing(r)))
    def test_history_must_be_continuous_and_match_current_route(self):
        r=sample(); r["history"]=[{"from_mode":"fast","to_mode":"standard","reason":"new evidence","affected_scopes":["REQ-1"],"recomputed_stages":["req_tmp_analysis"],"from_overlay":"none","to_overlay":"none","overlay_reason":"unchanged"}]
        self.assertTrue(any("current base_mode" in x for x in validate_routing(r)))
    def test_mode_transition_cannot_omit_overlay_state(self):
        r=sample(); r["route"]["base_mode"]="standard"
        r["history"]=[{"from_mode":"fast","to_mode":"standard","reason":"new evidence","affected_scopes":["REQ-1"],"recomputed_stages":["req_tmp_analysis"]}]
        self.assertTrue(any("must explicitly record valid from_overlay" in x for x in validate_routing(r)))
    def test_overlay_shutdown_requires_evidence(self):
        r=sample(); r["route"]["base_mode"]="standard"
        r["history"]=[{"from_mode":"standard","to_mode":"standard","reason":"new control evidence","affected_scopes":["REQ-1"],"recomputed_stages":["risk_analysis"],"from_overlay":"risk_enhanced","to_overlay":"none","overlay_reason":"risk excluded"}]
        self.assertTrue(any("disabling risk reinforcement requires evidence" in x for x in validate_routing(r)))
    def test_risk_scopes_must_match_scope_execution(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["base_mode"]="standard"; r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=["REQ-1"]
        r["execution_plan"]["risk_analysis"]="required"; r["execution_plan"]["semantic_review"]="deep"
        r["scope_execution"]=[{"scope_id":"REQ-2","analysis_depth":"deep","risk_analysis":"required","semantic_review":"deep"}]
        self.assertTrue(any("scope_ids must exactly match" in x for x in validate_routing(r)))
    def test_unhashable_values_return_errors_without_crashing(self):
        r=sample(); r["assessment"]["scope"]=[]; r["assessment"]["risk"]=[]
        r["assessment"]["signals"]=[{"unexpected":"object"}]; r["route"]["base_mode"]=[]
        self.assertTrue(validate_routing(r))

class IntakeConsistencyTests(unittest.TestCase):
    def report(self):
        return {"contract_version":1,"decision":"PASS","sources":[{"name":"prd.md"}],
            "source_check":{"status":"PASS","unreadable_sections":[]},"baseline":{"scope":["REQ-1"],"excluded_scope":[]},
            "perception":{},"testability":[{"requirement_id":"REQ-1","status":"TESTABLE","preconditions":"KNOWN","inputs_and_actions":"KNOWN","expected_outcome":"KNOWN","observable_evidence":"KNOWN"}],
            "blocked_scopes":[],"open_questions":[]}
    def cases(self):
        return {"requirements":[{"需求编号":"REQ-1"}],"tmps":[],"cases":[]}
    def blocked_report(self):
        return {"contract_version":1,"decision":"BLOCKED","sources":[{"name":"prd.md"}],
            "source_check":{"status":"BLOCKED","unreadable_sections":["整份需求"]},
            "baseline":{"scope":[],"excluded_scope":[]},"perception":{},"testability":[],
            "blocked_scopes":[],"open_questions":[]}
    def test_blocked_report_may_omit_routing(self):
        self.assertEqual(validate_intake(self.blocked_report(),None,require_routing=True),[])
    def test_non_blocked_report_still_requires_routing(self):
        self.assertTrue(any("requires routing" in x for x in validate_intake(self.report(),None,require_routing=True)))
    def test_pass_requires_fully_testable_requirements(self):
        report=self.report(); report["testability"][0]["status"]="PARTIALLY_TESTABLE"
        self.assertTrue(any("PASS cannot include" in x for x in validate_intake(report,self.cases())))
    def test_testable_requires_all_evidence_dimensions_known(self):
        report=self.report(); report["testability"][0]["expected_outcome"]="UNKNOWN"
        self.assertTrue(any("TESTABLE requires" in x for x in validate_intake(report,self.cases())))
    def test_not_applicable_dimension_is_not_a_knowledge_gap(self):
        report=self.report(); report["testability"][0]["preconditions"]="NOT_APPLICABLE"
        report["testability"][0]["not_applicable_reasons"]={"preconditions":"该流程不需要前置条件"}
        self.assertEqual(validate_intake(report,self.cases()),[])
    def test_not_applicable_dimension_requires_reason(self):
        report=self.report(); report["testability"][0]["preconditions"]="NOT_APPLICABLE"
        self.assertTrue(any("not_applicable_reasons.preconditions is required" in x for x in validate_intake(report,self.cases())))
    def test_not_applicable_reason_for_known_dimension_is_rejected(self):
        report=self.report(); report["testability"][0]["not_applicable_reasons"]={"preconditions":"无"}
        self.assertTrue(any("only allowed for NOT_APPLICABLE" in x for x in validate_intake(report,self.cases())))
    def test_partially_testable_requires_an_unresolved_dimension(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        item=report["testability"][0]; item["status"]="PARTIALLY_TESTABLE"; item["preconditions"]="NOT_APPLICABLE"
        error=any("PARTIALLY_TESTABLE requires at least one UNKNOWN" in x for x in validate_intake(report,self.cases()))
        self.assertTrue(error)
    def test_partially_testable_requires_a_known_dimension(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        item=report["testability"][0]; item["status"]="PARTIALLY_TESTABLE"
        item["preconditions"]="UNKNOWN"; item["inputs_and_actions"]="CONFLICT"
        item["expected_outcome"]="NOT_APPLICABLE"; item["observable_evidence"]="NOT_APPLICABLE"
        error=any("requires at least one KNOWN dimension" in x for x in validate_intake(report,self.cases()))
        self.assertTrue(error)
    def test_not_testable_requires_an_unresolved_dimension(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        item=report["testability"][0]; item["status"]="NOT_TESTABLE"; item["blocked_reason"]="core rule missing"
        item["preconditions"]="NOT_APPLICABLE"; item["inputs_and_actions"]="NOT_APPLICABLE"
        report["blocked_scopes"]=[{"scope_id":"REQ-1","reason":"core rule missing","status":"BLOCKED"}]
        error=any("NOT_TESTABLE requires at least one UNKNOWN" in x for x in validate_intake(report,self.cases()))
        self.assertTrue(error)
    def test_blocked_scope_of_another_requirement_cannot_satisfy_not_testable(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        item=report["testability"][0]; item["status"]="NOT_TESTABLE"; item["blocked_reason"]="rule missing"
        report["blocked_scopes"]=[{"scope_id":"REQ-2","reason":"blocked elsewhere","status":"BLOCKED","dependencies":["REQ-1"]}]
        self.assertTrue(any("must have a matching blocked scope" in x for x in validate_intake(report,self.cases())))
    def test_fast_mode_cannot_skip_requirement_perception(self):
        r=sample(); r["task_type"]="tmp_only"; r["task_sequence"]=["tmp_only"]
        r["execution_plan"].update({"functional_cases":"skipped","e2e_cases":"skipped"})
        self.assertEqual(validate_routing(r),[])
        r["execution_plan"]["requirement_perception"]="skipped"
        self.assertTrue(any("fast mode may only use required or compact" in x for x in validate_routing(r)))
    def test_malformed_risk_scope_values_are_reported_not_crashed(self):
        r=sample(); r["assessment"]["risk"]="high"; r["route"]["base_mode"]="standard"
        r["route"]["risk_overlay"]="risk_enhanced"; r["route"]["risk_scopes"]=[[],{}]
        self.assertTrue(any("risk_scopes entries must be non-empty strings" in x for x in validate_routing(r)))
    def test_malformed_blocked_scope_links_are_reported(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        report["testability"][0]["status"]="NOT_TESTABLE"; report["testability"][0]["blocked_reason"]="x"
        report["testability"][0]["expected_outcome"]="UNKNOWN"
        report["blocked_scopes"]=[{"scope_id":"REQ-1","reason":"x","status":"BLOCKED","scope_type":1,"blocked_by":[[]],"dependencies":[2]}]
        errors=validate_intake(report,self.cases())
        self.assertTrue(any("blocked_by entries must be non-empty strings" in x for x in errors))
        self.assertTrue(any("dependencies entries must be non-empty strings" in x for x in errors))
        self.assertTrue(any("scope_type must be a non-empty string" in x for x in errors))
    def test_every_requirement_needs_testability_record(self):
        report=self.report(); report["testability"]=[]; report["routing"]=sample()
        self.assertTrue(any("missing testability" in x for x in validate_intake(report,self.cases(),require_routing=True)))
    def test_partial_pass_requires_blocked_and_independent_scope(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        self.assertTrue(any("PARTIAL_PASS requires blocked_scopes" in x for x in validate_intake(report,self.cases())))
    def test_blocked_source_cannot_claim_pass(self):
        report=self.report(); report["source_check"]["status"]="BLOCKED"
        self.assertTrue(any("requires task decision BLOCKED" in x for x in validate_intake(report,self.cases())))
    def test_malformed_link_values_are_reported_not_crashed(self):
        report=self.report(); cases=self.cases(); cases["tmps"]=[{"要点编号":"TMP-1","关联需求":[[]]}]
        self.assertTrue(validate_intake(report,cases))

    def test_partially_testable_requirement_can_block_only_a_subscope(self):
        report=self.report(); report["decision"]="PARTIAL_PASS"
        item=report["testability"][0]; item["status"]="PARTIALLY_TESTABLE"; item["expected_outcome"]="UNKNOWN"
        report["blocked_scopes"]=[{"scope_id":"REQ-1:edge-rule","reason":"edge rule missing","status":"BLOCKED","dependencies":["REQ-1"]}]
        self.assertEqual(validate_intake(report,self.cases()),[])
    def test_review_then_compression_is_valid_composite(self):
        r=sample(); r["task_type"]="compression"; r["task_sequence"]=["review","compression"]; r["route"]["base_mode"]="not_applicable"
        r["execution_plan"].update({"requirement_perception":"skipped","business_testability":"skipped","req_tmp_analysis":"skipped","functional_cases":"skipped","e2e_cases":"skipped","risk_analysis":"skipped"})
        r["stage_execution"]=[
            {"task":"review","required_stages":["coverage_check","semantic_review"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]},
            {"task":"compression","required_stages":["coverage_check","semantic_review"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]}
        ]
        self.assertEqual(validate_routing(r),[])
        r["execution_plan"]["semantic_review"]="skipped"
        self.assertTrue(any("review/compression requires semantic_review" in x for x in validate_routing(r)))
    def test_revision_compression_export_sequence_is_valid(self):
        r=sample(); r["task_type"]="revision"; r["task_sequence"]=["revision","compression","export_only"]
        r["stage_execution"]=[
            {"task":"revision","required_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"],"skipped_stages":[]},
            {"task":"compression","required_stages":["coverage_check","semantic_review"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]},
            {"task":"export_only","required_stages":["structural_validation","export_validation"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis","semantic_review"]}
        ]
        self.assertEqual(validate_routing(r),[])
if __name__=="__main__": unittest.main(verbosity=2)
