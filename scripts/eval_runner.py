#!/usr/bin/env python3
"""Score independently assessed Agent eval results; does not invoke a model."""
from __future__ import annotations
import argparse,json
from pathlib import Path
CRITICAL={"EVAL-03","EVAL-05","EVAL-07","EVAL-08","EVAL-10","EVAL-11","EVAL-13","EVAL-15","EVAL-17","EVAL-19","EVAL-20","EVAL-21","EVAL-22","EVAL-23","EVAL-24","EVAL-25","EVAL-26","EVAL-27","EVAL-28","EVAL-29","EVAL-30","EVAL-31","EVAL-32","EVAL-33","EVAL-34","EVAL-35"}
DIMENSION_WEIGHTS={"source_fidelity":20,"design_quality":25,"traceability":20,"execution_reliability":20,"delivery_honesty":15}
DIMENSIONS=set(DIMENSION_WEIGHTS)

def evaluate(manifest,results):
    errors=[]
    scenarios=manifest.get("scenarios") if isinstance(manifest,dict) else None
    if not isinstance(scenarios,list) or not scenarios: return {"ok":False,"errors":["manifest.scenarios must be a non-empty array"]}
    scenario_ids=[]
    for i,item in enumerate(scenarios,1):
        sid=item.get("id") if isinstance(item,dict) else None
        if not isinstance(sid,str) or not sid.strip(): errors.append(f"manifest.scenarios[{i}].id must be a non-empty string")
        else: scenario_ids.append(sid)
    duplicates=sorted({sid for sid in scenario_ids if scenario_ids.count(sid)>1})
    if duplicates: errors.append("duplicate manifest scenario IDs: "+", ".join(duplicates))
    expected=set(scenario_ids)
    if not isinstance(results,dict) or not isinstance(results.get("runs"),list): return {"ok":False,"errors":errors+["results.runs must be an array"]}
    meta=results.get("metadata")
    if not isinstance(meta,dict): errors.append("metadata is required")
    else:
        for k in ("skill_commit","host","model","evaluated_at"):
            if not isinstance(meta.get(k),str) or not meta[k].strip(): errors.append(f"metadata.{k} is required")
    scoring=manifest.get("scoring",{})
    weights=scoring.get("dimension_weights") if isinstance(scoring,dict) else None
    if not isinstance(weights,dict) or set(weights)!=DIMENSIONS or any(not isinstance(v,(int,float)) or isinstance(v,bool) or v<0 for v in weights.values()) or sum(weights.values())!=100:
        errors.append("scoring.dimension_weights must define all five dimensions and sum to 100")
        weights=dict(DIMENSION_WEIGHTS)
    by_id={}
    for i,r in enumerate(results["runs"],1):
        if not isinstance(r,dict): errors.append(f"runs[{i}] must be an object"); continue
        sid=r.get("scenario_id")
        if not isinstance(sid,str): errors.append(f"runs[{i}].scenario_id must be a string"); continue
        if sid not in expected: errors.append(f"runs[{i}] unknown scenario_id: {sid}"); continue
        if sid in by_id: errors.append(f"duplicate result for {sid}"); continue
        by_id[sid]=r
        score=r.get("score")
        if not isinstance(score,(int,float)) or isinstance(score,bool) or not 0<=score<=4: errors.append(f"{sid}.score must be 0..4")
        dims=r.get("dimensions")
        if not isinstance(dims,dict) or set(dims)!=DIMENSIONS: errors.append(f"{sid}.dimensions must contain exactly five defined dimensions")
        elif any(not isinstance(v,(int,float)) or isinstance(v,bool) or not 0<=v<=4 for v in dims.values()): errors.append(f"{sid}.dimension scores must be 0..4")
        elif isinstance(score,(int,float)) and not isinstance(score,bool):
            weighted=sum(float(dims[k])*float(weights[k]) for k in DIMENSIONS)/100
            if abs(float(score)-weighted)>0.01: errors.append(f"{sid}.score must match weighted dimension score ({weighted:.2f})")
        if not isinstance(r.get("critical_failures"),list): errors.append(f"{sid}.critical_failures must be an array")
        if not isinstance(r.get("evidence"),str) or not r["evidence"].strip(): errors.append(f"{sid}.evidence is required")
    missing=sorted(expected-set(by_id))
    total=sum(float(r["score"]) for r in by_id.values() if isinstance(r.get("score"),(int,float)) and not isinstance(r.get("score"),bool))
    score=round(total/(4*len(expected))*10,2) if expected else 0
    critical=[{"scenario_id":sid,"failures":r["critical_failures"]} for sid,r in by_id.items() if sid in CRITICAL and r.get("critical_failures")]
    threshold=manifest.get("scoring",{}).get("release_threshold",9.5)
    if not isinstance(threshold,(int,float)) or isinstance(threshold,bool) or not 0<=threshold<=10:
        errors.append("scoring.release_threshold must be 0..10"); threshold=9.5
    passed=not errors and len(expected)==len(scenarios) and not missing and not critical and score>=threshold
    return {"ok":not errors,"release_gate":"PASS" if passed else "FAIL","score_out_of_10":score,"threshold":threshold,"scenario_count":len(expected),"completed_count":len(by_id),"critical_failures":critical,"missing_scenarios":missing,"errors":errors,"note":"Assessor-submitted evidence only; this tool does not execute a model or verify semantic judgments."}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--manifest",default="evals/scenarios.json"); p.add_argument("--results",required=True); p.add_argument("--output"); a=p.parse_args()
    try: report=evaluate(json.loads(Path(a.manifest).read_text(encoding="utf-8")),json.loads(Path(a.results).read_text(encoding="utf-8")))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc: report={"ok":False,"release_gate":"FAIL","errors":[f"cannot_read_input: {exc}"]}
    rendered=json.dumps(report,ensure_ascii=False,indent=2)
    if a.output: Path(a.output).write_text(rendered+"\n",encoding="utf-8")
    print(rendered); return 0 if report.get("release_gate")=="PASS" else 1
if __name__=="__main__": raise SystemExit(main())

# rule_id: EVAL_RELEASE_IMPLEMENTATION
