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
