#!/usr/bin/env python3
import json,tempfile,unittest
from pathlib import Path
from progress_contract import validate_progress
from validation_contract import seal
from template_profile import create_snapshot, default_profile
class ProgressTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); (self.root/"work").mkdir(); (self.root/"work"/"sources").mkdir()
  self.cases={"schema_version":1,"requirements":[{"需求编号":"REQ-1"}],"tmps":[{"要点编号":"TMP-1","关联需求":["REQ-1"]}],"cases":[{"用例编号":"TC-1","_testpoints":["TMP-1"]}],"open_questions":[]}
  self.intake={"contract_version":1,"decision":"PASS","sources":[{"name":"需求.md"}],"source_check":{"status":"PASS","unreadable_sections":[]},"baseline":{"scope":["REQ-1"],"excluded_scope":[]},"perception":{"business_objects":[],"actors":[],"flows":[],"rules":[],"states":[],"dependencies":[],"changes":[]},"testability":[{"requirement_id":"REQ-1","status":"TESTABLE","preconditions":"KNOWN","inputs_and_actions":"KNOWN","expected_outcome":"KNOWN","observable_evidence":"KNOWN","blocked_reason":None}],"blocked_scopes":[],"open_questions":[]}
  for name,data in (("cases",self.cases),("intake_report",self.intake)): (self.root/"work"/(name+".json")).write_text(json.dumps(data),encoding="utf-8")
  self.progress={"contract_version":1,"task_id":"test","status":"ANALYSIS_READY","last_valid_checkpoint":"SOURCE_READY","artifacts":{"cases":"work/cases.json","intake_report":"work/intake_report.json","sources":"work/sources"},"blocked_items":[],"completed_gates":["source_read","intake_pass","requirement_perception","business_testability","requirements_and_tmp"]}
 def tearDown(self): self.tmp.cleanup()
 def test_valid_analysis_checkpoint(self): self.assertEqual(validate_progress(self.progress,self.root),[])
 def test_template_profile_contract_requires_valid_snapshot(self):
  snapshot=create_snapshot(default_profile())
  (self.root/"work"/"template_snapshot.json").write_text(json.dumps(snapshot,ensure_ascii=False),encoding="utf-8")
  d=dict(self.progress,template_profile_contract=1,artifacts={**self.progress["artifacts"],"template_snapshot":"work/template_snapshot.json"})
  self.assertEqual(validate_progress(d,self.root),[])
  d["artifacts"]=dict(self.progress["artifacts"])
  self.assertTrue(any("template_snapshot" in e for e in validate_progress(d,self.root)))
  d["artifacts"]={**self.progress["artifacts"],"template_snapshot":"work/template_snapshot.json"}
  snapshot["content_fingerprint"]="sha256:"+"0"*64
  (self.root/"work"/"template_snapshot.json").write_text(json.dumps(snapshot,ensure_ascii=False),encoding="utf-8")
  self.assertTrue(any("stale" in e for e in validate_progress(d,self.root)))
 def test_missing_gate_fails(self): self.assertTrue(any("requires completed_gates" in x for x in validate_progress(dict(self.progress,completed_gates=["source_read"]),self.root)))
 def test_missing_intake_fails(self): self.assertTrue(any("intake_report" in x for x in validate_progress(dict(self.progress,artifacts={"cases":"work/cases.json","sources":"work/sources"}),self.root)))
 def test_empty_cases_fail(self):
  self.cases["requirements"]=[]; (self.root/"work/cases.json").write_text(json.dumps(self.cases),encoding="utf-8")
  self.assertTrue(any("requirements" in x for x in validate_progress(self.progress,self.root)))
 def test_validated_requires_success_summary(self):
  d=dict(self.progress,status="VALIDATED",last_valid_checkpoint="DESIGN_READY",completed_gates=self.progress["completed_gates"]+["case_design","coverage_traceability","structural_validation","semantic_review"])
  d["artifacts"]={**self.progress["artifacts"],"validation_summary":"work/validation.json"}; (self.root/"work/validation.json").write_text('{"ok":false}',encoding="utf-8")
  self.assertTrue(any("validation_summary.ok" in x for x in validate_progress(d,self.root)))
 def test_validated_checkpoint_rejects_stale_snapshot(self):
  cases=dict(self.cases)
  cases["meta"]={"semantic_review":{"status":"passed","evidence":["REQ-1 -> TC-1"]}}
  sealed=seal(cases)
  (self.root/"work"/"cases.json").write_text(json.dumps(sealed),encoding="utf-8")
  (self.root/"work"/"validation.json").write_text('{"ok":true}',encoding="utf-8")
  d=dict(self.progress,status="VALIDATED",last_valid_checkpoint="DESIGN_READY",
         completed_gates=self.progress["completed_gates"]+["case_design","coverage_traceability","structural_validation","semantic_review"],
         artifacts={**self.progress["artifacts"],"validation_summary":"work/validation.json"})
  self.assertEqual(validate_progress(d,self.root),[])
  sealed["cases"][0]["测试步骤"]=[{"step":"修改","expected":"变更"}]
  (self.root/"work"/"cases.json").write_text(json.dumps(sealed),encoding="utf-8")
  self.assertTrue(any("validation_snapshot_stale" in x for x in validate_progress(d,self.root)))
 def test_stale_status_cannot_skip_checkpoint(self): self.assertTrue(any("one stage ahead" in x for x in validate_progress(dict(self.progress,status="VALIDATED"),self.root)))
 def test_path_traversal_rejected(self): self.assertTrue(any("inside task root" in x for x in validate_progress(dict(self.progress,artifacts={"cases":"../outside"}),self.root)))
 def test_blocked_requires_reason_and_resume(self):
  d=dict(self.progress,status="BLOCKED",resume_status="ANALYSIS_READY",blocked_items=[{"scope":"REQ-2","reason":"missing rule"}]); self.assertEqual(validate_progress(d,self.root),[])
  d["blocked_items"]=[]; self.assertTrue(any("blocked_items" in x for x in validate_progress(d,self.root)))
 def test_duplicate_gates_rejected(self): self.assertTrue(any("duplicates" in x for x in validate_progress(dict(self.progress,completed_gates=["source_read","source_read"]),self.root)))
 def test_boolean_version_rejected(self): self.assertTrue(any("contract_version" in x for x in validate_progress(dict(self.progress,contract_version=True),self.root)))
 def test_malformed_status_never_raises(self):
  self.assertTrue(validate_progress(dict(self.progress,status=[]),self.root))
  d=dict(self.progress,status="BLOCKED",resume_status=[],blocked_items=[]); self.assertTrue(validate_progress(d,self.root))
 def fast_routing(self):
  return {"contract_version":1,"task_type":"new_design","task_sequence":["new_design"],"assessment":{"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high","signals":["single module"]},"route":{"base_mode":"fast","risk_overlay":"none","rationale":["small"]},"execution_plan":{"requirement_perception":"compact","business_testability":"required","req_tmp_analysis":"compact","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"},"constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},"escalation_triggers":["source_conflict"],"history":[],"usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}
 def write_intake(self,data): (self.root/"work"/"intake_report.json").write_text(json.dumps(data),encoding="utf-8")
 def test_design_task_requires_routing(self):
  self.assertTrue(any("requires routing" in x for x in validate_progress(dict(self.progress,task_type="new_design"),self.root)))
 def test_design_task_with_routing_passes(self):
  self.write_intake(dict(self.intake,routing=self.fast_routing()))
  self.assertEqual(validate_progress(dict(self.progress,task_type="new_design"),self.root),[])
 def test_non_design_task_without_routing_passes(self):
  self.assertEqual(validate_progress(dict(self.progress,task_type="review"),self.root),[])
 def test_progress_task_type_must_match_routing(self):
  self.write_intake(dict(self.intake,routing=self.fast_routing()))
  self.assertTrue(any("must match intake_report routing" in x for x in validate_progress(dict(self.progress,task_type="revision"),self.root)))
 def test_unknown_task_type_rejected(self):
  self.assertTrue(any("task_type must be one of" in x for x in validate_progress(dict(self.progress,task_type="bogus"),self.root)))
 def test_require_routing_flag_forces_routing(self):
  self.assertTrue(any("requires routing" in x for x in validate_progress(self.progress,self.root,require_routing=True)))
if __name__=="__main__": unittest.main(verbosity=2)

# rule_id: PROGRESS_TEST
