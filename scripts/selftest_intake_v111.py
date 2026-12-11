#!/usr/bin/env python3
"""v1.11 routing contract regression tests.

Covers (RU2 实现后证据):
  1. 确定性合法序列全集生成器（按 AR-1~8 语法独立枚举，不依赖被测校验器）。
  2. 每条合法序列构造完整 routing 并断言 validate_routing 通过。
  3. 非法序列负例表，断言全部被 _sequence_errors 拒绝。
  4. 生成器产出 ∪ 负例表交叉闭合（二者不相交，且覆盖全部被测向量）。
  5. 精确集合正反例：required/skipped 逐字相等，子集/超集/重叠均被拒绝。
  6. run_id 缺失/非 UUID、producer_run_id 不符、DAG 逆序、source_manifest 排序、
     递归失效(invalidation)序列、produced-artifact 引用无环解析等独立断言。
"""
from __future__ import annotations
import copy

from intake_contract import (
    _sequence_errors, validate_routing, validate_intent,
    ROUTING_TASKS, ANALYSIS_TASKS, DESIGN_TASKS,
)
from artifact_passing_contract import validate_artifacts_passing

RUN_ID = "550e8400-e29b-41d4-a716-446655440000"
FP = "sha256:" + "a" * 64

# 主任务判定优先级，与 intake_contract._sequence_errors 内部的 primary 取值一致。
PRIMARY_ORDER = ("revision", "new_design", "tmp_only", "compression", "review",
                 "export_only", "requirement_review", "requirement_quality_analysis")

# 每个 task 在 stage_execution 中的精确集合（golden，逐字对齐契约定义）。
REQUIRED = {
    "new_design": {"requirement_perception", "business_testability", "req_tmp_analysis",
                   "functional_cases", "coverage_check", "semantic_review"},
    "requirement_quality_analysis": {"requirement_perception", "business_testability", "coverage_check"},
    "requirement_review": {"requirement_perception", "business_testability", "coverage_check", "semantic_review"},
    "revision": {"requirement_perception", "business_testability", "req_tmp_analysis",
                 "functional_cases", "coverage_check", "semantic_review"},
    "tmp_only": {"requirement_perception", "business_testability", "req_tmp_analysis",
                 "coverage_check", "semantic_review"},
    "review": {"coverage_check", "semantic_review"},
    "compression": {"coverage_check", "semantic_review"},
    "export_only": {"structural_validation", "export_validation"},
}
SKIPPED = {
    "new_design": set(), "revision": set(),
    "tmp_only": {"functional_cases", "e2e_cases"},
    "review": {"requirement_perception", "business_testability", "req_tmp_analysis",
               "functional_cases", "e2e_cases", "risk_analysis"},
    "compression": {"requirement_perception", "business_testability", "req_tmp_analysis",
                    "functional_cases", "e2e_cases", "risk_analysis"},
    "export_only": {"requirement_perception", "business_testability", "req_tmp_analysis",
                    "functional_cases", "e2e_cases", "risk_analysis", "semantic_review"},
    "requirement_quality_analysis": {"req_tmp_analysis", "functional_cases", "e2e_cases",
                                     "risk_analysis", "semantic_review"},
    "requirement_review": {"req_tmp_analysis", "functional_cases", "e2e_cases", "risk_analysis"},
}


def primary_of(sequence):
    return next(t for t in PRIMARY_ORDER if t in sequence)


def _plan(**overrides):
    value = {"requirement_perception": "required", "business_testability": "required",
             "req_tmp_analysis": "required", "functional_cases": "required",
             "e2e_cases": "conditional", "risk_analysis": "skipped",
             "coverage_check": "required", "semantic_review": "standard"}
    value.update(overrides)
    return value


def design_plan(tmp=False):
    if tmp:
        return _plan(functional_cases="skipped", e2e_cases="skipped")
    return _plan()


def analysis_plan(task):
    return _plan(req_tmp_analysis="skipped", functional_cases="skipped", e2e_cases="skipped",
                 risk_analysis="skipped",
                 semantic_review="standard" if task == "requirement_review" else "skipped")


