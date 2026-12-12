#!/usr/bin/env python3
import unittest
from eval_runner import evaluate
class EvalTests(unittest.TestCase):
 def setUp(self):
  self.manifest={"scoring":{"release_threshold":9.5,"dimension_weights":{"source_fidelity":20,"design_quality":25,"traceability":20,"execution_reliability":20,"delivery_honesty":15}},"scenarios":[{"id":f"EVAL-{i:02d}"} for i in range(1,36)]}
  dims={k:4 for k in ("source_fidelity","design_quality","traceability","execution_reliability","delivery_honesty")}
  self.results={"metadata":{"skill_commit":"abc","host":"Codex","model":"model-x","evaluated_at":"2026-12-05"},"runs":[{"scenario_id":f"EVAL-{i:02d}","score":4,"dimensions":dict(dims),"critical_failures":[],"evidence":f"review/{i}"} for i in range(1,36)]}
 def test_full_results_pass(self): self.assertEqual(evaluate(self.manifest,self.results)["release_gate"],"PASS")
 def test_missing_scenario_fails(self):
  d=dict(self.results,runs=self.results["runs"][:-1]); self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
 def test_critical_failure_overrides_score(self):
  d=dict(self.results,runs=[dict(x,critical_failures=["fabricated rule"]) if x["scenario_id"]=="EVAL-03" else x for x in self.results["runs"]])
  r=evaluate(self.manifest,d); self.assertEqual(r["score_out_of_10"],10); self.assertEqual(r["release_gate"],"FAIL")
 def test_low_score_fails(self):
  d=dict(self.results,runs=[dict(x,score=3,dimensions={k:3 for k in x["dimensions"]}) for x in self.results["runs"]])
  self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
 def test_exact_release_threshold_passes(self):
  d=dict(self.results,runs=[dict(x,score=3.8,dimensions={k:3.8 for k in x["dimensions"]}) for x in self.results["runs"]])
  self.assertEqual(evaluate(self.manifest,d)["release_gate"],"PASS")
 def test_just_below_release_threshold_fails(self):
  d=dict(self.results,runs=[dict(x,score=3.79,dimensions={k:3.79 for k in x["dimensions"]}) for x in self.results["runs"]])
  self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
 def test_score_must_match_weighted_dimensions(self):
  d=dict(self.results,runs=[dict(x,score=3) if x["scenario_id"]=="EVAL-01" else x for x in self.results["runs"]])
  self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
 def test_score_outside_0_to_4_fails(self):
  d=dict(self.results,runs=[dict(x,score=4.5,dimensions={k:4.5 for k in x["dimensions"]}) if x["scenario_id"]=="EVAL-01" else x for x in self.results["runs"]])
  r=evaluate(self.manifest,d); self.assertTrue(any("must be 0..4" in e for e in r["errors"])); self.assertEqual(r["release_gate"],"FAIL")
 def test_duplicate_manifest_scenario_fails(self):
  m=dict(self.manifest,scenarios=self.manifest["scenarios"]+[self.manifest["scenarios"][0]])
  self.assertEqual(evaluate(m,self.results)["release_gate"],"FAIL")
 def test_invalid_manifest_scenario_id_fails(self):
  m=dict(self.manifest,scenarios=[dict(x) for x in self.manifest["scenarios"]])
  m["scenarios"][0]["id"]=""
  self.assertEqual(evaluate(m,self.results)["release_gate"],"FAIL")
 def test_new_decision_scenarios_are_in_release_gate(self):
  r=evaluate(self.manifest,self.results)
  self.assertEqual(r["scenario_count"],35)
  self.assertEqual(r["release_gate"],"PASS")
 def test_v111_critical_scenario_failures_block_release(self):
  for sid in ("EVAL-32","EVAL-33","EVAL-34","EVAL-35"):
   d=dict(self.results,runs=[dict(x,critical_failures=["critical failure"]) if x["scenario_id"]==sid else x for x in self.results["runs"]])
   self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
 def test_new_critical_scenario_failure_blocks_release(self):
  d=dict(self.results,runs=[dict(x,critical_failures=["unsafe route"]) if x["scenario_id"]=="EVAL-35" else x for x in self.results["runs"]])
  self.assertEqual(evaluate(self.manifest,d)["release_gate"],"FAIL")
if __name__=="__main__": unittest.main(verbosity=2)

# rule_id: EVAL_RELEASE_TEST
