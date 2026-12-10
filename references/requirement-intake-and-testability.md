# 需求准入、需求感知与业务可测试性

本文件定义新设计任务进入测试点分析前的质量控制规则。准入、感知与可测试性由当前主代理完成，不要求创建独立 Agent。规模、复杂度、输入质量和风险的统一路由见 [自适应决策层](decision-routing.md)：决策评估应与本阶段同轮完成，不得重复完整分析。

## 1. 目标与边界

- **需求准入（Intake）**：判断输入来源、版本、范围和内容是否足以启动分析，并识别阻断范围。
- **需求感知（Perception）**：从原文提取业务对象、参与角色、动作、流程、规则、状态、数据、依赖及变更关系，形成可追溯的结构化认知。
- **业务可测试性（Testability）**：判断每项业务行为是否有足够依据转化为可执行、可观察、可判定的测试目标。

三者不是评分式流水线。判断以具体 REQ、业务规则、对象或测试点为单位；局部缺失只阻断直接依赖的范围。不得因单个疑点暂停全部明确需求，也不得用总体完整率掩盖关键规则缺失。

## 2. 需求准入门禁

准入阶段先列出本次实际输入及来源，再做以下检查：

| 检查门 | 检查内容 | 不通过时的处理 |
|---|---|---|
| G0 来源可用性 | 文件/页面是否存在且可读取；正文、表格、图片文字等是否完整读取；记录失败位置和读取限制 | 无法读取的来源只阻断依赖它的范围；不得声称已读 |
| G1 版本与可信度 | 来源名称、版本/日期、批准状态（若有）、用户指定的生效来源；多个来源是否存在替代关系 | 来源优先级或生效版本不明且影响规则时标记 CONFLICT，不自行选新版本 |
| G2 需求范围 | 本次目标、涉及模块/对象、明确排除项、适用角色和业务边界是否可识别 | 范围不明的部分标记 UNKNOWN；不擅自扩大范围 |
| G3 内容完整性 | 对当前需求适用的业务规则、触发条件、关键输入、结果/状态、权限、异常及依赖信息是否存在 | 只记录实际缺失项；不要求每份需求都必须附接口、数据库或技术设计文档 |
| G4 冲突与基线 | 同一规则是否存在冲突；是否能形成来源清单、版本和范围基线 | 冲突影响范围阻断；独立明确部分可继续 |

准入决策是**任务级结论**，阻断判定则是**范围级结论**；两者不能混为一谈：

| 任务级决策 | 判定条件 | 后续流程 |
|---|---|---|
| `PASS` | 所有纳入范围均有可信基线，关键规则足以进入分析 | 全部范围正常进入后续阶段 |
| `PARTIAL_PASS` | 至少一个范围可独立继续，同时至少一个范围因缺失、不可读或冲突而受阻 | **继续可用范围**；只冻结受影响范围，并携带阻断原因和待确认事项 |
| `BLOCKED` | 没有任何范围能够独立、可信地启动后续分析；例如核心来源整体不可用、整体范围无法识别，或全局基线冲突 | 暂停本次任务的设计推进，说明解除阻断所需的最小输入；不得把它用于表达单个模块或测试点受阻 |

执行规则：

1. 先拆分需求范围，识别各范围之间的依赖，再逐范围判定；不得先给整份文档贴一个状态就停止分析。
2. 只要存在可独立设计的范围，整体结论就不应是 `BLOCKED`；若同时存在受阻范围，整体结论为 `PARTIAL_PASS`。
3. 单个 REQ/TMP/业务规则/覆盖格受阻，只登记为局部阻断，不升级为全局 `BLOCKED`。
4. 若受阻规则被多个范围共同依赖，应阻断所有依赖它的范围；与其无依赖关系的范围继续。
5. 当所有范围均受阻，或无法可靠拆分出任何可独立继续的范围时，才使用全局 `BLOCKED`。
6. 需求变更、分析或设计过程中发现新问题时，重新计算受影响范围；不得因新增一个局部阻断而回滚或清空已验证的独立成果。

不使用 80%、90% 等总分阈值。一个关键资金、权限或状态规则缺失，即使文档其他部分完整，也必须阻断直接依赖该规则的范围；但不得连带阻断无依赖关系的范围。

## 2.1 输入质量评估：重点检查边界，而非文档表面完整度

输入质量分级遵循 [自适应决策层](decision-routing.md) §2 的 high / medium / low 标准。准入时必须额外执行一次「边界清晰度检查」，至少逐项判断本需求适用的以下边界是否明确：

