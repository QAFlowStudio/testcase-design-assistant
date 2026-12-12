<!-- authority_id: ROUTING_AUTHORITY -->
<!-- rule_id: ROUTING_TASK_CLASSIFICATION -->
# 自适应需求分析与测试设计决策层

## 1. 目标与边界

本规范定义测试设计任务的顶层路由。主代理在一次需求准入/感知过程中同步收集决策信号，再选择分析深度与执行路径；不得为了决策另做一轮完整需求分析，也不得创建专职决策 Agent。

目标是在不降低来源忠实度、业务可测试性、覆盖追溯和交付质量底线的前提下，减少重复分析、无关资料加载、过度拆解和无效协作。

流程：分析（识别任务类型及四维信号）→ 决策（选择基础模式、风险强化和执行计划）→ 执行（按路由完成任务）→ 反馈（动态复评、局部升级、记录实际成本与质量）。

work/cases.json 仍是唯一结构化设计基线；work/intake_report.json 记录准入、感知和路由决定；work/progress.json 记录真实执行检查点。

## 2. 决策维度

四个维度分别判断，不得简单相加成总分，也不得用一个维度抵消另一个维度。

| 维度 | 枚举 | 判断信号 |
|---|---|---|
| 需求规模 scope | small / medium / large / unknown | 独立功能点、业务对象、模块和流程的数量及分布 |
| 业务复杂度 complexity | low / medium / high / unknown | 规则分支、对象关系、状态迁移、跨模块依赖、时序/并发/幂等等 |
| 输入质量 input_quality | high / medium / low / unknown | 来源可信度、版本基线、规则完整性、可读性和冲突情况 |
| 业务风险 risk | low / medium / high / unknown | 失败后果、影响范围、可恢复性，以及资金、权限、隐私、数据丢失、核心状态或不可逆操作 |

另记录 confidence: high / medium / low，表示判断证据的充分程度。

### 需求规模分级校准

需求规模（scope）衡量的是**本次需求需要覆盖的业务范围广度及测试设计工作范围**，用于判断需求拆分和覆盖投入。它不衡量规则本身有多难，也不等同于业务复杂度、风险等级或文档篇幅。

评估时结合以下信号判断，不使用未经校准的固定数量阈值或加权总分：

- **功能/能力范围**：涉及多少个可独立识别的业务能力或功能域，以及它们是否需要分别设计和验证；
- **业务对象范围**：涉及哪些核心业务对象、对象之间是否存在多类关系或独立生命周期；
- **模块/系统分布**：需求横跨单一模块、多个关联模块，还是多个系统/服务；
- **流程覆盖范围**：仅覆盖单一局部操作，还是覆盖多个阶段、角色参与的端到端业务链路及其上下游；
- **交付与验证范围**：是否需要覆盖多个角色/组织、多个配置面、数据迁移/兼容、接口及多类输出物。只纳入本次需求实际要求验证的范围。

| 等级 | 判定标准 | 典型表现 |
|---|---|---|
| **small** | 单一、边界清晰的功能点或局部流程；业务对象和模块范围有限；可在一个相对独立的测试范围内完成设计与验证。 | 单字段校验、单一页面操作、单一对象的一项局部能力。 |
| **medium** | 覆盖同一业务域内多个相关功能点或一条包含若干阶段的业务流程；涉及多个关联对象/页面/接口，但整体范围仍可清晰界定，跨模块扩展有限。 | 一个业务模块内的新增、编辑、查询、状态处理及相关接口联动。 |
| **large** | 覆盖多个业务能力/子模块，或多个业务对象与角色的端到端链路；涉及多个模块/系统、上下游数据流或多个独立验证面，需要分模块/分链路组织测试设计与覆盖。 | 从外部数据接入、后台处理、人工操作、正式数据生成到下游配置/查询的完整业务闭环。 |
| **unknown** | 需求边界、功能清单或系统影响范围缺失/冲突，当前无法判断实际覆盖广度。 | 只有目标描述，缺少功能范围或上下游边界，无法确认涉及哪些模块/对象。 |

