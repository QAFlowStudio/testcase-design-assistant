#!/usr/bin/env python3
"""Tests for the v1.11 cross-task artifact passing edge validator."""
from artifact_passing_contract import validate_artifacts_passing

RUN="550e8400-e29b-41d4-a716-446655440000"
FP="sha256:"+"a"*64
def edge():
    return {"from_task":"requirement_review","from_stage":"semantic_review","to_task":"new_design","to_stage":"requirement_perception",
      "artifact_key":"requirement_review","consume_as":"open_questions","artifact_version":1,
      "producer_task_id":"task-1","producer_run_id":RUN,"content_fingerprint":FP,"source_version":"REQ-v1",
      "source_manifest":[{"source_key":"sources","source_kind":"external_source","source_version":"REQ-v1","source_fingerprint":FP}],
      "rule_fingerprint":FP,"invalidation":["on_source_change","on_rule_change","on_fingerprint_mismatch"],
      "consume_check":["verify_contract_version","resolve_ref_key","verify_artifact_version","verify_rule_fingerprint","verify_fingerprint","verify_source_version"]}
def main():
    routing={"run_id":RUN,"task_sequence":["requirement_review","new_design"],"artifacts_passing":[edge()]}
    assert validate_artifacts_passing(routing)==[]
    bad={"run_id":RUN,"task_sequence":["requirement_review","new_design"],"artifacts_passing":[edge()]}
    bad["artifacts_passing"][0]["from_stage"]="3R"
    assert any("unsupported task/stage edge" in e for e in validate_artifacts_passing(bad))
    bad={"run_id":RUN,"task_sequence":["requirement_review","new_design"],"artifacts_passing":[edge()]}
    bad["artifacts_passing"][0]["consume_check"].reverse()
    assert any("consume_check" in e for e in validate_artifacts_passing(bad))
    assert any("requires routing.artifacts_passing" in e for e in validate_artifacts_passing({"task_sequence":["requirement_review","revision"]}))
    print("artifact passing contract selftest: PASS")
if __name__=="__main__": main()

# rule_id: ARTIFACT_PASSING_INTEGRITY