- 业务规则：适用对象、触发条件、优先级、互斥/叠加关系、计算口径及例外；
- 状态：初始状态、允许/禁止的迁移、终态、重复操作及状态回退；
- 数据：新增/修改/删除/覆盖、重复输入、数据归属、共享/隔离及历史数据处理；
- 权限：角色、操作范围、跨组织/国家/租户边界及越权结果；
- 时间：时区、起止边界、临界时刻、有效期变更及时间来源；
- 并发与批量：冲突检测、幂等、重试、原子性、部分成功和回滚；
- 异常：超时、失败、重复提交、依赖不可用、部分失败及恢复后的最终状态。

对每个适用维度标记 `KNOWN`、`UNKNOWN` 或 `CONFLICT`，记录其影响的 REQ/TMP/测试范围。不要要求每份需求都必须包含所有技术细节；只有与当前业务行为或验证目标相关的边界才纳入检查。

**特别防止输入质量过度乐观：**

1. 需求有清晰背景、目标、功能清单和较多 AC，不代表业务边界已明确；必须检查 AC 是否给出可执行条件和可判定结果。
2. 若主流程明确，但多个关键边界仍需产品/研发解释，整体输入质量评为 `medium`，附「存在多处边界待澄清」；不能使用 `high，局部待确认` 弱化问题。
3. `high` 只适用于主要业务规则和关键边界已经明确、剩余疑点不改变主要测试预期的情况。
4. `low` 用于核心业务目标/流程难以理解，或大部分关键范围都无法形成可靠判定的情况；不能因单个局部疑点机械降为 low。
5. 输入质量等级是任务级综合判断；具体 UNKNOWN/CONFLICT 仍必须按 REQ/依赖范围局部阻断。`medium` 不意味着全局阻断，也不妨碍明确范围继续设计。

## 3. 需求感知

对可准入范围逐项感知并保留原文位置，至少检查与需求相关的维度：

1. 业务对象及对象之间的关系；
2. 参与角色、权限及操作主体；
3. 触发条件、操作动作、前置条件和业务流程；
4. 业务规则、字段/数据约束及计算口径；
5. 状态、状态迁移、终态及禁止迁移；
6. 正常、异常、边界和分支行为；
7. 上下游系统、接口、异步任务、事件和外部依赖；
8. 时间、并发、幂等、重试、数据归属等适用约束；
9. 新增、修改、删除、废弃及版本差异。

要求：

- 只把原文明确支持的内容标为 KNOWN；合理推测、行业惯例和实现猜测不能升级为业务规则。
- 对 UNKNOWN 记录缺失内容、来源位置（若有）、受影响 REQ/TMP 和需要确认的问题。
- 对 CONFLICT 保留双方原文、来源、版本和影响范围，不自动择一或折中。
- 感知结果回写同一份 `work/cases.json` 的 REQ、TMP、来源和疑点；不另建一份与 cases.json 竞争的需求基线。
- 识别到跨模块链路时记录数据/状态传递和关键分支，供 E2E 设计使用；没有来源依据的链路节点标待确认。

## 4. 业务可测试性判定

对每项适用的业务行为，判断是否具备：

- **前置条件**：执行前需要满足的角色、数据、状态或环境；
- **触发与输入**：可识别的操作、事件、参数或输入数据；
- **行为边界**：系统应执行或禁止执行的业务动作；
- **预期结果**：来源明确支持的业务结果、数据变化或状态变化；
- **可观察性**：能通过页面、业务数据、事件/接口证据或其他明确验证层观察结果；
- **判定性**：测试人员能够据此区分通过、失败或待确认。

每项判定为：

- `TESTABLE`：关键条件和预期有来源依据，存在可观察、可判定的验证方式。
- `PARTIALLY_TESTABLE`：部分行为可验证；明确拆分可测与不可测范围，只阻断缺失部分。
- `NOT_TESTABLE`：核心预期、关键条件或验证依据缺失/冲突，当前无法可靠设计该范围。

四个知识状态维度按同一口径判定，避免把「不适用」误当成「缺失」：