判定规则：
1. 先将需求拆成可识别的功能域/能力、核心业务对象、涉及模块/系统和主要流程阶段，再观察它们的**广度、分布及是否需要独立验证**；不需要为每个项目强行计数。
2. 当多个维度共同显示范围广、跨模块/跨对象且需要多条独立测试链路时，判为 large；不能因为某一个单独功能复杂就判为 large。
3. 仅在一个模块内包含多个字段、很多规则分支或复杂状态机，可能是 medium scope + high complexity；不要把复杂度重复计入规模。
4. 跨多个模块但各模块规则简单，仍可能是 large scope + low/medium complexity；不要因规则简单而缩小规模。
5. AC 数量、需求文档页数、字段数量、用例预估数量只能作为辅助线索，不能单独决定 scope。应识别 AC 是否描述同一能力的不同断言，避免重复计数。
6. 不把本次需求明确排除的功能、纯背景说明、未来规划或未纳入交付的系统算入规模；对影响范围未知的部分标记 unknown/待确认，不擅自扩大范围。
7. 规模 large 本身不自动触发 DEEP；仍按复杂度、跨模块依赖和规则/状态关系决定设计模式。

### 输入质量分级校准

输入质量评价的是**需求材料能否支撑可靠的业务理解与测试判定**，不是文档写得是否完整、AC 数量多少，也不是技术文档是否齐全。必须结合业务规则、状态、数据、权限、时间、异常及依赖边界的明确程度判断。

| 等级 | 判定标准 |
|---|---|
| **high** | 来源和版本可信；业务范围、核心流程、关键规则、主要状态/数据约束及关键预期基本明确；未决项仅为少量非核心细节，不会实质改变主要测试场景的预期。 |
| **medium** | 核心目标和主流程可以理解，但存在多处会影响测试分支或预期的业务边界不清，例如规则适用条件、状态转换、数据覆盖、角色权限、时间口径、并发、批量事务或异常处理；仍有独立明确范围可设计，但部分场景必须标记待确认。 |
| **low** | 核心目标、主要流程或关键业务对象无法可靠识别；关键规则在大部分范围缺失/冲突/不可读取，导致无法形成可信的测试判定，或仅剩极少可独立设计内容。 |

校准约束：
- 核心流程清晰不等于输入质量 high；若多处关键业务边界不清，通常应评为 medium。
- AC 数量多、表格完整或 PRD 篇幅长，不足以证明输入质量 high；必须检查 AC 是否明确了触发条件、适用对象、状态/数据变化、异常和边界预期。
- 只有少量非核心技术细节（如不影响业务判定的内部字段名、数据库表名）未提供，不应单独降低输入质量；若测试目标确实依赖接口契约，则只降低该验证层/范围的可测试性。
- 单个局部关键规则缺失不必然令整体 input_quality=low；若主流程可理解且其他范围可独立设计，通常至少为 medium，并在范围级标记 UNKNOWN/CONFLICT。
- 不得为了显得需求成熟而将「局部待确认」一律归入 high；也不得因任何一个疑点就机械降为 low。

约束：
- 不按文档字数、页面数量或功能点数量单独决定复杂度。
- 大需求不自动等于高复杂度；规模主要影响拆分和覆盖投入。
- 短需求不自动等于低风险；高后果规则必须触发风险强化。
- 缺失、冲突和未知不等于低风险或低复杂度；输入质量低时不得走快速路径。
- 不使用未经校准的数字权重、百分比阈值或综合分。证据不足时标记 unknown 或低置信度。
- 不得为了填枚举而虚构模块数、规则数或依赖关系。

## 3. 基础模式与路由矩阵

