#!/usr/bin/env python3
"""Generate and validate the CAP-06 five-layer rule mapping manifest."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CATALOG=ROOT/"references/capability-rule-map.catalog.json"
OUTPUT=ROOT/"references/capability-rule-map.json"
ID_RE=re.compile(r"^[A-Z][A-Z0-9_]{2,63}$")
REF_RE=re.compile(r"^([A-Za-z0-9._/-]+)#([A-Z][A-Z0-9_]{2,63}|EVAL-[0-9]{2})$")


def fail(message, errors):
    errors.append(message)


def resolve_ref(value, errors):
    if not isinstance(value,str):
        fail(f"reference must be a string: {value!r}",errors); return False
    match=REF_RE.fullmatch(value)
    if not match:
        fail(f"invalid repository reference: {value}",errors); return False
    rel, anchor=match.groups()
    if rel.startswith("/") or ".." in Path(rel).parts or "\\" in rel:
        fail(f"unsafe repository reference: {value}",errors); return False
    path=ROOT/rel
    if not path.is_file():
        fail(f"reference target does not exist: {value}",errors); return False
    try:
        content=path.read_text(encoding="utf-8")
    except (OSError,UnicodeDecodeError) as exc:
        fail(f"cannot read reference {value}: {exc}",errors); return False
    if path.suffix.lower()==".json":
        try: data=json.loads(content)
        except json.JSONDecodeError as exc:
            fail(f"invalid JSON reference target {rel}: {exc}",errors); return False
        found=any(isinstance(item,dict) and item.get("id")==anchor for item in data.get("scenarios",[])) if isinstance(data,dict) else False
    elif path.suffix.lower()==".md":
        found=bool(re.search(r"<!--\s*(?:authority_id|rule_id):\s*"+re.escape(anchor)+r"\s*-->",content))
    else:
        found=bool(re.search(r"(?m)^#\s*rule_id:\s*"+re.escape(anchor)+r"\s*$",content))
    if not found: fail(f"stable anchor not found: {value}",errors)
    return found


def marker_counts():
    authorities={}
    rule_ids={}
    pattern=re.compile(r"<!--\s*(authority_id|rule_id):\s*([A-Z][A-Z0-9_]{2,63})\s*-->|^#\s*rule_id:\s*([A-Z][A-Z0-9_]{2,63})\s*$",re.MULTILINE)
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md",".py"} or ".git" in path.parts:
            continue
        try: content=path.read_text(encoding="utf-8")
        except (OSError,UnicodeDecodeError): continue
        for match in pattern.finditer(content):
            kind,identifier,python_rule=match.groups()
            if kind=="authority_id": authorities[identifier]=authorities.get(identifier,0)+1
            else:
                identifier=identifier or python_rule
                rule_ids[identifier]=rule_ids.get(identifier,0)+1
    return authorities,rule_ids


def build(catalog):
    errors=[]
    if not isinstance(catalog,dict) or catalog.get("schema_version")!=1 or not isinstance(catalog.get("rules"),list):
        return None,["catalog must contain schema_version=1 and rules[]"]
    authority_counts,rule_counts=marker_counts()
    seen_rules=set(); seen_authorities={}
    rules=[]
    for index,raw in enumerate(catalog["rules"]):
        if not isinstance(raw,dict):
            fail(f"rules[{index}] must be an object",errors); continue
        required={"rule_id","authority_id","authority_ref","spec_refs","implementation_refs","test_refs","eval_refs"}
        if set(raw)!=required:
            fail(f"rules[{index}] fields must be exactly {sorted(required)}",errors); continue
        rid,aid=raw["rule_id"],raw["authority_id"]
        if not isinstance(rid,str) or not ID_RE.fullmatch(rid): fail(f"rules[{index}].rule_id invalid",errors)
        if not isinstance(aid,str) or not ID_RE.fullmatch(aid): fail(f"rules[{index}].authority_id invalid",errors)
        if rid in seen_rules: fail(f"duplicate rule_id: {rid}",errors)
        seen_rules.add(rid)
        seen_authorities.setdefault(aid,[]).append(rid)
        if authority_counts.get(aid,0)!=1: fail(f"{rid}: authority_id {aid} must have exactly one repository marker",errors)
        if rule_counts.get(rid,0)!=1: fail(f"{rid}: rule_id {rid} must have exactly one repository marker",errors)
        if not isinstance(raw["spec_refs"],list) or not raw["spec_refs"]: fail(f"{rid}: spec_refs must be non-empty",errors)
        for key in ("spec_refs","implementation_refs","test_refs","eval_refs"):
            refs=raw[key]
            if not isinstance(refs,list): fail(f"{rid}: {key} must be an array",errors); continue
            if refs!=sorted(set(refs)): fail(f"{rid}: {key} must be sorted and unique",errors)
            for ref in refs: resolve_ref(ref,errors)
        resolve_ref(raw["authority_ref"],errors)
        if raw["authority_ref"].split("#")[-1]!=aid: fail(f"{rid}: authority_ref must point to authority_id",errors)
        for ref in raw["spec_refs"]:
            if ref.split("#")[-1]!=rid: fail(f"{rid}: spec_refs must point to its rule_id marker",errors)
        impl=bool(raw["implementation_refs"]); tests=bool(raw["test_refs"]); evals=bool(raw["eval_refs"])
        # eval_refs prove scenario mapping only; they do not prove a real Agent run occurred.
        status="scenario_mapped" if impl and tests and evals else "tested" if impl and tests else "implemented" if impl else "specified"
        if tests and not impl: fail(f"{rid}: test evidence cannot exist without implementation evidence",errors)
        if evals and not tests: fail(f"{rid}: eval evidence cannot exist without test evidence",errors)
        rules.append({**raw,"status":status})
    rules.sort(key=lambda item:item["rule_id"])
    return {"schema_version":1,"rules":rules},errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="fail if generated manifest is stale")
    args=parser.parse_args()
    try:
        catalog=json.loads(CATALOG.read_text(encoding="utf-8"))
        manifest,errors=build(catalog)
    except (OSError,json.JSONDecodeError) as exc:
        print(f"rule map: {exc}",file=sys.stderr); return 2
    if errors:
        print("\n".join(errors),file=sys.stderr); return 1
    rendered=json.dumps(manifest,ensure_ascii=False,indent=2)+"\n"
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8")!=rendered:
            print("rule map is stale; run scripts/generate_rule_map.py",file=sys.stderr); return 1
    else:
        OUTPUT.write_text(rendered,encoding="utf-8")
    print(f"CAP-06 rule map: PASS ({len(manifest['rules'])} rules)")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