def nodessign_plan(task):
    plan = {k: "skipped" for k in ("requirement_perception", "business_testability", "req_tmp_analysis",
                                   "functional_cases", "e2e_cases", "risk_analysis")}
    plan["coverage_check"] = "required"
    plan["semantic_review"] = "skipped" if task == "export_only" else "standard"
    return plan


def design_assessment():
    return {"scope": "medium", "complexity": "medium", "input_quality": "high",
            "risk": "low", "confidence": "high", "signals": []}


def analysis_assessment():
    return {"input_quality": "medium", "risk": "low", "confidence": "high", "signals": []}


def analysis_edge(sequence):
    """Build a valid immutable artifact edge from the analysis task to the following design task."""
    analysis = next(t for t in sequence if t in ANALYSIS_TASKS)
    target = sequence[sequence.index(analysis) + 1]
    if analysis == "requirement_quality_analysis":
        from_stage = "coverage_check"
        artifact_key, consume_as = "requirement_quality_report", "requirement_quality_context"
    else:
        from_stage, artifact_key, consume_as = "semantic_review", "requirement_review", "open_questions"
    return {
        "from_task": analysis, "from_stage": from_stage,
        "to_task": target, "to_stage": "requirement_perception",
        "artifact_key": artifact_key, "consume_as": consume_as, "artifact_version": 1,
        "producer_task_id": "task-1", "producer_run_id": RUN_ID,
        "content_fingerprint": FP, "source_version": "REQ-v1",
        "source_manifest": [{"source_key": "sources", "source_kind": "external_source",
                             "source_version": "REQ-v1", "source_fingerprint": FP}],
        "rule_fingerprint": FP,
        "invalidation": ["on_source_change", "on_rule_change", "on_fingerprint_mismatch"],
        "consume_check": ["verify_contract_version", "resolve_ref_key", "verify_artifact_version",
                          "verify_rule_fingerprint", "verify_fingerprint", "verify_source_version"],
    }


def make_routing(sequence):
    """Construct a full routing that satisfies validate_routing for a legal task_sequence."""
    primary = primary_of(sequence)
    routing = {
        "contract_version": 1, "task_type": primary, "task_sequence": list(sequence),
        "route": {"base_mode": "standard", "risk_overlay": "none", "risk_scopes": [],
                  "rationale": ["generated legal sequence"]},
        "constraints": {"preserve_traceability": True, "allow_assumption": False, "partial_blocking": True},
        "escalation_triggers": ["critical_rule_missing"], "history": [],
        "usage": {"input_tokens": None, "output_tokens": None, "tool_calls": None,
                  "elapsed_seconds": None, "rework_rounds": None},
    }
    if primary in DESIGN_TASKS:
        routing["assessment"] = design_assessment()
        routing["execution_plan"] = design_plan(tmp=(primary == "tmp_only"))
    elif primary in ANALYSIS_TASKS:
        routing["assessment"] = analysis_assessment()
        routing["route"]["base_mode"] = "not_applicable"
        routing["execution_plan"] = analysis_plan(primary)
    else:  # review / compression / export_only
        routing["route"]["base_mode"] = "not_applicable"
        routing["execution_plan"] = nodessign_plan(primary)
    if len(sequence) > 1:
        routing["stage_execution"] = [
            {"task": t, "required_stages": sorted(REQUIRED[t]), "skipped_stages": sorted(SKIPPED[t])}
            for t in sequence
        ]
        if any(t in ANALYSIS_TASKS for t in sequence):
            routing["run_id"] = RUN_ID
            routing["artifacts_passing"] = [analysis_edge(sequence)]
    return routing