| 模式 | 选择条件 | 执行重点 |
|---|---|---|
| fast 快速设计 | 仅当规模 small、复杂度 low、输入质量 high、风险 low、置信度 high，且无未解决关键冲突/复杂跨模块依赖 | 精简感知和 REQ/TMP；保留必要功能设计、可测试性、来源、覆盖和语义校验 |
| standard 标准设计 | 默认模式；信号混合、中等复杂度、信息质量一般或判断置信度不足 | 完整需求感知、REQ/TMP、功能用例、适用的 E2E、标准覆盖与语义校验 |
| deep 深度设计 | 复杂度 high；或存在复杂规则分支/交互状态；或大规模需求同时存在显著跨模块依赖与多条相互影响的规则/状态；或多个独立复杂因素共同出现 | 深化规则关系、状态/异常/边界/组合、跨模块链路和逐格覆盖证据 |

规模 large 单独不能触发 deep；大需求若规则简单、对象独立、风险低，优先 standard 并按模块组织。risk=high 单独触发风险强化，不自动触发 deep；只有复杂度/依赖/规则关系达到 deep 条件时才升级基础模式。risk_enhanced 与 base_mode 分别记录，不能用风险强化掩盖基础模式选择依据。

显式深度信号（`assessment.signals`）：`interacting_state_rules`、`complex_rule_branches`、`temporal_concurrency_dependency`、`complex_cross_module_dependency` 任一出现即达到 DEEP 条件，`execution_plan` 必须为 deep，同时禁止 FAST。这些字符串属于对外契约，不得临时发明同义写法；关键词只提示复核，判定仍须有来源证据。

风险强化是**范围级覆盖层**，不替代基础设计模式：
- risk_overlay = risk_enhanced：risk=high 时必须启用；risk=unknown 时不得直接判 none，先对未知范围做保守强化并明确待核实事项；risk=medium 时，若存在高后果、难恢复或不可逆操作，也应对相应范围启用。
- risk_overlay = none：仅在风险已完成评估、没有需要专项强化的范围时使用。risk=unknown 不能作为 none 的依据。
- 启用时必须在 `route.risk_scopes` 列出具体 REQ/TMP 范围 ID（业务对象或操作范围须落到对应 REQ/TMP；校验器只识别 cases.json 中真实存在的范围 ID）；不得用“整个需求”代替可识别的局部范围。若连一个可识别的 REQ/TMP 范围都无法建立，说明尚不具备设计路由条件：按准入规则判 `BLOCKED` 并暂停设计，此时 intake_report 不生成设计 routing（路由字段可省略），不得虚构范围 ID 通过校验。
- 强化范围至少执行：来源规则反查、失败后果/恢复性分析、适用的边界/异常/重复/并发/权限/状态场景，以及最终业务状态和必要副作用检查。只执行适用项，不机械枚举全部方法。
- 风险强化要求 `risk_analysis=required`，并对强化范围执行深度语义复核；这不等于把无关模块的 `base_mode` 自动升级为 deep。
- FAST 与 risk_enhanced 不允许同时出现。若发现需要风险强化，基础模式至少调整为 STANDARD；若复杂度或规则关系达到 DEEP 条件，再升级为 DEEP。
- 关键词只提示复核，不能仅凭关键词自动判高风险；也不能因需求短或未出现关键词忽略已知严重后果。

输入质量低、存在冲突或局部缺失时，按准入规则执行 PARTIAL_PASS / BLOCKED 和范围级阻断。不得通过选择模式改变准入结论，也不得让深度分析补造缺失规则。

## 4. 任务类型路由

`task_type` 表示本轮主要任务结果；复合请求另用可选 `task_sequence` 记录实际执行顺序，不新增任务类型枚举。

| task_type | 路由原则 |
|---|---|
| new_design | 基于本次需求首次建立设计基线，执行准入/感知及完整新设计 |
| revision | 修改既有设计基线；先识别变更影响集，只重做受影响 REQ/TMP/用例/覆盖及下游校验 |
| review | 只评审用户指定的已有产物，不自动生成或改写用例 |
| compression | 只做去重、归并和必要覆盖复核，不重跑完整需求分析 |
| tmp_only | 完成必要准入与需求分析，止于 TMP 交付 |
| export_only | 本轮唯一目标是校验既有基线并导出，不重做需求分析和用例设计 |

