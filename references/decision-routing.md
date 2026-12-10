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
| deep 深度设计 | 复杂度 high；或大规模需求存在显著规则分支、状态关系或跨模块依赖；或多个复杂因素共同出现 | 深化规则关系、状态/异常/边界/组合、跨模块链路和逐格覆盖证据 |

规模 large 单独不能触发 deep；大需求若规则简单、对象独立、风险低，优先 standard 并按模块组织。

风险强化独立叠加：
- risk_overlay = risk_enhanced：风险 high 时必须启用；涉及资金、权限、核心状态、隐私/安全、数据丢失或不可逆操作时，结合失败后果判断并启用。
- risk_overlay = none：风险 low/medium 且无必须强化的风险范围时使用。
- 风险强化不替代基础模式，可与 fast、standard、deep 叠加。
- 关键词只提示复核，不能仅凭关键词自动判高风险；也不能因需求短或未出现关键词忽略已知严重后果。

输入质量低、存在冲突或局部缺失时，按准入规则执行 PARTIAL_PASS / BLOCKED 和范围级阻断。不得通过选择模式改变准入结论，也不得让深度分析补造缺失规则。

## 4. 任务类型路由

| task_type | 路由原则 |
|---|---|
| new_design | 准入/感知与决策后，按 fast/standard/deep 执行新设计 |
| revision | 识别变更影响集，只重做受影响 REQ/TMP/用例/覆盖及下游校验 |
| review | 只执行用户指定的评审范围，不自动生成或改写整套用例 |
| compression | 只做去重、归并和必要覆盖复核，不重跑完整需求分析 |
| tmp_only | 完成必要准入与需求分析，止于 TMP 交付 |
| export_only | 校验既有结构化基线并导出，不重做需求分析和用例设计 |

任务类型优先级来自用户明确意图；不得把修订/导出误路由为新设计。复用旧产物前必须核验实际文件和基线，不能只相信进度标记。

## 5. 执行计划与质量底线

新设计在 work/intake_report.json 增加 routing 对象，示例：

~~~json
{
  "routing": {
    "contract_version": 1,
    "task_type": "new_design",
    "assessment": {
      "scope": "small", "complexity": "low", "input_quality": "high",
      "risk": "low", "confidence": "high", "signals": ["单模块、规则明确"]
    },
    "route": {
      "base_mode": "fast", "risk_overlay": "none",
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
- fast：requirement_perception、req_tmp_analysis 可用 compact / required，不得 skipped。
- standard：requirement_perception、req_tmp_analysis 必须 required / compact，不得 skipped。
- deep：requirement_perception、req_tmp_analysis、semantic_review 必须分别为 required、required、deep；不能只把语义复核标签改为 deep 而仍执行浅层分析。
- business_testability、functional_cases、coverage_check 必须 required，不能因 fast 模式跳过。
- e2e_cases、risk_analysis 按适用性使用 conditional / required / skipped；跳过时须有不适用依据。
- semantic_review 使用 standard / deep，不能跳过。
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

1. 更新同一份 intake_report.json.routing；在 history 追加 from_mode、to_mode、reason、affected_scopes、recomputed_stages，保留原 usage 累计口径。
2. 只升级受影响范围和必要阶段；局部风险不要求无关模块全部重做。
3. 复用已验证的 REQ、TMP、用例和覆盖证据，只重算受影响依赖链及下游门禁。
4. 新增 UNKNOWN/CONFLICT 继续走局部阻断；不能用 deep 模式绕过准入。
5. 发现原路由过度投入时，可在不损失质量证据的前提下收敛后续工作。

## 7. Token 成本与效果度量

不把使用 fast 直接等同于节省 Token。能获取真实宿主用量时记录输入/输出 Token；无法获取时记 null，不估算、不伪造。辅助记录工具调用、执行耗时和返工回合。

使用同一批可比需求对照旧流程与新流程，观察 Token、工具调用、执行时间、人工介入/返工、关键规则遗漏、覆盖缺陷、来源错误、独立评审质量分及关键失败。

核心指标是达到合格交付的实际成本，不是单纯 Token 最少。Token 降低但质量下降、关键门禁失败或人工返工增加，不视为优化成功。没有真实用量或可比基线时，只能报告尚未验证节省效果。

## 8. 兼容与迁移

- routing 是 intake report 的扩展字段；旧版报告可继续通过结构校验，但新设计必须生成该字段；一旦存在 routing，history 必须是数组，初始为空，发生升级时追加记录。
- 既有 decision 字段继续表示 PASS / PARTIAL_PASS / BLOCKED，不得改成路由对象。
- work/cases.json schema 与 Excel 输出契约不变；不增加用户工作簿 sheet。
- 现有准入、可测试性、风险深化、按需读取、工作流阶段及评测门禁继续有效；本规范统一其路由，不替代业务规则。