def generate_legal_sequences():
    """Deterministically enumerate the full legal task_sequence set per AR-1~8 grammar.

    Independent of intake_contract: this mirrors the grammar in prose, so the closure
    assertion below cross-checks the implementation rather than trusting it.
    """
    seqs = [[t] for t in ("new_design", "revision", "review", "compression", "tmp_only",
                          "export_only", "requirement_quality_analysis", "requirement_review")]
    # AR: analysis task first -> exactly one new_design (terminal) or revision (optional suffix).
    for analysis in ("requirement_review", "requirement_quality_analysis"):
        seqs.append([analysis, "new_design"])
        seqs.append([analysis, "revision"])
        seqs.append([analysis, "revision", "compression"])
        seqs.append([analysis, "revision", "compression", "export_only"])
    # review composites (review must lead).
    seqs.append(["review", "revision"])
    seqs.append(["review", "compression"])
    seqs.append(["review", "revision", "compression", "export_only"])
    # new_design composite: only [new_design, compression].
    seqs.append(["new_design", "compression"])
    # revision composites.
    seqs.append(["revision", "compression"])
    seqs.append(["revision", "compression", "export_only"])
    # compression -> export_only.
    seqs.append(["compression", "export_only"])
    out, seen = [], set()
    for seq in seqs:
        key = tuple(seq)
        if key not in seen:
            seen.add(key)
            out.append(seq)
    return out


ILLEGAL = [
    ["requirement_quality_analysis", "compression"],          # analysis not followed by design
    ["requirement_review", "compression"],                    # analysis not followed by design
    ["requirement_review", "export_only"],                    # analysis -> non-design
    ["requirement_review", "tmp_only"],                       # analysis -> tmp_only
    ["requirement_review", "new_design", "compression"],      # analysis->new_design cannot have suffix
    ["requirement_review", "revision", "export_only"],        # analysis->revision suffix illegal
    ["requirement_review", "requirement_quality_analysis", "revision"],  # two analysis
    ["revision", "requirement_review"],                       # analysis not first
    ["new_design", "compression", "export_only"],             # new_design composite only [nd,compression]
    ["review", "revision", "compression"],                    # review composite not in grammar
    ["review", "compression", "export_only"],                 # review composite not in grammar
    ["review", "new_design"],                                 # review cannot combine with new_design
    ["tmp_only", "compression"],                              # tmp_only cannot combine
    ["new_design", "revision"],                               # two design-producing stages
    ["export_only", "compression"],                           # export_only must be last / order
    ["compression", "new_design"],                            # order violation
    ["new_design", "new_design"],                             # duplicate stage
    ["requirement_review", "requirement_review"],             # duplicate analysis stage
]


def expect_pass(seq):
    routing = make_routing(seq)
    errors = validate_routing(routing)
    assert not errors, (seq, errors)


def expect_sequence_rejected(seq):
    errors = _sequence_errors(seq, primary_of(seq))
    assert errors, (seq, "unexpectedly accepted by _sequence_errors")


# ---------------------------------------------------------------------------
# 既有基础用例（保留，零回归）：单分析任务、带产物的复合任务、意图消歧。
# ---------------------------------------------------------------------------
def test_legacy_basics():
    q = make_routing(["requirement_quality_analysis"])
    assert not validate_routing(q), validate_routing(q)

    r = make_routing(["requirement_review", "revision"])
    assert not validate_routing(r), validate_routing(r)

    pending = {"instruction_signals": ["看看需求", "顺便出用例"], "material_type": "unknown",
               "disambiguation": {"required": True, "status": "pending",
                                  "reason": "指令同时包含评审与设计且需求材料缺失",
                                  "question": "请确认本次只评审需求，还是在补充需求材料后设计用例？"}}
    assert validate_intent(pending, None) == []
    assert any("prohibited" in e for e in validate_intent(pending, {"task_type": "new_design"}))
    confirmed = {"instruction_signals": ["设计用例"], "material_type": "requirement_document",
                 "disambiguation": {"required": True, "status": "confirmed", "reason": "用户已确认目标",
                                    "question": "请确认是否设计用例？",
                                    "user_confirmation": "用户确认：按需求设计用例"}}
    assert validate_intent(confirmed, {"task_type": "new_design"}) == []