识别顺序：
1. 判断最终动作是否修改既有基线；修改既有基线归 `revision`，即使同时要求导出。
2. 仅检查质量、不要求修改，归 `review`；评审后明确要求修改时，主类型为 `revision`，`task_sequence` 写 `review → revision`。
3. 仅做压量归 `compression`；压量后还要求导出时，主类型仍为 `compression`，序列追加 `export_only`。
4. 仅导出已存在且已确认的基线才归 `export_only`；首次设计后的正常导出不属于 export_only。
5. 首次设计中出现疑点仍是 `new_design`；已交付设计收到澄清后更新原基线则是 `revision`。
6. 只交付 TMP 归 `tmp_only`。

复合任务按用户明确要求的顺序拆成 `task_sequence`，例如 `review → revision → export_only`。`task_type` 取其中主要的内容生产/修改任务；纯导出才使用 `export_only`。不得让后续导出覆盖前面的修订/压量意图。无既有基线时不得虚构 REVISION；基线须核验实际文件和稳定身份映射，不能只信进度标记。

设计模式只适用于实际需要需求分析/用例设计的步骤（new_design、revision、tmp_only）。纯 review、compression 或 export_only 且序列中不含设计任务时，`base_mode=not_applicable`，并说明原因；若复合序列包含设计任务，则按该设计步骤的实际影响范围选择模式。

## 5. 执行计划与质量底线

新设计在 work/intake_report.json 增加 routing 对象，示例：

~~~json
{
  "routing": {
    "contract_version": 1,
    "task_type": "new_design", "task_sequence": ["new_design"],
    "assessment": {
      "scope": "small", "complexity": "low", "input_quality": "high",
      "risk": "low", "confidence": "high", "signals": ["单模块、规则明确"]
    },
    "route": {
      "base_mode": "fast", "risk_overlay": "none", "risk_scopes": [],
      "rationale": ["范围小且规则明确"]
    },
    "execution_plan": {
      "requirement_perception": "compact",
      "business_testability": "required",
      "req_tmp_analysis": "compact",
      "functional_cases": "required",
      "e2e_cases": "conditional",
      "risk_analysis": "skipped",
      "coverage_check": "required",
      "semantic_review": "standard"
    },
    "constraints": {
      "preserve_traceability": true, "allow_assumption": false,
      "partial_blocking": true
    },
    "escalation_triggers": ["critical_rule_missing", "source_conflict"],
    "history": [],
    "usage": {
      "input_tokens": null, "output_tokens": null, "tool_calls": null,
      "elapsed_seconds": null, "rework_rounds": null
    }
  }
}
~~~

执行计划约束：
- fast：requirement_perception、req_tmp_analysis 仅可用 required / compact，不得 conditional 或 skipped。
- standard：requirement_perception、req_tmp_analysis 必须 required / compact，不得 skipped。
- deep：requirement_perception、req_tmp_analysis、semantic_review 必须分别为 required、required、deep；不能只把语义复核标签改为 deep 而仍执行浅层分析。
- new_design、revision：business_testability、functional_cases、coverage_check 必须 required，不能因 fast 模式跳过；tmp_only 按 §4 只要求 business_testability 与 coverage_check，并跳过 functional_cases / e2e_cases。
- e2e_cases、risk_analysis 按适用性使用 conditional / required / skipped；跳过时须有不适用依据。
- semantic_review 使用 standard / deep，不能跳过设计任务、review 或 compression 的语义复核；纯 export_only 仅做结构与导出校验，必须为 skipped。复合任务按各阶段分别执行，不把 review/compression 的语义复核要求传递给 export_only。
- constraints 固定为 preserve_traceability=true、allow_assumption=false、partial_blocking=true。
- 任何模式都必须保留来源忠实度、准入与可测试性、UNKNOWN/CONFLICT、局部阻断、必要功能用例、有效追溯、覆盖检查、语义复核、文件保护和诚实交付。快速模式只压缩重复解释、无关材料和不适用的深化分析。