- `NOT_APPLICABLE` 表示该维度对当前业务行为不适用（例如无前置条件的查询），必须附简短理由，属于**已判定**维度，不得按缺失或未明确处理。
- `TESTABLE`：前置条件、输入/动作、预期结果、可观察证据均为 `KNOWN` 或 `NOT_APPLICABLE`，不存在 `UNKNOWN`/`CONFLICT`。
- `PARTIALLY_TESTABLE`：至少一个维度为 `UNKNOWN`/`CONFLICT`，同时至少一个维度为 `KNOWN`；只阻断缺失部分并拆分到 `blocked_scopes`。
- `NOT_TESTABLE`：至少一个维度为 `UNKNOWN`/`CONFLICT`，且核心预期或验证依据确实缺失；必须提供 `blocked_reason` 与匹配的范围级阻断。

**局部阻断的记录方式**：`blocked_scopes[].scope_id` 必须能落回对应 REQ——等于该 REQ 编号（整体阻断）、`REQ-001:子范围`（局部阻断），或采用 TMP/业务对象/规则级范围并在 `dependencies` 中写入该 REQ 编号。其他 REQ 的整体阻断记录即使把该 REQ 列为依赖，也不视为本 REQ 的阻断。`NOT_APPLICABLE` 的不适用理由记录在关联的 `open_questions` 或来源说明中；校验器只校验枚举与关联关系，不校验理由文本。

不要把技术实现细节作为普遍前提。没有接口文档不代表页面业务不可测；没有数据库表名不代表不能验证业务结果。只有当某个测试目标确实依赖该技术证据时，才标记对应范围不可测。

## 5. 统一产物

新设计在任务工作区维护 `work/intake_report.json`，记录准入、感知和可测试性结论；`work/cases.json` 仍是唯一结构化设计基线。建议结构：

```json
{
  "contract_version": 1,
  "decision": "PARTIAL_PASS",
  "routing": {"contract_version": 1, "task_type": "new_design", "assessment": {"scope": "small", "complexity": "low", "input_quality": "high", "risk": "low", "confidence": "high", "signals": []}, "route": {"base_mode": "fast", "risk_overlay": "none", "rationale": ["范围小且规则明确"]}, "execution_plan": {"requirement_perception": "compact", "business_testability": "required", "req_tmp_analysis": "compact", "functional_cases": "required", "e2e_cases": "conditional", "risk_analysis": "skipped", "coverage_check": "required", "semantic_review": "standard"}, "constraints": {"preserve_traceability": true, "allow_assumption": false, "partial_blocking": true}, "escalation_triggers": ["critical_rule_missing", "source_conflict", "cross_module_dependency_found", "high_risk_behavior_found"], "history": [], "usage": {"input_tokens": null, "output_tokens": null, "tool_calls": null, "elapsed_seconds": null, "rework_rounds": null}},
  "sources": [],
  "source_check": {"status": "PASS", "unreadable_sections": []},
  "baseline": {"version": "需求版本或 UNKNOWN", "scope": [], "excluded_scope": []},
  "perception": {
    "business_objects": [],
    "actors": [],
    "flows": [],
    "rules": [],
    "states": [],
    "dependencies": [],
    "changes": []
  },
  "testability": [
    {
      "requirement_id": "REQ-001",
      "status": "TESTABLE",
      "preconditions": "KNOWN",
      "inputs_and_actions": "KNOWN",
      "expected_outcome": "KNOWN",
      "observable_evidence": "KNOWN",
      "blocked_reason": null
    }
  ],
  "blocked_scopes": [
    {
      "scope_id": "REQ-003",
      "scope_type": "requirement",
      "reason": "退款金额计算规则缺失",
      "blocked_by": ["UNKNOWN: refund_amount_rule"],
      "dependencies": ["TMP-003"],
      "status": "BLOCKED"
    }
  ],
  "open_questions": []
}
```

该报告是准入与判断记录，不是第二份需求正文；避免复制大段原文。新设计必须包含符合 decision-routing.md 契约的 routing；任务级 `BLOCKED` 且尚无任何可识别 REQ/TMP 范围时，不生成设计 routing，routing 字段可省略（继续推进由 intake_blocked 门禁阻断）。既有报告可在迁移期间暂不包含该字段。每条结论应能回溯来源位置。若某维度不适用，记录 `NOT_APPLICABLE` 及简短理由，不得将其误判为缺失。完成后运行 `python -X utf8 -B <skill-root>/scripts/intake_contract.py --input work/intake_report.json --cases work/cases.json --require-routing`；非零退出时不得将准入阶段标记为完成。校验器检查状态枚举、必需数组、独立可推进范围、来源/需求 ID、被阻断 REQ 不得被 TMP 继续引用等机器可判定约束。

## 6. 与后续阶段的交接