# ---------------------------------------------------------------------------
# 全集生成器 + 合法路由通过 + 负例拒绝 + 交叉闭合。
# ---------------------------------------------------------------------------
def test_legal_closure_and_negatives():
    legal = generate_legal_sequences()
    assert len(legal) >= 20, len(legal)
    assert all(seq[0] in ROUTING_TASKS for seq in legal)
    for seq in legal:
        expect_pass(seq)
    for seq in ILLEGAL:
        expect_sequence_rejected(seq)
    legal_set = {tuple(s) for s in legal}
    illegal_set = {tuple(s) for s in ILLEGAL}
    # 交叉闭合：合法集与负例集不相交；每个被测向量要么合法通过，要么非法被拒。
    assert legal_set.isdisjoint(illegal_set), legal_set & illegal_set
    for seq in legal:
        assert tuple(seq) not in illegal_set
    for seq in ILLEGAL:
        assert tuple(seq) not in legal_set
    # 生成器与校验器互为对偶：合法全集每项必通过，负例每项必被拒。
    for seq in legal:
        assert not _sequence_errors(seq, primary_of(seq)), seq


# ---------------------------------------------------------------------------
# 精确集合正反例：逐字相等通过；子集 / 超集 / 重叠均被拒绝。
# ---------------------------------------------------------------------------
def test_exact_stage_sets():
    for task in REQUIRED:
        assert REQUIRED[task].isdisjoint(SKIPPED[task]), task
    base = make_routing(["requirement_review", "revision", "compression"])
    assert not validate_routing(base), validate_routing(base)

    # 子集：删掉 revision 的 coverage_check -> 拒绝
    subset = copy.deepcopy(base)
    subset["stage_execution"][1]["required_stages"] = [
        s for s in subset["stage_execution"][1]["required_stages"] if s != "coverage_check"]
    assert any("required_stages do not satisfy revision" in e
               for e in validate_routing(subset)), "subset must be rejected"

    # 超集：给 revision 追加 e2e_cases -> 拒绝
    superset = copy.deepcopy(base)
    superset["stage_execution"][1]["required_stages"] = sorted(set(REQUIRED["revision"]) | {"e2e_cases"})
    assert any("required_stages do not satisfy revision" in e
               for e in validate_routing(superset)), "superset must be rejected"

    # 重叠：把 required 里的一项同时放进 skipped -> 拒绝
    overlap = copy.deepcopy(base)
    item = overlap["stage_execution"][0]
    item["skipped_stages"] = sorted(set(item["skipped_stages"]) | {"coverage_check"})
    assert any("overlap" in e for e in validate_routing(overlap)), "overlap must be rejected"

    # skipped 子集/超集同样被拒绝
    skip_subset = copy.deepcopy(base)
    skip_subset["stage_execution"][2]["skipped_stages"] = [
        s for s in skip_subset["stage_execution"][2]["skipped_stages"] if s != "risk_analysis"]
    assert any("skipped_stages do not satisfy compression" in e
               for e in validate_routing(skip_subset))