## 5.1 对话框标准摘要

每次执行新设计的需求准入/感知后，必须在开始详细 TMP/用例设计前，于对话框输出以下固定结构。此摘要是面向用户的决策结果，不替代 `intake_report.json`，也不增加 Excel sheet。

**任务路由**

| 项目 | 判断 |
|---|---|
| 任务类型 | `NEW_DESIGN` / `REVISION` / `REVIEW` / `COMPRESSION` / `TMP_ONLY` / `EXPORT_ONLY` |
| 设计模式 | `FAST` / `STANDARD` / `DEEP`；不适用时说明原因 |
| 风险强化 | `启用` / `未启用`，与内部 `risk_enhanced` / `none` 对应 |

**评估维度**

| 维度 | 判断 |
|---|---|
| 需求规模 | `Small` / `Medium` / `Large` / `Unknown` |
| 业务复杂度 | `Low` / `Medium` / `High` / `Unknown` |
| 输入质量 | `High` / `Medium` / `Low` / `Unknown`，必要时附「局部待确认」等简短说明 |
| 业务风险 | `Low` / `Medium` / `High` / `Unknown` |
| 准入结论 | `PASS` / `PARTIAL_PASS` / `BLOCKED` |

摘要后用 1–3 句说明关键判断依据，并指出哪些范围可以继续、哪些范围待确认/局部阻断。对不适用的字段明确写「不适用」及原因，不得以空白或猜测代替。任务类型、模式和评估值必须与 routing / intake_report 保持一致；内部枚举采用 snake_case，面向用户展示采用上述大写/首字母大写形式。执行中若模式、风险强化或准入结论发生实质变化，应在对话中更新摘要并说明变化范围。

**示例（仅示范格式，不是默认值）：**

| 项目 | 判断 |
|---|---|
| 任务类型 | `NEW_DESIGN` |
| 设计模式 | `DEEP` |
| 风险强化 | 启用 |

| 评估维度 | 判断 |
|---|---|
| 需求规模 | Large |
| 业务复杂度 | High |
| 输入质量 | Medium，存在多处边界待澄清 |
| 业务风险 | High |
| 准入结论 | `PARTIAL_PASS` |

## 6. 动态升级与局部重算

发现关键规则缺失/冲突、新高风险行为、新对象/角色/状态迁移/规则分支、跨模块依赖、需求基线变化，或覆盖差集显示深度不足时，必须重新评估。

1. 更新同一份 intake_report.json.routing；在 history 追加 from_mode、to_mode、reason、affected_scopes、recomputed_stages；若风险覆盖层变化，同时记录 from_overlay、to_overlay 和 overlay_reason，保留原 usage 累计口径。
2. 只升级受影响范围和必要阶段；局部风险不要求无关模块全部重做。
3. 复用已验证的 REQ、TMP、用例和覆盖证据，只重算受影响依赖链及下游门禁。
4. 新增 UNKNOWN/CONFLICT 继续走局部阻断；不能用 deep 模式绕过准入。
5. 发现原路由过度投入时，可在不损失质量证据的前提下收敛后续工作。只有新证据证明原风险判断不再适用、受影响规则/操作已被明确排除或控制措施已被来源确认时，才可关闭/缩小风险强化；必须记录证据、变更范围和 overlay history。仅因用例已写完、风险低频或用户希望压量，不得关闭强化。

## 7. Token 成本与效果度量

不把使用 fast 直接等同于节省 Token。能获取真实宿主用量时记录输入/输出 Token；无法获取时记 null，不估算、不伪造。辅助记录工具调用、执行耗时和返工回合。

使用同一批可比需求对照旧流程与新流程，观察 Token、工具调用、执行时间、人工介入/返工、关键规则遗漏、覆盖缺陷、来源错误、独立评审质量分及关键失败。

核心指标是达到合格交付的实际成本，不是单纯 Token 最少。Token 降低但质量下降、关键门禁失败或人工返工增加，不视为优化成功。没有真实用量或可比基线时，只能报告尚未验证节省效果。

