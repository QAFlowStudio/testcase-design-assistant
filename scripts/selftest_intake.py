#!/usr/bin/env python3
import unittest
from intake_contract import validate_intake, validate_routing
class IntakeTests(unittest.TestCase):
 def setUp(self):
  self.report={"contract_version":1,"decision":"PASS","sources":[{"name":"req.md"}],"source_check":{"status":"PASS","unreadable_sections":[]},"baseline":{"scope":["REQ-1"],"excluded_scope":[]},"perception":{"business_objects":[],"actors":[],"flows":[],"rules":[],"states":[],"dependencies":[],"changes":[]},"testability":[{"requirement_id":"REQ-1","status":"TESTABLE","preconditions":"KNOWN","inputs_and_actions":"KNOWN","expected_outcome":"KNOWN","observable_evidence":"KNOWN","blocked_reason":None}],"blocked_scopes":[],"open_questions":[]}
  self.cases={"requirements":[{"需求编号":"REQ-1"},{"需求编号":"REQ-2"}],"tmps":[{"要点编号":"TMP-1","关联需求":["REQ-1"]}],"cases":[{"用例编号":"TC-1","_testpoints":["TMP-1"]}]}
 def test_valid_report(self): self.assertEqual(validate_intake(self.report,self.cases),[])
 def test_partial_pass_requires_blocked_scope_and_progress(self):
  d=dict(self.report,decision="PARTIAL_PASS"); self.assertTrue(validate_intake(d))
  d["blocked_scopes"]=[{"scope_id":"REQ-2","reason":"缺少规则","status":"BLOCKED"}]; self.assertEqual(validate_intake(d,self.cases),[])
 def test_blocked_requirement_cannot_be_used_by_tmp(self):
  d=dict(self.report,decision="PARTIAL_PASS",blocked_scopes=[{"scope_id":"REQ-1","reason":"规则冲突","status":"BLOCKED"}])
  self.assertTrue(any("blocked requirement" in x for x in validate_intake(d,self.cases)))
 def test_unknown_requirement_is_rejected(self):
  d=dict(self.report,testability=[dict(self.report["testability"][0],requirement_id="REQ-X")]); self.assertTrue(any("unknown requirement" in x for x in validate_intake(d,self.cases)))
 def test_not_testable_requires_reason(self):
  d=dict(self.report,testability=[dict(self.report["testability"][0],status="NOT_TESTABLE",blocked_reason="")]); self.assertTrue(any("blocked_reason" in x for x in validate_intake(d)))
 def test_new_design_requires_routing_when_requested(self):
  self.assertTrue(any("requires routing" in x for x in validate_intake(self.report,require_routing=True)))
  route={"contract_version":1,"task_type":"new_design","assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":[]},"route":{"base_mode":"fast","risk_overlay":"none","rationale":["small low-risk request"]},"execution_plan":{"requirement_perception":"compact","business_testability":"required","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"},"constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},"escalation_triggers":["source_conflict"],"history":[],"usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}
  self.assertEqual(validate_intake(dict(self.report,routing=route),require_routing=True),[])
 def test_valid_fast_routing(self):
  route={"contract_version":1,"task_type":"new_design","assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":["single module"]},"route":{"base_mode":"fast","risk_overlay":"none","rationale":["范围小且低风险"]},"execution_plan":{"requirement_perception":"compact","business_testability":"required","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"},"constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},"escalation_triggers":["source_conflict"],"history":[],"usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}
  self.assertEqual(validate_routing(route),[])
 def test_fast_route_rejects_high_risk(self):
  route={"contract_version":1,"task_type":"new_design","assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"high","confidence":"high","signals":[]},"route":{"base_mode":"fast","risk_overlay":"risk_enhanced","rationale":["小需求"]},"execution_plan":{"requirement_perception":"compact","business_testability":"required","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"required","coverage_check":"required","semantic_review":"deep"},"constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},"escalation_triggers":["high_risk_behavior_found"],"history":[],"usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}
  self.assertTrue(any("fast route" in x for x in validate_routing(route)))
 def test_routing_cannot_skip_quality_gates(self):
  route={"contract_version":1,"task_type":"new_design","assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":[]},"route":{"base_mode":"fast","risk_overlay":"none","rationale":["small"]},"execution_plan":{"requirement_perception":"compact","business_testability":"skipped","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"},"constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},"escalation_triggers":["source_conflict"],"history":[],"usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}
  self.assertTrue(any("business_testability" in x for x in validate_routing(route)))
if __name__=="__main__": unittest.main(verbosity=2)