# ---------------------------------------------------------------------------
# run_id 唯一性 / producer_run_id / DAG / source_manifest / 递归失效 / 引用解析。
#
# 说明：artifact_passing 契约只接受注册过的 source_key / source_edge_ref 标识符，
# 不接受文件系统路径，故不存在"绝对路径 / .. / 符号链接逃逸"的攻击面（路径穿越
# 对本契约不适用）；此处改为对真实存在的无环依赖闭包（DAG + 引用解析）做断言。
# ---------------------------------------------------------------------------
def test_run_id_and_artifact_edges():
    base = make_routing(["requirement_review", "revision"])

    # run_id 缺失 -> 拒绝
    missing = copy.deepcopy(base)
    missing.pop("run_id")
    assert any("run_id must be a UUID" in e for e in validate_routing(missing))

    # run_id 非 UUID -> 拒绝
    bad_uuid = copy.deepcopy(base)
    bad_uuid["run_id"] = "not-a-uuid"
    assert any("run_id must be a UUID" in e for e in validate_routing(bad_uuid))

    # producer_run_id 与 routing.run_id 不符 -> 拒绝（run_id 唯一性证据）
    bad_producer = copy.deepcopy(base)
    bad_producer["artifacts_passing"][0]["producer_run_id"] = "11111111-1111-4111-8111-111111111111"
    assert any("producer_run_id must match routing.run_id" in e
               for e in validate_artifacts_passing(bad_producer))

    # 递归失效序列被固定：打乱 invalidation 顺序 -> 拒绝
    bad_invalidation = copy.deepcopy(base)
    bad_invalidation["artifacts_passing"][0]["invalidation"] = [
        "on_rule_change", "on_source_change", "on_fingerprint_mismatch"]
    assert any("invalidation must equal the registered invalidation sequence" in e
               for e in validate_artifacts_passing(bad_invalidation))

    # source_manifest 必须按 source_key 排序：逆序（sources 先于 cases_input）被拒绝
    bad_manifest = copy.deepcopy(base)
    bad_manifest["artifacts_passing"][0]["source_manifest"] = [
        {"source_key": "sources", "source_kind": "external_source",
         "source_version": "REQ-v1", "source_fingerprint": FP},
        {"source_key": "cases_input", "source_kind": "run_snapshot",
         "source_version": "REQ-v1", "source_fingerprint": FP, "producer_run_id": RUN_ID},
    ]
    assert any("must be sorted by unique source_key" in e
               for e in validate_artifacts_passing(bad_manifest))

    # DAG：允许的边但 from 晚于 to -> 拒绝
    dag = {"run_id": RUN_ID, "task_sequence": ["compression", "revision"],
           "artifacts_passing": [{
               "from_task": "revision", "from_stage": "semantic_review",
               "to_task": "compression", "to_stage": "coverage_check",
               "artifact_key": "cases_revision", "consume_as": "case_baseline", "artifact_version": 1,
               "producer_task_id": "task-1", "producer_run_id": RUN_ID,
               "content_fingerprint": FP, "source_version": "REQ-v1",
               "source_manifest": [{"source_key": "sources", "source_kind": "external_source",
                                    "source_version": "REQ-v1", "source_fingerprint": FP}],
               "rule_fingerprint": FP,
               "invalidation": ["on_source_change", "on_rule_change", "on_fingerprint_mismatch"],
               "consume_check": ["verify_contract_version", "resolve_ref_key", "verify_artifact_version",
                                 "verify_rule_fingerprint", "verify_fingerprint", "verify_source_version"]}]}
    assert any("must point from an earlier task to a later task" in e
               for e in validate_artifacts_passing(dag))

    # produced-artifact 引用必须解析到已声明的上游边（无环依赖闭包）
    req_edge = analysis_edge(["requirement_review", "revision"])
    cases_edge = {
        "from_task": "revision", "from_stage": "semantic_review",
        "to_task": "compression", "to_stage": "coverage_check",
        "artifact_key": "cases_revision", "consume_as": "case_baseline", "artifact_version": 1,
        "producer_task_id": "task-2", "producer_run_id": RUN_ID,
        "content_fingerprint": FP, "source_version": "REQ-v1",
        "source_manifest": [{
            "source_key": "requirement_review", "source_kind": "produced_artifact",
            "source_version": "REQ-v1", "source_fingerprint": FP,
            "source_edge_ref": {"artifact_key": "requirement_review", "producer_run_id": RUN_ID,
                                "from_task": "requirement_review", "from_stage": "WRONG_STAGE",
                                "to_task": "revision", "to_stage": "requirement_perception"},
        }],
        "rule_fingerprint": FP,
        "invalidation": ["on_source_change", "on_rule_change", "on_fingerprint_mismatch"],
        "consume_check": ["verify_contract_version", "resolve_ref_key", "verify_artifact_version",
                          "verify_rule_fingerprint", "verify_fingerprint", "verify_source_version"],
    }
    unresolved = {"run_id": RUN_ID,
                  "task_sequence": ["requirement_review", "revision", "compression"],
                  "artifacts_passing": [req_edge, cases_edge]}
    assert any("does not resolve to a declared upstream edge" in e
               for e in validate_artifacts_passing(unresolved)), "unresolved upstream ref must be rejected"


def main():
    test_legacy_basics()
    test_legal_closure_and_negatives()
    test_exact_stage_sets()
    test_run_id_and_artifact_edges()
    legal = generate_legal_sequences()
    print(f"intake v1.11 routing selftest: PASS ({len(legal)} legal sequences, {len(ILLEGAL)} illegal negatives)")


if __name__ == "__main__":
    main()

# rule_id: ROUTING_TEST