## 8. 兼容与迁移

- routing 是 intake report 的扩展字段；旧版报告可继续通过结构校验，但新设计必须生成该字段；一旦存在 routing，history 必须是数组，初始为空，发生升级时追加记录。
- 既有 decision 字段继续表示 PASS / PARTIAL_PASS / BLOCKED，不得改成路由对象。
- work/cases.json schema 与 Excel 输出契约不变；不增加用户工作簿 sheet。
- 现有准入、可测试性、风险深化、按需读取、工作流阶段及评测门禁继续有效；本规范统一其路由，不替代业务规则。


## 9. 决策契约闭环增强（contract v1 补充约束）

本节补充并收紧前述规则；与旧示例冲突时，以本节及 scripts/intake_contract.py 的可执行校验为准。

### 9.1 复合任务必须逐阶段执行

task_type 表示主要内容生产/修改任务，task_sequence 表示完整顺序。复合任务必须额外提供 stage_execution，每个阶段一条记录，顺序与 task_sequence 完全一致：

```json
{
  "task_type": "revision",
  "task_sequence": ["review", "revision"],
  "stage_execution": [
    {"task":"review","required_stages":["coverage_check","semantic_review"],"skipped_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]},
    {"task":"revision","required_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"],"skipped_stages":[]}
  ]
}
```

复合序列遵循有序组合规则：review 只能在首位，最多一个设计阶段（new_design / revision / tmp_only），compression 可跟在 new_design / revision / review 后，单阶段 export_only 可独立执行；复合序列中的 export_only 只能作为末阶段且必须跟在 revision 或 compression 后；tmp_only 不与其他阶段组合。典型序列包括 review → revision、review → compression、revision → compression → export_only、review → revision → compression → export_only、compression → export_only。task_type 按主要设计/修改任务确定。不得重复阶段、倒置阶段或用主任务覆盖子阶段门禁。每阶段的 required_stages / skipped_stages 必须与该阶段契约完全一致（校验器按精确集合比较，不接受子集），两者不得重叠。各阶段固定集合：new_design、revision 要求 requirement_perception、business_testability、req_tmp_analysis、functional_cases、coverage_check、semantic_review，跳过为空；tmp_only 要求 requirement_perception、business_testability、req_tmp_analysis、coverage_check、semantic_review，跳过 functional_cases、e2e_cases；review、compression 要求 coverage_check、semantic_review，跳过 requirement_perception、business_testability、req_tmp_analysis、functional_cases、e2e_cases、risk_analysis；export_only 要求 structural_validation、export_validation，跳过其余七个执行阶段名。export_only 阶段使用导出/结构校验门禁名，其余阶段使用 execution_plan 的阶段名。首次设计的正常导出仍属于 new_design 的交付，不伪装为 export_only。

### 9.2 设计评估与非设计任务隔离

只有序列中含 new_design、revision 或 tmp_only 时，才要求完整 assessment（scope、complexity、input_quality、risk、confidence、signals）。纯 review、compression、export_only 不强制提供需求评估；其 base_mode 必须为 not_applicable，设计专属执行阶段必须 skipped，不能为了填字段伪造评估。纯非设计任务的 risk_overlay 必须为 none。任务级 `BLOCKED` 且尚无可识别 REQ/TMP 范围时，不生成设计 routing，routing 字段可省略；一旦存在可识别范围，仍须按契约提供完整 routing。

### 9.3 准入、可测试性与范围强一致性

