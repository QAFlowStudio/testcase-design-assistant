# 统一质量门禁与错误级别

本规范统一 intake、需求/TMP、用例、追溯、覆盖、语义和导出阶段的状态表达。门禁级别描述问题的处置方式；任务状态描述整体进度；范围状态描述局部影响，三者不得混用。

## 1. 级别定义

| 级别 | 含义 | 是否阻断导出 | 处置要求 |
|---|---|---:|---|
| ERROR | 结构、引用、契约或已确认的严重质量错误 | 是 | 修复并重新校验；不能通过降级级别绕过 |
| WARNING | 需要判断的质量风险或语义疑点 | 有条件 | 必须记录 resolved、accepted 或 deferred 及理由；未处置不得宣称已验证 |
| ADVISORY | 数量、比例、复杂度等提示，不构成质量失败 | 否 | 可披露，不要求清零，不得为消除提示而删减必要覆盖 |
| SCOPE_BLOCKED | 某 REQ/TMP/coverage scope 因 UNKNOWN、CONFLICT 或不可测试而暂停 | 否（独立范围可交付时） | 必须列出 scope ID、原因、依赖及解除条件；受阻范围不计为已覆盖 |

## 2. 任务级与范围级状态

- PASS：纳入范围均可继续，无未解决的范围阻断。
- PARTIAL_PASS：至少一个范围受阻，同时存在可独立设计和交付的范围。继续交付明确部分。
- BLOCKED：没有任何可信且可独立推进的范围，或全局来源/基线无法建立。仅此情况允许暂停整个任务。
- SCOPE_BLOCKED 不得直接升级为任务级 BLOCKED。若存在独立范围，任务必须继续并采用 PARTIAL_PASS。

## 3. 机器契约

当 meta.gate_findings 存在时，每项至少提供唯一 id 与 level：

```json
{
  "meta": {
    "task_gate": "PARTIAL_PASS",
    "independent_scope_ids": ["REQ-001", "REQ-002"],
    "gate_findings": [
      {"id": "G-001", "level": "SCOPE_BLOCKED", "scope_ids": ["REQ-003"], "rationale": "退款金额规则未确认"},
      {"id": "G-002", "level": "WARNING", "disposition": "accepted", "rationale": "非关键展示差异已评估并接受"},
      {"id": "G-003", "level": "ADVISORY", "rationale": "用例数量仅供参考"}
    ]
  }
}
```

- ERROR 由统一导出预检阻断。
- WARNING 必须提供 disposition（resolved / accepted / deferred）和非空 rationale。
- SCOPE_BLOCKED 必须提供非空 scope_ids；不会仅因该项阻断独立范围的导出。
- ADVISORY 不阻断，不要求处置。
- task_gate: BLOCKED 与非空 cases 或 independent_scope_ids 冲突，机器校验将阻断。
- task_gate: PARTIAL_PASS 必须同时声明 SCOPE_BLOCKED 和非空 independent_scope_ids；存在 SCOPE_BLOCKED 时不得标记 PASS。
- **所有正式 schema-v1 导出都必须显式提供** `meta.task_gate` 与 `meta.gate_findings`；无问题时 `gate_findings: []`，不得省略。历史文件须先补齐门禁结论再导出，不提供隐式兼容绕过。
- 存在 `SCOPE_BLOCKED` 时，内部基线中的每条用例必须提供 `_scope_ids`，且范围只能属于阻断范围或 `independent_scope_ids`；两类范围不得重叠。导出器保留完整内部基线及其追溯校验，只将不涉及阻断范围的用例写入 Excel/飞书行数据；混合关联阻断范围的用例整体隔离，不进入交付集。归属缺失或未知范围阻断导出。
- 脚本校验是结构门禁，不替代来源语义判断。

## 4. 局部阻断的业务依赖闭包

用例的 `_scope_ids` 只表达直接需求归属，不能单独证明业务独立。若某用例依赖另一用例验证的前置状态、数据、权限或业务结果，必须显式声明：

- `_depends_on_case_uids`：依赖的前置用例稳定 UID 数组；
- `_depends_on_scope_ids`：直接依赖的业务范围 ID 数组。

导出前从 SCOPE_BLOCKED 范围出发，先冻结直接归属或直接依赖该范围的用例，再沿 `_depends_on_case_uids` 反向递归冻结所有下游依赖用例。依赖 UID 不存在、依赖字段格式错误或声明依赖却缺少稳定 UID 时，按 ERROR 处理，不得猜测独立性。只有依赖闭包之外的用例可导出。独立用例不因共享模块名称而自动阻断；判断依据是明确的业务依赖，而不是名称相似。

## 5. 修复与交付原则

1. 先按影响范围处理，不以最高级别问题覆盖无关范围。
2. ERROR 修复后重跑完整结构校验；WARNING 处置后披露仍 deferred 的事项；ADVISORY 不为清零而返工。
3. 首轮存在局部 SCOPE_BLOCKED 时，明确部分仍按正常流程校验和交付。
4. 机器门禁通过只表示契约检查通过，不代表需求语义完整、真实系统已测试或用例执行通过。