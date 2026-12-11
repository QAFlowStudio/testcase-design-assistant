#!/usr/bin/env python3
"""Regression tests for CAP-06 rule-map generation and evidence-derived status."""
from __future__ import annotations
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from generate_rule_map import build, CATALOG, OUTPUT


def main():
    catalog=json.loads(CATALOG.read_text(encoding="utf-8"))
    manifest,errors=build(catalog)
    assert not errors, errors
    assert manifest and len(manifest["rules"])==11
    statuses={item["rule_id"]:item["status"] for item in manifest["rules"]}
    assert statuses=={
        "ARTIFACT_PASSING_INTEGRITY":"tested",
        "EVAL_RELEASE_GATE":"scenario_mapped",
        "PROGRESS_STATE_RECONCILIATION":"scenario_mapped",
        "REVISION_IMPACT_ISOLATION":"scenario_mapped",
        "ROUTING_TASK_CLASSIFICATION":"scenario_mapped",
        "TEMPLATE_PROFILE_SCHEMA":"scenario_mapped",
        "VALIDATION_FRESHNESS":"scenario_mapped",
        "CUSTOMER_TEMPLATE_ADAPTER":"scenario_mapped",
        "LOCAL_ONLINE_EXPORT_PARITY":"scenario_mapped",
        "TEMPLATE_ROW_RULES_EXECUTION":"scenario_mapped",
        "TEMPLATE_SNAPSHOT_INTEGRITY":"scenario_mapped",
    }, statuses

    broken=copy.deepcopy(catalog)
    broken["rules"][0]["implementation_refs"]=["scripts/not-real.py#ARTIFACT_PASSING_INTEGRITY"]
    _,errors=build(broken)
    assert any("reference target does not exist" in error for error in errors), errors

    broken=copy.deepcopy(catalog)
    broken["rules"][0]["eval_refs"]=["evals/scenarios.json#EVAL-99"]
    _,errors=build(broken)
    assert any("stable anchor not found" in error for error in errors), errors

    broken=copy.deepcopy(catalog)
    broken["rules"][0]["test_refs"]=[]
    reduced,errors=build(broken)
    assert not errors, errors
    item=next(x for x in reduced["rules"] if x["rule_id"]=="ARTIFACT_PASSING_INTEGRITY")
    assert item["status"]=="implemented", item
    print("CAP-06 rule map selftest: PASS")


if __name__=="__main__":
    main()