- 新设计/修订/TMP-only 的每个纳入 REQ 必须恰有一条 testability 记录；记录不得引用不存在的 REQ。
- TESTABLE 要求 preconditions、inputs_and_actions、expected_outcome、observable_evidence 全部为 KNOWN 或 NOT_APPLICABLE；NOT_APPLICABLE 表示该维度不适用（须在 testability 记录的 not_applicable_reasons 对象中为该维度提供非空理由），不得按缺失处理。非 NOT_APPLICABLE 维度不得填写对应理由。
- PARTIALLY_TESTABLE 必须至少有一个 KNOWN 维度与至少一个 UNKNOWN/CONFLICT 维度，并将阻断子范围写入 blocked_scopes；NOT_TESTABLE 必须至少有一个 UNKNOWN/CONFLICT 维度，提供阻断原因和匹配的 blocked scope。
- PASS 不允许存在 blocked_scopes、PARTIALLY_TESTABLE 或 NOT_TESTABLE；PARTIAL_PASS 必须同时存在阻断范围和至少一个独立可继续范围；BLOCKED 不允许存在可独立设计的 TESTABLE / PARTIALLY_TESTABLE 范围。
- source_check=BLOCKED 只能对应 decision=BLOCKED；source_check=PARTIAL 对应 PARTIAL_PASS。若来源部分不可用但不影响本次范围，应明确排除该来源，不把它计入本次准入范围。
- 与 cases.json 联检时，所有 REQ 的 testability 覆盖必须完整；TMP、用例和风险范围中的关联值必须是字符串且引用真实对象。

### 9.4 风险等级与业务后果分开判断

风险触发不仅看 risk 枚举。Medium 风险下，若出现 high_consequence_behavior、irreversible_operation、difficult_recovery 或 critical_money_permission_data，仍必须启用 risk_enhanced。High / Unknown 风险对设计任务始终要求强化。Low / Medium 且无上述后果信号时，不因标签本身自动全局深化。

### 9.5 风险强化必须映射到范围级执行

启用风险强化时，除 risk_scopes 外必须提供 scope_execution，且 scope_id 集合与 risk_scopes 完全相同、无重复。每个范围必须明确 analysis_depth=deep、risk_analysis=required、semantic_review=deep。风险范围必须引用真实 REQ/TMP；未强化范围继续使用基础模式，不得因为全局 execution_plan 的 semantic_review=deep 而宣称所有范围都执行了深度分析。Agent 必须按 scope_execution 实际分配分析，不得只写标签。

### 9.6 路由转换是状态迁移，不是字段覆盖

每条 history 必须包含有效 from_mode / to_mode、reason、非空 affected_scopes、非空 recomputed_stages。连续记录的 from_mode 必须等于上一条 to_mode，当前 route 必须等于最后一条 to_mode。模式降级必须有新证据；风险强化关闭必须同时提供 overlay_reason 与 evidence。每次转换还必须计算业务依赖闭包、执行受影响阶段、使旧校验/覆盖证据失效，并在语义回归、结构校验和重新封存后才恢复 VALIDATED / EXPORTED。history 是审计记录，不是重新执行的替代品。

## 9. v1.11 需求侧任务与组合序列契约

本节是 v1.11 新增任务类型与组合语法的唯一补充定义；与旧版任务类型表冲突时，以本节为准。契约阶段仍使用既有 `STAGE_KEYS`，工作流展示别名 `3R` 不进入阶段枚举。

### 9.1 新增任务类型

| task_type | 目标 | 必须阶段 | 禁止行为 |
|---|---|---|---|
| `requirement_quality_analysis` | 独立评估需求材料质量、业务可测试性、阻断范围与风险信号 | `requirement_perception`、`business_testability`、`coverage_check` | 不生成 TMP/用例，不改 `work/cases.json)，不导出 Excel |
| `requirement_review` | 对需求文档逐条评审并输出编号意见、影响与待确认项 | `requirement_perception`、`business_testability`、`coverage_check`、`semantic_review` | 不生成用例，不改 `work/cases.json)，不导出 Excel |

需求侧任务允许写入需求质量报告、需求评审报告、`intake_report.json` 的 routing/intent 及按 run_id 隔离的不可变报告快照；不得写入 cases 基线、用例设计检查点、Excel 或在线表格。需求侧任务的 `base_mode=not_applicable`、`risk_overlay=none`；需求风险作为报告内容，不等同于设计阶段风险强化。

### 9.2 合法组合语法