- 只有完成来源检查、准入决策和基线记录后，才进入需求/TMP 分析。若整体为 `PARTIAL_PASS`，分析师只处理未被阻断的范围；被阻断范围保留在基线中，不得生成依赖缺失规则的 TMP 或用例。若整体为 `BLOCKED`，暂停设计推进，等待解除全局阻断所需的最小输入。
- 分析师以准入范围为边界，完成 REQ、coverage_scopes、TMP、链路和疑点；不重复做整份来源准入。
- 分析过程中发现新的规则缺失、冲突或不可测试行为时，更新 intake_report 与 open_questions，并重新计算受影响范围。
- 用例编写师只根据 KNOWN 规则设计可判定预期；PARTIALLY_TESTABLE 中的明确部分可以继续，UNKNOWN/CONFLICT 部分不得补造预期。每条用例必须落在未阻断范围内；若用例跨越多个范围，只要依赖其中一个被阻断规则，该用例整体暂缓，不能用已知步骤掩盖未知预期。
- 首次设计遇到 UNKNOWN/CONFLICT：先判断疑问是否影响当前测试目标。若明确部分可独立拆分，则只设计明确部分；若某个目标的关键前置、动作或预期依赖未决规则，则跳过该目标或受影响分支，不补造默认值。将疑点关联到受影响 REQ/TMP/coverage scope，明确部分继续进入用例设计和首轮 Excel 交付，不把等待答复设为前置门禁。
- 澄清答复属于当前任务的基线增量，不默认视为一份全新需求。将答复与原疑点逐项匹配，更新原 REQ 的已知状态、来源/确认依据及关联 TMP；仅补充或调整受影响用例和 coverage evidence。答复未解决、产生新冲突或超出原范围时，继续保留疑点并局部处理，不自行扩大解释。
- 需求版本或内容变化时，比较变更前后基线，识别受影响 REQ、TMP、用例和覆盖证据；只重跑受影响门禁及其下游阶段，并保留未受影响内容。

## 7. 禁止行为

- 不以文件读取成功代替需求准入通过。
- 不以需求感知的“看起来合理”替代来源证据。
- 不用总体评分、完成百分比或文档篇幅决定关键规则是否可用。
- 不要求每类需求提供所有技术资料。
- 不把 UNKNOWN 写成默认值，不把 CONFLICT 自动合并。
- 不将可测试性检查变成重复的完整用例设计；本阶段只判断能否设计、缺少什么依据及影响范围。
- 不得把局部 `BLOCKED` 解释为全局停工；不得把全局 `BLOCKED` 降级成“带风险继续”。


## 7. 准入与可测试性的机器一致性约束

decision、source_check、testability 与 blocked_scopes 必须作为一个整体校验，不得各自独立通过：

| decision | 必须满足 | 禁止情况 |
|---|---|---|
| PASS | 所有纳入 REQ 均有唯一 testability 记录且状态为 TESTABLE；关键维度为 KNOWN 或 NOT_APPLICABLE（不适用须有理由）；无 blocked_scopes | NOT_TESTABLE、PARTIALLY_TESTABLE、来源整体 BLOCKED |
| PARTIAL_PASS | 至少一个独立可继续范围；至少一个明确 blocked scope；受阻 REQ 与疑点/依赖可追溯 | 无阻断范围、无独立可继续范围 |
| BLOCKED | 不存在可独立推进范围；全局来源/范围/基线无法建立 | 仍存在可独立设计的 TESTABLE / PARTIALLY_TESTABLE 范围 |

可测试性字段规则：TESTABLE 的前置条件、输入/动作、预期结果、可观察证据均为 `KNOWN` 或 `NOT_APPLICABLE`（不适用维度须记录理由）；PARTIALLY_TESTABLE 必须同时存在至少一个 `KNOWN` 维度与至少一个 `UNKNOWN`/`CONFLICT` 维度，并拆分阻断子范围；NOT_TESTABLE 必须至少有一个 `UNKNOWN`/`CONFLICT` 维度，提供 blocked_reason 并有匹配的范围级阻断记录。

对启用自适应路由的新设计/修订/TMP-only，cases.json 中每个纳入 requirements 的 REQ 都必须有且仅有一条 testability 记录；遗漏记录不能被解释为不适用。纯 review/compression/export_only 不强制重跑需求准入，也不得伪造 assessment。

机器校验器只证明字段和引用关系满足契约，不代替 Agent 判断范围是否真正独立、依赖闭包是否完整及预期是否有来源依据。