```text
A := requirement_review | requirement_quality_analysis
单任务 := A | new_design | revision | review | compression | tmp_only | export_only
新增分析复合链 := A new_design | A revision | A revision compression | A revision compression export_only
既有复合链 := review revision | review revision compression export_only | review compression
             | new_design compression | revision compression | revision compression export_only
合法任务序列 := 单任务 | 新增分析复合链 | 既有复合链
```

分析任务只能是唯一首阶段；后续必须是一个 `new_design` 或 `revision`。分析后接 `new_design` 时序列结束；分析后接 `revision` 时允许 `compression`，并可再接末位 `export_only`。分析任务不得直接进入压量或导出。禁止 `review→revision→compression`、`review→compression→export_only`、`new_design→compression→export_only`、`A→new_design→compression` 与 `A→revision→export_only`。

`task_type` 主任务优先级：`revision`、`new_design`、`tmp_only`、`compression`、`review`、`export_only`、`requirement_review`、`requirement_quality_analysis`。复合任务必须提供与 `task_sequence` 等长、同序的 `stage_execution`；每项 required/skipped 集合必须与任务精确契约相等。单任务禁止携带 `stage_execution`。

### 9.3 阶段键映射

`3R` 是需求评审工作流展示宏阶段，唯一映射到契约键 `semantic_review`。不得将 `3R` 写入 `required_stages`、`skipped_stages`、`execution_plan` 或产物传递边。需求评审与用例评审共用 `semantic_review`，由 task_type、输入对象和产物类型区分。

### 9.4 需求侧输出边界

- `requirement_quality_analysis` 输出结构化质量分档、可测试性结论、blocked scopes 与风险信号。
- `requirement_review` 输出稳定编号的逐条问题、依据、影响、建议与待确认项。
- 复合任务的需求侧报告写入 `work/artifacts/<routing.run_id>/`，成功落盘后再登记 `progress.json.artifacts`；单任务报告写入 `work/` 普通交付路径，不创建 progress。
- 需求侧报告被后续设计/修订消费时，必须通过 routing 根节点 `artifacts_passing[]` 声明来源、目标阶段、稳定 artifact key、消费槽位和指纹，不允许靠文件名猜测或引用可变路径。


## 10. v1.11 双信号意图识别与消歧

新任务执行时同时读取**用户指令信号**（动作 + 作用对象）与**材料信号**（需求文档、已有用例/基线、变更说明、评审意见、材料缺失），不得仅凭关键词或最终动作反推任务类型。

判定边界：
- 需求文档 + “分析质量/能不能测” → `requirement_quality_analysis`。
- 需求文档 + “评审需求/找需求问题” → `requirement_review`。
- 需求文档 + “设计用例” → `new_design`。
- 已有用例/基线 + “检查” → `review`；已有基线 + “修改” → `revision`。
- 指令信号与材料信号矛盾，或必需材料缺失 → 先向用户确认一次；确认前不进入设计，不默认 `new_design`，不虚构材料内容或评估结果。

新任务的 `intake_report.json` 可带可选 `intent` 对象；旧报告无此字段仍保持兼容。结构如下：

```json
{
  "instruction_signals": ["评审需求", "需求文档"],
  "material_type": "requirement_document",
  "disambiguation": {
    "required": false,
    "status": "not_required"
  }
}
```

`instruction_signals` 必须为非空字符串数组；`material_type` 为非空字符串，推荐值：`requirement_document`、`existing_cases`、`mixed`、`none`、`unknown`。若存在 `disambiguation`，必须声明 `required` 布尔值与 `status`（`not_required` / `pending` / `confirmed`）。`required=true` 时必须有 `reason` 和单一、明确的 `question`；`pending` 不得同时生成 routing；`confirmed` 必须有 `user_confirmation` 原文或等价的用户确认记录。该字段是证据，不是让模型自行宣称已确认。

`intent` 为可选扩展字段，`validate_intent()` 校验其结构；无字段的旧报告不受影响。消歧待确认时可输出 `decision=BLOCKED` 与问题，不得创建用例基线或 Excel。
