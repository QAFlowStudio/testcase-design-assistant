# SDD：Testcase Design Assistant 能力增强与工程优化方案

> 文档类型：Solution Design Document（解决方案设计文档）  
> 版本：v1.11 ｜ 日期：2026-12-11  
> 目标分支：`review/v1.10-binary-gate-fixes`（从 `main @ 48e8c21dfa9abea246babb2e51fdc5eaf922731f` 创建）；该分支先用于修订设计/规则未通过项，双轨 10/10 后才允许在同一分支开始实现；`main` 仅作只读基线，不直接提交或合并。  
> 评估基准：`main @ 48e8c21dfa9abea246babb2e51fdc5eaf922731f`（2026-12-11 只读复核）；Skill 源版本 3.9.0。GitHub Actions `Validate skill` run #404（run id `48507231085`）已重跑，7/7 jobs 全部成功（[run #404](https://github.com/QAFlowStudio/testcase-design-assistant/actions/runs/48507231085)）。独立评审修复分支 `review/v1.10-binary-gate-fixes` 已从该 main 基线创建；此操作不代表设计/规则评分已通过，也不授权在双轨满分前开始功能实现。  
> 证据来源：`README.md`、`SKILL.md`、`CAPABILITY-ASSESSMENT.md`、`evals/README.md`、`references/{decision-routing,codex-workflow,codex-runtime,claude-code-runtime,field-spec}.md`、`templates/`、`scripts/` 目录与关键脚本实读。本文结论均来自对上述文件的实读，不引入未验证假设。
>
> v1.1 变更：新增第 4 章「现有任务路由流程分析」与第 5 章「多任务意图识别与路径路由能力设计」，落地用户提出的「输入指令理解 → 任务分类 → 专业分析 → 路径路由 → 结果输出」能力；其余章节编号顺延并补充对应方案、路线图与验收项。
>
> v1.2 变更：新增第 7 章「对现有流程的影响分析」，逐节点标注已实现 / 新增 / 改造，评估对规范、契约脚本、产物、评测与文档的影响面及回归风险；配套流程图以颜色区分已实现与新增能力。
>
> v1.3 变更：新增第 6 章「模板解耦与客户定制模板能力设计」，把默认九列模板从流程与脚本中抽离为声明式模板契约（Template Profile），使流程与客户模板解耦；原第 6～11 章顺延为第 7～12 章，并在影响分析、解决方案、路线图、验收与附录中补充模板相关项。配套流程图新增模板解耦分支。
>
> v1.4 变更：新增第 12 章「场景化端到端工作流与路由复杂度匹配分析」，枚举 24 个场景（SC-01～SC-24）并逐组给出"输入→阶段→输出"工作流，重点分析路由与任务复杂度的匹配（过度投入/投入不足风险、可执行检查清单）并给出效率提升杠杆；原附录顺延为第 13 章。图 12-1 展示从输入到输出的路由决策。
>
> v1.5 变更：新增第 13 章「优化方案设计：改动相互影响、任务排序与满分验收口径」。建立全改动项相互影响矩阵（依赖 / 文件冲突 / 促进 / 门槛四类关系）、识别 4 个共享文件冲突点、给出按拓扑排序的 6 波次执行顺序，并确立"设计 + 规则双轨 10 分满分、实践不评分仅留证"的验收口径；原附录顺延为第 14 章。图 13-1 为改动依赖与波次图。
>
> v1.5.1 变更（范围澄清）：明确本 Skill 的既定宿主边界为 **Codex / Claude Code**，不支持其他宿主（含 WorkBuddy）是产品边界而非缺陷。据此移除原 W 系列（WorkBuddy 适配缺口）问题项及其在路线图、验收、影响分析、第 13 章中的所有引用；全文从"面向 WorkBuddy 适配"改为"能力增强与工程优化"。问题清单由五类收敛为四类（CAP / G / R / T）。
>
> v1.5.2 变更：新增第 13.10 节「规则边界与定义明确性专项」。诚实标注先前分析对该维度仅部分识别（散见 R1/R2/R4、T1/T2/T4、CAP-09、G2 与 §12 深度纪律），现系统梳理 7 项规则边界问题（BD-1～7）与 7 项定义不明确问题（DF-1～7），逐项给出解决方案、落地载体与纳入规则轨的验收判据。
>
> v1.5.3 变更：新增第 13.11 节「多轮执行的产物识别与复用」。基于对 `references/agent-execution-contract.md` 的实读，确认"同一任务跨会话恢复 + 未受影响范围复用 + 指纹新鲜度失效"在现有契约中**已完整实现**，是既有能力而非缺口；同时指出复合任务间"前序产物识别与消费"契约尚未定义，给出 artifacts_passing 方案。
>
> **v1.6 变更（独立评审修订，本次）**：针对独立评审给出的 7.5/10「暂不达标」结论，逐项解决 4 项阻断问题并落实全部 P1/P2。基于对 `scripts/intake_contract.py`、`references/decision-routing.md`、`references/agent-execution-contract.md`、`references/field-spec.md` 的重新实读，新增第 14 章「阻断问题修订与达标复核」：① 给出两个新 task_type 的完整复合组合规则、合法序列、主任务判定与精确 required/skipped 集合（对齐 `_sequence_errors()` 与 `validate_routing()` 的真实实现）；② 明确单任务/复合任务的 `stage_execution` 契约结构；③ 建立跨任务产物传递的六要素闭环并修复 §7.3/§13.11 对 `progress.json` 的矛盾；④ 把 Template Profile 补到可实现程度（IR 映射、逐步骤行规则、冲突优先级、版本兼容、失败回退、默认零回归完整行为清单）；⑤ 落实 confidence/risk=unknown 判据、只读文件集合、EVAL-32～35 场景契约、CAP-06 映射表责任、版本元数据与目标分支。修订以"补丁 + 唯一来源"方式覆盖前文冲突表述，不改第 5/6/12 章的合理架构主线。
>
> **v1.7 变更（第二轮评审修订，本次）**：针对独立评审给出的 8.5/10「暂未达标」结论，只做五项针对性修订、不新增架构章节。① 统一 `requirement_quality_analysis` 的 `semantic_review` 定义（三个口径合一）；② 统一 `artifacts_passing` 字段路径为 routing 根节点唯一权威位置，并把 SC-21 样例补全六要素；③ 完善 Template Profile 映射模型（`ir_binding` 多来源、`row_scope` 条件值、统一 step/content 语义 key 词表）；④ 把新增任务的合法组合从"部分样例"改为**完整白名单**；⑤ 同步 §13.5/§13.6 评分标准、§13.4 波次安排、§5.7 与 §12.2 旧口径，使全章只保留一套有效定义。

> **v1.8 变更（第三轮评审修订，本次）**：针对第三轮评审指出的组合语法与手工白名单不一致、跨任务产物边缺少消费目标、Template Profile 映射求值不完整、版本元数据残留及风险规则适用范围不清等问题，进行五项定向修订。① 组合语法作为唯一权威，合法序列由测试程序确定性生成；② 分析任务的语义复核按子类型分别定义；③ `artifacts_passing[]` 补齐来源/目标任务与阶段定位；④ Template Profile 明确映射求值顺序、空值处理与行作用域常量；⑤ 增补 `template_schema_version`、修正版本标记，并区分需求侧风险报告与设计侧风险强化。
> **v1.9 变更（第四轮评审修订，本次）**：针对 v1.8 的三项问题进行定向修订，不扩大架构范围。① 恢复 §14.1.1 中当前基线契约的精确事实表，明确其与目标扩展契约的边界；② 收紧 §14.1.3 组合语法，保留原有合法组合并禁止未经论证的 `new_design → compression → export_only`、`review → compression → export_only` 行为扩张；分析链按设计任务类型分别约束后续步骤；③ 统一 §14.3.2 的 `from_stage` 示例，表格、JSON 与验收样例均以 `semantic_review` 作为需求评审产物的来源阶段。
> **v1.10 变更（第五轮收敛，本次）**：在 v1.9 基础上补齐实施级闭环：① 区分逻辑 `progress.task_id` 与执行 `routing.run_id`，为不可变快照提供真正唯一的运行目录；② 为 `artifacts_passing[]` 增加 `producer_run_id`，并为 `source_manifest` 增加 `source_kind` / `source_edge_ref`，递归校验上游规则、来源和内容指纹，形成无环依赖闭包；③ 扩展规则指纹清单到实际角色文件、规范文件与校验脚本，模板 Profile 使用独立 snapshot 指纹；④ 对齐 `progress_contract.py` 现有扩展字段与路径校验行为，明确产物原子写入后再登记；⑤ 补充模板 legacy bootstrap、继承阻断、导出预检、CI 准入与双轨独立评分门槛。
> **v1.11 变更（独立二元复核修订，本次）**：在 v1.10 基础上只修复四项未通过点，并调整评审分支的先后顺序：① 将“评审修复分支创建”与“功能实现准入”分离，允许在最新 main CI 全绿后先创建隔离分支，再进行双轨独立复核；双轨未达 10/10 仍禁止功能实现；② RU2/RU3 拆分为分支前可评审的规格完整性判据与实现后的可执行证据门禁，消除对未来波次产物的循环依赖；③ 明确工作流展示阶段 `3R` 映射到契约阶段键 `semantic_review`，补齐阶段集合与路由映射；④ 为 `row_rules` 增加机器可读 Schema / 规则类型 / 默认示例，为 `template_snapshot.content_fingerprint` 定义 JCS 规范化哈希、快照内容范围与失效规则。

---

## 1. 背景与目标

### 1.1 背景

- 本 Skill 已具备较完整的工程契约（成熟度 **L3**），宿主支持范围明确固定为 **Codex** 与 **Claude Code** 两位。
- **宿主边界（既定）**：仅支持 Codex / Claude Code。不支持其他宿主（含 WorkBuddy）是产品定位，不是问题、不在优化范围内。
- 仓库自带的 `CAPABILITY-ASSESSMENT.md` 明确指出：真实 Agent 行为成熟度仅 **L1（待验证）**，共梳理出 11 项 CAP 改进项（CAP-01～CAP-11）。
- 现有任务路由以「最终动作反推」识别 task_type，缺少显式的**输入指令意图理解层**，且**没有独立的「需求质量分析 / 需求文档评审」任务类型**——需求质量判断被内嵌在 new_design 的阶段 0，用户只要求分析需求质量时缺少对应路径与输出物。
- **默认九列模板与交付流程强耦合**：九列布局同时写死在 `SKILL.md` 交付底线、`field-spec.md` §1、`templates/default-case-layout.md`、`templates/default-testcase-template.csv` 与 `scripts/build_testcase_workbook.py` 中；客户模板只是 `field-spec.md` §9 里一个能力受限的割裂分支（仅表头照搬、wide 一行一用例、不复制样式/公式/验证）。缺少统一模板抽象，导致「默认模板」成为流程的一等公民，客户定制模板难以扩展。

### 1.2 本文档目标

1. 系统梳理现状问题，形成可追溯的问题清单。
2. 分析现有任务路由流程，设计「输入指令理解 → 任务分类 → 专业分析 → 路径路由 → 结果输出」的多任务意图识别能力（第 4、5 章）。
3. 设计模板与流程解耦方案，使默认模板可插拔、客户定制模板可接入（第 6 章）。
4. 为每个问题给出可落地的解决方案与验收标准。
5. 规划分阶段优化方向与路线图，明确优先级与依赖关系。
6. 设计改动相互影响矩阵与拓扑执行顺序，确立"设计 / 规则 10 分满分、实践不评分仅留证"的验收口径（第 13 章）。
7. 系统梳理规则边界与定义不明确问题，逐项给出边界定义与解决方案（第 13.10 节）。

### 1.3 范围边界

- 本文档**不修改 `SKILL.md` 行为规则**，不改动契约脚本与 EVAL 场景，仅作为方案基线；新增能力以设计形式呈现，落地改动列入第 5.9、6.9 节清单，待授权后另行实施。
- 不执行真实 Agent 行为评测，不宣称 L4/L5。
- 不声称已写入任何在线表格。
- 模板解耦以「默认行为零回归」为硬约束：内置默认模板的输出须与现状一致。

---

## 2. 现状梳理

### 2.1 能力基线（摘自 CAPABILITY-ASSESSMENT.md）

| 项目             | 当前值                                                             |
| -------------- | --------------------------------------------------------------- |
| 工程契约成熟度        | L3（规范 + 实现 + 契约测试 + CI 闭环）                                      |
| 真实 Agent 行为成熟度 | L1（EVAL-01～31 已定义，无完整真实运行结果）                                    |
| 评估基准 commit    | `48e8c21dfa9abea246babb2e51fdc5eaf922731f`（main，2026-12-11） |
| 当前 main commit | `48e8c21dfa9abea246babb2e51fdc5eaf922731f`（与评估基线一致） |
| 自动化 CI         | Run #404，7/7 jobs 成功                                             |
| 总体判断           | 工程契约较成熟，真实 Agent 行为证据不足，不可宣称 L4/L5                              |

### 2.2 仓库结构（实读）

- 顶层文档：`SKILL.md`、`README.md`、`CAPABILITY-ASSESSMENT.md`、`CHANGELOG.md`、`CONTRIBUTING.md`、`LICENSE.txt`、`RELEASE_FILES.txt`。
- 目录：`.github`、`agents`、`assets`、`evals`、`examples`、`provenance`、`references`、`scripts`、`templates`。
- 宿主运行说明：仅 `references/codex-runtime.md` 与 `references/claude-code-runtime.md`。
- 脚本：`scripts/` 下 23 个 Python 脚本，覆盖生成、校验、评测汇总、迁移与自测，仅依赖标准库。
- 模板目录（实读）：`default-case-layout.md`（默认九列布局规范）、`default-testcase-template.csv`（默认模板样例）、`mindmap-outline-template.md`、`red-team-template.csv`、`requirements-template.csv`、`review-record-template.md`、`tmp-template.csv`。

---

## 3. 问题清单

分四类：**A. Skill 自身能力短板（CAP 系列，源自能力评估）**；**B. 治理类问题（G 系列）**；**C. 任务路由与意图识别缺口（R 系列，v1.1 新增）**；**D. 模板耦合与客户定制缺口（T 系列，v1.3 新增）**。

> 宿主说明：本 Skill 仅支持 Codex / Claude Code，这是既定边界。不支持其他宿主（含 WorkBuddy）不构成问题，故不设适配类问题项。

### 3.1 A 类：Skill 自身能力短板（CAP 系列）

**P1 — 优先补齐**

| 编号     | 问题                 | 完成标准（摘自能力评估）                                                                     |
| ------ | ------------------ | -------------------------------------------------------------------------------- |
| CAP-01 | 完整 Agent 行为评测缺失    | 31 场景真实运行，固定 commit/宿主/权限，独立评审达发布门槛，关键失败为零                                       |
| CAP-02 | 复合路由与状态转换行为未验证     | 覆盖 review→revision、revision→compression→export、局部风险升级/收敛，检查阶段产物而非只看 routing JSON |
| CAP-03 | 局部阻断依赖闭包未做真实复杂样本验证 | 多模块/多对象/共享前置样本，逐项核对 blocked scopes 与导出隔离                                         |
| CAP-04 | 目标宿主端到端冒烟不足        | 对每个声明宿主验证安装发现、显式/自然语言调用、渐进加载、工具权限、Python 命令与文件交付，留存证据                            |

**P2 — 重要增强**

| 编号     | 问题              | 完成标准                                                    |
| ------ | --------------- | ------------------------------------------------------- |
| CAP-05 | 质量与成本基线未建立      | 采集 token/工具调用/耗时/返工/质量分，按复杂度分层，不以 token 下降单独判定优化        |
| CAP-06 | 端到端依赖图/契约映射检查缺失 | 建立「能力/规则 → 规范 → 实现脚本 → 回归测试 → EVAL 场景」映射，检查缺实现/缺测试/引用失效 |
| CAP-07 | 真实修订长链路评测不足     | 覆盖历史迁移、连续两轮澄清、拆分/合并、编号变化、校验失效与失败恢复                      |
| CAP-08 | 评测结果版本化与趋势比较缺失  | 每次评测记录 commit/模型/宿主/维度分/关键失败/成本，支持跨版本差异且不覆盖原始结果         |

**P3 — 后续优化**

| 编号     | 问题          | 目标                                      |
| ------ | ----------- | --------------------------------------- |
| CAP-09 | 规范重复与唯一来源漂移 | 检测 SKILL / references / 角色文档间规则冲突或重复维护  |
| CAP-10 | 真实业务样本覆盖面不足 | 增加不同业务域/需求质量/复杂度的脱敏样本，避免对固定场景过拟合        |
| CAP-11 | 交付兼容性矩阵缺失   | 建立 Excel 模板/操作系统/中文路径/文件占用/在线表格权限的可复现证据 |

### 3.2 B 类：治理问题

| 编号 | 问题           | 说明                                                    |
| -- | ------------ | ----------------------------------------------------- |
| G1 | 能力评估基线过期     | 评估基准 `6b5b673` 已落后于当前 main `48e8c21`，其自身更新规则要求基线变化后同步 |
| G2 | 文档与实现一致性依赖人工 | 跨文件漂移主要靠人工审查发现，对应 CAP-06 / CAP-09                     |

### 3.3 C 类：任务路由与意图识别缺口（v1.1 新增）

| 编号 | 问题                        | 证据                                                                                                                                                  |
| -- | ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1 | 无显式意图识别层                  | 任务识别是「按最终动作反推」（decision-routing §4 六条顺序），非以用户指令 + 输入材料为驱动的意图理解；模糊指令易默认落到 new_design                                                                 |
| R2 | 缺独立的「需求质量分析 / 需求文档评审」任务类型 | 现有 task_type 仅 new_design / revision / review / compression / tmp_only / export_only；`review` 定义为"评审已有用例产物"（阶段 3–4），需求质量判断内嵌于 new_design 阶段 0，无独立路径 |
| R3 | 需求侧任务无标准输出物               | new_design/revision 输出 Excel、review 输出评审意见，但需求质量分析/需求文档评审无定义输出契约                                                                                    |
| R4 | 「任务 → 专业分析 → 输出」映射分散      | 专业分析规则散落在 requirement-intake、design-standard、coverage-checks、quality-gates 等文件，无集中映射，新增任务时易漏配                                                       |
| R5 | 路径路由表未覆盖需求侧请求             | codex-workflow「路由」表列 8 种请求，均未含"仅分析需求质量/评审需求文档"类请求                                                                                                   |


### 3.4 D 类：模板耦合与客户定制缺口（v1.3 新增）

| 编号 | 问题                   | 证据                                                                                                                                                                              |
| -- | -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| T1 | 默认九列布局多处硬编码，规范唯一来源漂移 | 同一布局写在 `SKILL.md` 交付底线、`field-spec.md` §1、`templates/default-case-layout.md`、`templates/default-testcase-template.csv`、`scripts/build_testcase_workbook.py`；改一处需同步多处（对应 CAP-09） |
| T2 | 客户模板是割裂的第二分支，能力受限    | `field-spec.md` §9 仅支持"表头照搬 + wide 一行一用例"，明确"不复制样式/合并/公式/原验证/辅助 sheet，与内置九列是两个明确分支，支持范围保持不变"；无统一模板抽象，无法承载客户专属列、状态词、多布局                                                          |
| T3 | 模板选择与交付流程强耦合         | `SKILL.md` 执行规则 1 把"模板选填/用内置"内嵌于主流程；阶段 6 交付直接调用默认布局生成脚本，模板选择逻辑无独立层                                                                                                              |
| T4 | 校验脚本依赖固定列位置          | 执行结果固定 H 列、主表固定 A–I，`design_validation.py` / `validation_contract.py` / `proofread.py` 按列位置检查；客户模板换列序即失效                                                                        |
| T5 | 缺客户级模板沉淀与复用机制        | 无模板注册表 / profile 目录；客户模板只能每次随任务文件提供，无法按客户 profile 复用                                                                                                                            |

---

## 4. 现有任务路由流程分析

本章回答"现有流程是什么、为什么需要加新设计"，全部基于 `decision-routing.md` 与 `codex-workflow.md` 实读。

### 4.1 现有任务识别机制

- **入口**：`SKILL.md` 执行规则 1 + `decision-routing.md` §4。主代理在阶段 0 的一次准入/感知中，同时收集四维信号并选择路由。
- **task_type 六类**：`new_design`（首次设计）、`revision`（改既有基线）、`review`（只评审已有产物）、`compression`（去重压量）、`tmp_only`（只出 TMP）、`export_only`（只校验导出）。
- **识别顺序**（§4）：①改基线→revision；②只检查不改→review（评审后要求改则序列为 review→revision）；③只压量→compression；④导出已确认基线→export_only；⑤交付 TMP→tmp_only；⑥其余→new_design。
- **复合任务**：用 `task_sequence` + `stage_execution` 表达，有序组合规则见 §9.1（review 只能首位、export_only 只能末位、最多一个设计阶段等）。
- **设计深度**：四维评估（scope / complexity / input_quality / risk）+ confidence，选择 fast / standard / deep 与 risk_overlay，写入 `work/intake_report.json.routing`，并在对话框输出固定摘要（§5.1）。

### 4.2 现有阶段路径表（摘自 codex-workflow.md「路由」）

| 请求          | 阶段序列                                      |
| ----------- | ----------------------------------------- |
| 根据需求设计（含模板） | 0 → 1 → 2A → 2B → 2C → 6 → 7              |
| 按意见修订已有用例   | 0 → 5 → 6 → 7（按需补 TMP）                    |
| 仅更换交付位置/导出  | 0 → 6 → 7                                 |
| 明确要求评审用例    | 0 → 3 → 4 → 7（不自动改写）                      |
| 设计并评审、修订    | 0 → 1 → 2A → 2B → 2C → 3 → 4 → 5 → 6 → 7  |
| 只设计 TMP     | 0 → 1 → 7                                 |
| 首次设计中的疑点    | 0 → 1 → 2A → 2B → 2C → 6 → 7（疑点进 pending） |
| 对已交付设计补充答复  | 0 → 受影响 1/2A/2B/2C → 6 → 7                |
| 去重归并压量      | 0 → 2C → 6 → 7                            |

阶段职责：0 准入/感知/路由；1 需求与 TMP；2A/2B/2C 功能用例/E2E/归并；3 评审（产品/研发/QA）；4 意见汇总；5 按意见修订；6 交付；7 汇编。3–5 仅在用户明确要求评审/修订时启用。

### 4.3 与设计目标的差距

用户的目标链路是：**输入指令理解 → 任务分类 → 专业分析 → 按任务走路径 → 输出结果**。对照现状：

1. **"输入指令理解"缺位**：现有从"最终动作"反推 task_type，没有以输入指令（动词+对象）与输入材料类型（需求文档 / 已有用例 / 变更说明 / 评审意见）为双信号的显式意图识别层；指令模糊时无消歧规则，默认倾向 new_design。
2. **任务分类不覆盖需求侧**：用户明确列出「需求文档评审、测试用例设计、测试用例修订、review、需求质量分析」；现有 `review` 只评审用例产物，**需求质量分析/需求文档评审无对应 task_type**。
3. **专业分析无集中映射**：四类任务各要做什么专业分析散落多处，新增任务容易漏配分析动作与门禁。
4. **输出契约不齐**：需求侧两类任务没有标准输出物与交付门禁。
5. **路径表未扩展**：新增任务缺少对应阶段序列与 `stage_execution` 契约定义。

---

## 5. 多任务意图识别与路径路由能力设计（核心新增）

### 5.1 设计目标与原则

在**不破坏现有契约**（task_type 六类、四维评估、stage_execution、质量门禁、唯一基线 `work/cases.json`）的前提下，增加一层"意图识别 → 任务分类"，并把需求侧任务纳入任务目录，使每条路径都有明确的专业分析与输出物。

原则：

- **增量扩展，不重写**：保留现有六类 task_type 与阶段编号，新增枚举值与路径，旧输入行为不变。
- **双信号判定**：意图 = 用户指令信号 × 输入材料类型，二者共同决定任务，避免仅凭关键词误判。
- **不猜测**：材料缺失或意图冲突时先确认一次，不默认 new_design；确认后写入 routing 依据。
- **单一基线**：需求侧任务只读需求材料，不创建竞争性用例基线；设计类任务仍以 `work/cases.json` 为唯一基线。

### 5.2 意图识别层（理解输入指令）

**双信号**：

- 指令信号：动作动词（分析 / 评审 / 设计 / 修改 / 检查 / 去重 / 导出）+ 作用对象（需求 / 用例 / 质量 / 变更）。
- 材料信号：需求文档、已有用例（Excel/JSON）、变更说明、评审意见、已有基线。

**意图信号 → 任务判定表**：

| 用户指令信号（示例）                      | 输入材料                  | 判定任务                               |
| ------------------------------- | --------------------- | ---------------------------------- |
| "分析需求质量 / 这需求能不能测 / 评估需求成熟度"    | 需求文档                  | `requirement_quality_analysis`（新增） |
| "评审这份需求文档 / 从测试角度审需求 / 找需求里的问题" | 需求文档                  | `requirement_review`（新增）           |
| "根据需求设计用例 / 生成测试用例 / 写用例"       | 需求文档（模板可选）            | `new_design`                       |
| "需求变了更新用例 / 按意见修订 / 补充澄清后改用例"   | 需求文档 + 已有用例/变更说明/评审意见 | `revision`                         |
| "评审用例 / 检查用例问题 / 复评"            | 已有用例 + 需求             | `review`                           |
| "只列测试点 / 输出 TMP"                | 需求文档                  | `tmp_only`                         |
| "去重 / 精简 / 压量"                  | 已有用例                  | `compression`                      |
| "导出 / 重新校验后导出"                  | 已确认基线                 | `export_only`                      |

**消歧规则**（写入 routing.rationale）：

1. 存在"已有用例/基线"且动作是**修改** → `revision`；动作是**检查** → `review`。
2. 只有"需求文档"且动作是**评审/看问题** → `requirement_review`；动作是**客观质量评估/可测性判断** → `requirement_quality_analysis`。
3. 只有"需求文档"且动作是**设计用例** → `new_design`。
4. 复合意图（如"先评审需求再设计用例"）→ `task_sequence`，主类型取内容生产/修改任务。
5. 信号矛盾或材料缺失 → 向用户确认一次；确认前不进入设计，不伪造评估。

**需求侧两类任务的边界**：

- `requirement_quality_analysis` 偏**客观评估**：来源/版本、范围边界、规则完整性与冲突、可测试性四维、风险信号 → 质量分档 + 阻断范围 + 待确认清单 + 测试可行性结论。
- `requirement_review` 偏**评审意见**：逐条需求的完整性/一致性/无歧义/可验证性，遗漏与矛盾 → 编号评审意见清单（位置 / 问题 / 影响 / 建议）。
- 两者可独立触发，也可作为 `new_design` 的前置分析；独立触发时不生成用例、不导出 Excel。

### 5.3 任务类型目录（扩展后）

| 任务（task_type）                  | 来源 | 一句话定义                     | 是否修改基线 |
| ------------------------------ | -- | ------------------------- | ------ |
| `requirement_quality_analysis` | 新增 | 客观评估需求质量与可测试性，输出质量报告与阻断范围 | 否      |
| `requirement_review`           | 新增 | 从测试/QA 视角评审需求文档，输出评审意见    | 否      |
| `new_design`                   | 已有 | 基于需求首次建立用例设计基线并交付 Excel   | 是（新建）  |
| `revision`                     | 已有 | 按变更/澄清/意见局部修订既有设计         | 是（修改）  |
| `review`                       | 已有 | 评审已有用例产物（产品/研发/QA 视角）     | 否      |
| `compression`                  | 已有 | 去重归并、压量，保持覆盖              | 是（精简）  |
| `tmp_only`                     | 已有 | 只完成准入与需求分析，止于 TMP         | 否      |
| `export_only`                  | 已有 | 校验既有基线并导出                 | 否      |

### 5.4 各任务的专业分析内容

| 任务                             | 专业分析动作                                                                     | 核心依据规范                                                                         |
| ------------------------------ | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| `requirement_quality_analysis` | 来源与版本核对、范围边界、业务对象/角色/流程/规则/状态/依赖提取、可测试性四维（前置/输入/预期/可观察证据）判定、冲突与缺失识别、风险信号扫描 | `requirement-intake-and-testability.md`、`decision-routing.md` §2               |
| `requirement_review`           | 逐条需求完整性/一致性/无歧义/可验证性评审、遗漏与矛盾识别、可测试性风险标注                                    | `requirement-intake-and-testability.md`、`quality-gates.md`                     |
| `new_design`                   | 准入感知 → REQ/TMP 建模 → 功能用例 → E2E → 覆盖追溯 → 语义校验 → 导出                          | `design-standard.md`、`coverage-checks.md`、`field-spec.md`                      |
| `revision`                     | 变更影响集计算 → 局部修订 → case_uid 引用同步 → 校验指纹失效与重封存 → 更新同一 Excel                   | `agent-execution-contract.md`、`revision_impact.py`、`revision_gate_contract.py` |
| `review`（用例）                   | 产品/研发/QA 视角评审已有用例，输出编号意见，不自动改写                                             | `references/roles/dev-testcase-reviewer.md`、`references/roles/product-testcase-reviewer.md`、`references/roles/qa-testcase-reviewer.md`、`templates/review-record-template.md`                    |
| `compression`                  | 跨模块链路分类、去重归并、覆盖复核                                                          | `design-standard.md`、`coverage-checks.md`                                      |
| `tmp_only` / `export_only`     | 沿用现有阶段定义                                                                   | `codex-workflow.md` 阶段 1 / 6                                                   |

### 5.5 路径路由表（扩展 codex-workflow「路由」）

| 任务                             | 阶段序列                              | 说明                                                    |
| ------------------------------ | --------------------------------- | ----------------------------------------------------- |
| `requirement_quality_analysis` | 0 → 7                             | 只做准入/感知/可测试性分析，输出需求质量报告；不进 1–2 设计阶段，不导出 Excel         |
| `requirement_review`           | 0 → 3R → 7                        | 3R = 需求文档评审（复用评审视角，作用于需求而非用例）；输出评审意见，不生成用例            |
| `new_design`                   | 0 → 1 → 2A → 2B → 2C → 6 → 7      | 与现有一致                                                 |
| `revision`                     | 0 → 5 → 6 → 7（按需补 1/2A/2B/2C）     | 与现有一致                                                 |
| `review`（用例）                   | 0 → 3 → 4 → 7                     | 与现有一致                                                 |
| `compression`                  | 0 → 2C → 6 → 7                    | 与现有一致                                                 |
| `tmp_only`                     | 0 → 1 → 7                         | 与现有一致                                                 |
| `export_only`                  | 0 → 6 → 7                         | 与现有一致                                                 |
| 复合（如"评审需求→设计用例"）               | 0 → 3R → 1 → 2A → 2B → 2C → 6 → 7 | 用 `task_sequence` + `stage_execution` 表达，遵守 §9.1 有序组合 |

**工作流展示阶段与契约阶段键的映射（唯一口径）**：`3R` 是 `codex-workflow.md` 面向用户展示的“需求文档评审”宏阶段编号，不是 `STAGE_KEYS` 中的新枚举。`3R` 在 routing / `stage_execution` 中必须映射为既有契约阶段键 `semantic_review`；因此 `requirement_review.required_stages` 使用 `semantic_review`，不得把字面值 `3R` 写入 `required_stages`、`skipped_stages` 或 `execution_plan`。`3R` 与用例评审工作流阶段 `3` 的区别仅在业务对象和入口路由：前者评审需求文档，后者评审既有用例；两者可复用同一契约阶段键，但必须由 `task_type` 与阶段输入对象区分。详见 §14.1.4。


### 5.6 输出结果契约

| 任务 | 输出物 | 存放位置 | 交付门禁 |
|---|---|---|---|
| `requirement_quality_analysis` | 需求质量报告：质量分档（高/中/低）、可测试性四维结论、blocked scopes、open_questions、风险信号、测试可行性建议 | 单任务 `work/requirement_quality_report.json`；复合任务封存到 `work/artifacts/<routing.run_id>/requirement_quality_report.json`（用户要求时另出 Markdown） | 准入一致性门禁；不生成用例、不导出 Excel |
| `requirement_review` | 需求评审意见清单：编号 / 位置 / 问题 / 影响 / 修改建议 | 单任务 `work/requirement_review.json`；复合任务封存到 `work/artifacts/<routing.run_id>/requirement_review.json` | 每条意见须有来源位置；不改写需求、不生成用例 |
| `new_design` | 单 Sheet「测试用例」Excel + `work/cases.json` 基线 + profile 快照 | `outputs/`（沿用原路径）；profile 写入 `progress.json.artifacts.template_snapshot` | `VALIDATED` 门禁 + 结构/语义校验；新设计选择 profile |
| `revision` | 修订后的单 Sheet「测试用例」Excel + 更新后的 cases 基线 | `outputs/`（沿用原路径）；默认继承原 `template_snapshot`，经确认换模板时新建快照 | `VALIDATED` 门禁 + 影响范围回归；不得静默换模板 |
| `review`（用例） | 用例评审意见（结构化 `review_record.json`；可另出 Markdown） | 单任务 `work/review_record.json`；复合任务封存到 `work/artifacts/<routing.run_id>/review_record.json` | 每条意见关联 `case_uid`/位置；不自动改写用例 |
| `compression` | 压量后的 Excel + 更新后的 cases 基线 | `outputs/`（沿用原路径）；继承原 `template_snapshot` | 保持覆盖与追溯；不得切换 profile |
| `export_only` | 经校验后重新导出的 Excel | `outputs/`（沿用原路径）；继承原 `template_snapshot` | 基线/模板快照均有效且通过导出校验 |
| `tmp_only` | TMP 交付物，不生成 Excel | 沿用现有 TMP 输出路径 | 沿用现有 TMP 门禁；不选择 profile |


诚实性约束：需求侧任务**不得**把"分析/评审"表述为"已生成用例"；Excel/在线表格仅在设计类任务产出。

### 5.7 路由数据结构扩展

复用并扩展 `work/intake_report.json.routing`：

- 新增 `task_type` 枚举值：`requirement_quality_analysis`、`requirement_review`。
- 新增 `intent` 对象（意图识别证据）：`instruction_signals`（提取的指令信号）、`material_type`（材料类型）、`disambiguation`（消歧依据，冲突时含"已向用户确认"记录）。
- 单任务需求侧路由：`base_mode = not_applicable`；`execution_plan` 必须保留 `requirement_perception` / `business_testability` / `coverage_check` 等需求分析阶段，但不得包含 `req_tmp_analysis` / `functional_cases` / `e2e_cases` 等用例生成阶段；`risk_overlay = none`、`risk_scopes` 必须为空，**无例外**——只识别并报告风险信号，不执行设计风险强化。复合 `A→new_design/revision` 中，前序分析阶段仍按分析类 stage 集合执行，但顶层 `assessment` / `base_mode` / `execution_plan` 按主任务设计类重新判定；不得把分析类的 `not_applicable` 套用到后续设计阶段。
- `assessment`：单任务需求侧任务**应提供** input_quality / risk / confidence / signals 的子集（因其本质就是需求评估），但不生成用例设计阶段；复合任务按主任务类别生成顶层 assessment / execution_plan；这与既有 §9.2「纯 review/compression/export_only 不强制 assessment」不冲突，需在契约中单列需求侧任务的规则。
- `stage_execution`：两个新任务的 required_stages / skipped_stages 精确集合见 §14.1.4（权威）。**该字段仅复合任务可携带，单任务禁止**（§14.2 二元结构）；单任务阶段执行由 `execution_plan` 表达，不得引用本字段。
- 对话框摘要（§5.1）的"任务类型"展示值增加 `REQUIREMENT_QUALITY_ANALYSIS` / `REQUIREMENT_REVIEW`。

### 5.8 与现有契约的关系

- 唯一基线 `work/cases.json`、schema v1 四数组、case_uid、覆盖证据、校验指纹、质量门禁、agent-execution-contract 全部保持不变。
- 新增任务为**只读需求侧任务**，不触碰用例基线，因此不影响 revision/identity/export 契约。
- `intake_contract.py` 的 task_type 枚举与 stage_execution 集合需扩展；旧输入（现有六类）行为不变，保证向后兼容。
- 全量评测触发条件：新增 task_type 与路由契约属于"核心路由变化"，落地时需按 CAPABILITY-ASSESSMENT §6 触发全量评测。

### 5.9 落地影响清单（待授权后实施）

| 文件                                                 | 改动                                                                        |
| -------------------------------------------------- | ------------------------------------------------------------------------- |
| `SKILL.md`                                         | 执行规则 1 增加意图识别；task_type 枚举扩展；按需读取索引加入需求侧任务                                |
| `references/decision-routing.md`                   | §4 任务类型表扩展；§5.1 摘要展示值扩展；新增需求侧任务识别与 stage_execution 集合；补充 §9 契约            |
| `references/codex-workflow.md`                     | 「路由」表增加需求侧请求与 3R 阶段；阶段定义补充需求质量报告                                          |
| `references/requirement-intake-and-testability.md` | 作为需求侧任务的唯一依据被复用，输出对接需求质量报告/评审意见                                           |
| `scripts/intake_contract.py`                       | task_type 枚举、stage_execution 集合、需求侧 assessment 规则扩展；配套 selftest_intake.py |
| `evals/README.md` + `evals/scenarios.json`         | 新增 EVAL-32 需求质量分析、EVAL-33 需求文档评审、EVAL-34 意图识别消歧；同步门禁清单                    |
| `references/{codex,claude-code}-runtime.md`        | 如新增报告脚本，补充命令示例                                                            |


### 5.10 `SKILL.md` 执行规则 1 的目标文本（RU1 唯一规格）

波次 4 落地时，`SKILL.md` 执行规则 1 使用以下完整文本替换现有规则 1；规则 2～7 保持原文，不得顺手重写：

> **1. 先识别任务意图与输入材料，再确认任务和模板。** 将用户指令中的动作、作用对象与材料类型作为双信号，按 [决策路由规范](references/decision-routing.md) 判定 `task_type` / `task_sequence`；保留现有六类任务的既有识别优先级，仅在对象明确为需求文档且用户明确要求质量分析/需求评审时识别新增的 `requirement_quality_analysis` / `requirement_review`。复合意图按有序 `task_sequence` 表达，并按规则确定主任务。指令与材料冲突、关键材料缺失或无法区分需求评审与用例评审时，只向用户确认一次；确认前不得默认 `new_design`、不得进入用例设计，也不得伪造评估。仅 `new_design` 在阶段 0 选择模板：模板选填，未提供时使用内置 default profile；`revision` / `compression` / `export_only` 必须继承既有基线的不可变 `template_snapshot`，不得静默换模板；只有用户明确确认的 `revision` 才可按 `confirmed_override` 更换 profile。`requirement_quality_analysis`、`requirement_review`、用例 `review` 与 `tmp_only` 不选择 Excel profile。新设计唯一必需输入仍为本次需求文档；模板选填，不因未提供模板追问格式。复评、修订、压量和导出以用户指定的现有用例及增量材料为准，不机械重跑完整流程。

**RU1 验收**：替换后的规则 1 必须同时包含双信号识别、八类 task_type、复合任务顺序、一次消歧、需求侧只读任务识别、new_design 模板选择、继承/确认覆盖规则；规则 2～7 与基线逐字一致。`SKILL.md` 交付底线改为“按选定 profile 渲染，默认使用内置九列 profile”，按需读取索引增加需求侧任务与 `template-contract.md`。上述文本是唯一目标规格，其他章节只引用，不复制维护。

---

## 6. 模板解耦与客户定制模板能力设计（核心新增）

本章回答"默认模板如何与流程解耦、客户定制模板如何落地"，全部基于 `SKILL.md`、`references/field-spec.md`、`templates/`、`scripts/build_testcase_workbook.py`、`scripts/xlsx_writer.py` 实读。

### 6.1 现状：模板与流程的耦合点（实读）

| 耦合点          | 证据                                                                                                                                   |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| 默认九列布局写死在主规范 | `SKILL.md`「交付底线」直接写"采用九列主表"；执行规则 1 写"模板选填，未提供使用内置模板"                                                                                 |
| 同一布局多处重复维护   | `field-spec.md` §1、`templates/default-case-layout.md`、`templates/default-testcase-template.csv` 三处重复九列定义与样例（T1）                      |
| 生成脚本内嵌默认布局   | `scripts/build_testcase_workbook.py`（86 KB）承担默认九列 + 样式 + 下拉 + 逐步骤行布局生成，布局逻辑内嵌                                                        |
| 客户模板是割裂的第二分支 | `field-spec.md` §9 仅支持"照搬表头 + wide 一行一用例"，明确"不复制样式/合并/公式/原验证/辅助 sheet，与内置九列是两个明确分支"（T2）                                              |
| 校验依赖固定列位置    | 执行结果固定 H 列、主表固定 A–I，`design_validation.py` / `validation_contract.py` / `proofread.py` 按列位置检查（T4）                                    |
| 唯一相对解耦的底座    | `scripts/xlsx_writer.py` 已为通用 payload 驱动：接收 `columns / rows / validations / heights / boundary_rows / autofilter`，不写死业务列——这是天然的解耦写入层 |

**结论**：默认模板是流程的一等公民，被规范与脚本多处硬编码；客户模板是能力受限、与主分支割裂的第二分支；缺少统一模板抽象，扩展客户定制模板要跨多处改动。

### 6.2 设计目标与原则

**目标**：把"布局定义"从"流程逻辑 + 生成/校验脚本"中抽离，使默认模板成为可插拔的内置 profile，客户模板作为外部 profile 接入同一管线；默认行为零回归。

原则：

- **默认零配置**：不提供模板时完全等同现状（内置九列逐步骤布局），输出与现状一致。
- **单一抽象**：默认模板与客户模板走同一「profile → 中间表示 → 渲染 → 校验」管线，不再两分支。
- **语义键优先**：规则用语义 key（如 `case_id` / `content` / `expected` / `execution_result`）表达，不依赖列字母；`step` / `precondition` 仅表示行作用域或 IR 来源路径，不是独立语义 key。
- **布局与内容分离**：流程产出与布局无关的内部 IR（`cases.json` 四数组 + 关联 + 覆盖），渲染只负责按 profile 落地。
- **无损优先、诚实降级**：无法无损映射时报告具体差异，不静默漏步骤/预期（沿用 `field-spec.md` §9 诚实性约束）。

### 6.3 模板契约（Template Profile）schema

新增声明式模板描述（建议 `template_profile.json`）；`template_schema_version` 为必填 Schema 主版本整数（本版初始值为 `1`），与 Profile 自身业务 `version` 分离；解析器仅接受已支持的 Schema 主版本，未知版本拒绝加载。Profile 的 `version` 使用 `MAJOR.MINOR.PATCH` 语义化版本字符串。至少包含：

| 字段                             | 含义                                                          |
| ------------------------------ | ----------------------------------------------------------- |
| `template_schema_version`     | Profile Schema 结构版本；与模板自身业务 `version` 独立，解析器按 Schema 版本校验                                                     |
| `id` / `name` / `version`      | 模板标识与业务版本（Profile 内容变更版本） |
| `source`                       | `builtin` / `user` / `customer`（内置默认 / 单次用户模板 / 客户 profile） |
| `sheet_name`                   | 主表名称（默认「测试用例」）                                              |
| `layout`                       | `step_rows`（逐步骤一行，内置默认）/ `wide`（一行一用例，客户常见）                 |
| `columns[]`                    | `{ key（语义键）, header（表头原文）, required, aliases[], enum? }`    |
| `execution_result_key`         | 执行结果列的语义 key（替代固定 H 列）                                      |
| `validations[]`                | 下拉定义（按语义 key，如执行结果四状态）                                      |
| `frozen_header` / `autofilter` | 冻结表头、筛选范围                                                   |
| `style_policy`                 | 素色、不条件着色（沿用现状底线）                                            |

内置 `default` profile 完整复刻现有九列；客户 profile 由解析器从模板文件生成，或由客户提供声明式文件。

### 6.4 解耦架构（分层）

```
材料（需求 + 可选模板文件 / 客户 profile）
  │  阶段 0 感知：确定 template_profile（builtin | user | customer）
  ▼
意图识别 & 任务路由（第 5 章，不变）→ intake_report.json { routing, intent, template }
  │
  ▼
内部 IR（与布局无关）：cases.json / tmps / coverage / 关联（schema v1，不变）
  │
  ▼
渲染适配层（新增）：IR → 按 profile 生成 sheet payload
  │                 （columns / rows / validations / heights / boundary_rows / autofilter）
  ▼
通用写入底座 xlsx_writer.py（已存在，payload 驱动，复用）
  │
  ▼
交付 outputs/ + 校验（按 profile 的语义 key）
```

关键点：把 `build_testcase_workbook.py` 中硬编码的"默认九列布局"上移为**内置 profile + 适配层**；`xlsx_writer.py` 保持通用底座；校验脚本改为按 profile 语义 key 定位列。

**图 6-1 模板解耦分层架构**（灰 = 已实现/复用，青 = 新增，蓝 = 改造）：

```mermaid
flowchart TD
    M["材料：需求 + 可选模板 / 客户 profile"]:::done
    S{"阶段 0 确定 template_profile"}:::changed
    B["builtin default profile（九列，零回归）"]:::changed
    U["user profile：表头解析 + 别名映射"]:::added
    C["customer profile：schema 校验加载"]:::added
    IR["内部 IR（布局无关）：cases.json 四数组 + 关联 + 覆盖 · schema v1 不变"]:::done
    R["渲染适配层（新增）：IR + profile → sheet payload"]:::added
    W["xlsx_writer.py 通用写入底座（payload 驱动，复用）"]:::done
    V["交付 outputs + 校验（按 profile 语义 key 定位列）"]:::changed

    M --> S
    S -->|未给模板| B
    S -->|用户单次| U
    S -->|客户 profile| C
    B --> IR
    U --> IR
    C --> IR
    IR --> R --> W --> V

    classDef done fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef added fill:#cffafe,stroke:#0891b2,color:#083344
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
```

### 6.5 客户定制模板实现路径

三种接入方式，默认仍 fallback 到内置 profile：

1. **单次提供模板文件**：用户提供 CSV/TSV/文本/Markdown 表格/DOCX/XLSX（或在线表头，具备读取权限时）→ 阶段 0 解析表头 → 别名映射到语义 key → 生成临时 profile → 按该 profile 渲染。
2. **客户提供声明式 profile**：客户直接提供 `template_profile.json`（含客户专属列、状态词、别名映射）→ 校验 schema 后加载。
3. **客户模板目录（沉淀复用）**：客户级模板资产目录，按 `client_id` 或显式选择加载，团队/客户间复用，避免每次随任务重复提供。

所有路径共用同一适配与渲染管线；内置默认 profile 是零配置 fallback。

### 6.6 与意图识别 / 路由的衔接

- `intake_report.json` 的 `template` 对象字段固定为：`profile_id`、`profile_version`、`template_schema_version`、`source`、`layout`、`selection_mode`、`content_fingerprint`、`columns_map`、`unmapped_columns`、`degraded_notes`；当 `selection_mode=inherited` 或 `confirmed_override` 时，必须另含 `inherited_from`（原基线的 `template_snapshot` 稳定引用键、profile_id/version/content_fingerprint）。`source` 描述 profile 原始来源（builtin/user/customer），`selection_mode` 描述本次选择方式（selected/inherited/confirmed_override）。
- 阶段 0 感知时解析 profile：`new_design` 进行选择；`revision` / `compression` / `export_only` 从 `progress.json.artifacts.template_snapshot` 指向的不可变渲染契约快照继承；与 `routing` / `intent` 同步写入；对话框摘要可展示"模板：默认九列 / 客户模板 XXX（继承）"。需求侧、用例 review、tmp_only 不生成该对象。
- 模板选择**不改变 task_type**：`new_design` 选择 profile；`revision` / `compression` / `export_only` 从既有用例基线继承其 profile 快照；`tmp_only`、用例 `review`、需求侧两类任务不渲染 Excel，不独立选择 profile。
- `selection_mode=selected` 仅用于 `new_design`；`selection_mode=inherited` 用于未换模板的 `revision` / `compression` / `export_only`，且 `inherited_from` 必填；`selection_mode=confirmed_override` 仅用于用户明确确认换模板的 `revision`，必须保留旧 profile 快照于 `inherited_from` 并记录确认依据。`compression` / `export_only` 不允许 `confirmed_override`。
- 正常继承时，`revision` / `compression` / `export_only` 必须保持同一 `profile_id` / `profile_version` / `content_fingerprint`，不得静默切换布局；唯一例外是用户确认的 `revision` `confirmed_override`。若历史基线没有 `template_snapshot`，仅当规范化工作簿结构与行为可确认与内置 default profile 完全一致时才可推断为 builtin，并创建一次性不可变 bootstrap snapshot；否则要求用户确认映射或阻断渲染/导出，不得猜测。

### 6.7 校验层适配

- `design_validation.py` / `validation_contract.py` / `proofread.py` 的固定列检查改为 **profile 驱动**：
  - "执行结果列" → profile 的 `execution_result_key`；标题/优先级/用例类型 → 对应语义 key；
  - 步骤/预期成对检查 → 按 `layout` 区分（step_rows 跨行 / wide 同行配对）。
- 主表列数、sheet 数约束改为按 profile 断言（默认九列仍是 builtin profile 的约束）；"单 sheet、无辅助 sheet"底线不变。
- 校验结果沿用 `field-spec.md` §9 的 `template_support` 摘要字段，列明支持边界。

### 6.8 诚实性与边界

- 沿用 `field-spec.md` §9：只映射表头与值，不复制样式/合并/公式/原验证/辅助 sheet。
- 未映射列保留并报告空映射；关键列（步骤/预期）缺失时说明交付缺口。
- 多层/合并表头、空列名、重复字段、逐步骤行模板无法无损映射时报告差异，不静默漏步骤或预期。
- 在线模板须具备读取权限；无权限时完成本地文件并说明读取条件。
- 客户自定义状态词或完整复刻样式，按用户额外要求处理并验证实际结果，不默认承诺。


### 6.9 落地影响清单（待授权后实施）

| 文件                                                                         | 改动                                                                            |
| -------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `references/template-contract.md`                                          | **新增**：profile schema、内置默认 profile、客户模板接入、别名与降级规则                             |
| `scripts/template_profile.py`                                              | **新增**：profile 解析 / schema 校验 / 默认 profile 生成                                 |
| `scripts/template_adapter.py`                                              | **新增**：客户模板文件 → profile（表头提取、别名映射、差异报告）                                       |
| `scripts/build_testcase_workbook.py`                                       | **改造**：默认九列上移为内置 profile，脚本由 IR + profile 驱动渲染                                |
| `scripts/xlsx_writer.py`                                                   | **复用 / 微改**：保持通用 payload 底座，必要时承载 profile 样式策略                                |
| `scripts/design_validation.py` / `validation_contract.py` / `proofread.py` | **改造**：列位置 → 语义 key，按 profile 校验                                              |
| `scripts/intake_contract.py`                                               | **改造**：新增 `template` 字段校验（兼容旧报告）                                              |
| `SKILL.md`                                                                 | **改造**：交付底线改为"按选定 profile 渲染，默认九列"；执行规则 1 增加模板选择；按需索引加 `template-contract.md` |
| `references/field-spec.md`                                                 | **改造**：§1 默认九列抽为内置 profile 引用；§9 合并到统一 profile 模型                             |
| `references/output-formats.md`                                             | **改造**：JSON 增 `template` 字段说明                                                 |
| `references/codex-workflow.md`                                             | **改造**：阶段 0 增模板选择、阶段 6 增按 profile 渲染                                          |
| `evals/README.md` + `evals/scenarios.json`                                 | **改造**：新增 EVAL-35 客户定制模板；宿主冒烟增模板项                                             |
| `templates/`                                                               | **新增**：客户 profile 示例文件                                                        |

---

## 7. 对现有流程的影响分析

本章逐环节标注**已实现 / 新增 / 改造**，并评估新增能力（任务路由 R 系列、模板解耦 T 系列）对现有规范、契约、产物、评测和文档的影响面与回归风险。配套流程图用颜色区分：灰色 = 已实现、青色 = 新增、蓝色 = 改造（扩展旧能力）。

**图 7-1 能力全景链路**（灰 = 已实现/复用，青 = 新增，蓝 = 改造）：

```mermaid
flowchart TD
    IN["输入指令 + 材料（需求 / 用例 / 变更 / 评审意见）"]:::done
    GATE["需求准入 + 四维评估（scope/complexity/quality/risk）"]:::done
    INTENT["意图识别（双信号 + 消歧）"]:::added
    CLS["任务分类 task_type（原 6 类 + 需求侧 2 类）"]:::changed

    IN --> GATE --> INTENT --> CLS

    CLS -->|需求侧| DQ["需求质量分析 / 需求文档评审"]:::added
    CLS -->|设计侧| DS["新设计 / 修订 / 用例评审 / TMP / 压量 / 导出"]:::done

    DQ --> DR["质量报告 / 需求评审意见（只读，不出 Excel）"]:::added

    DS --> TSEL["模板选择 profile（内置默认 / 用户 / 客户）"]:::changed
    TSEL --> IR["内部 IR：cases.json 四数组（布局无关）"]:::done
    IR --> RENDER["渲染适配层 + 校验（语义 key）"]:::added
    RENDER --> W["xlsx_writer 通用底座"]:::done
    W --> OUT["单 Sheet Excel 交付"]:::done

    INTENT -.写入.-> RT["intake_report.json：routing + intent + template"]:::changed
    TSEL -.写入.-> RT
    RT -.记录.-> EV["EVAL-32~35（新增行为证据）"]:::added

    classDef done fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef added fill:#cffafe,stroke:#0891b2,color:#083344
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
```

> 图读法：用户指令经阶段 0 准入与新增的意图识别后分类；需求侧走只读报告分支（青），不进设计阶段、不出 Excel；设计侧进入模板选择，默认模板与客户模板共用同一渲染管线；所有路由/模板决策写入 `intake_report.json` 并留存 EVAL 证据。

### 7.1 各环节状态总览

| 链路环节                               | 状态         | 说明                                                             |
| ---------------------------------- | ---------- | -------------------------------------------------------------- |
| 输入指令 + 材料                          | 已实现（复用）    | 阶段 0 已加载需求/模板/用例，无需新增读取能力                                      |
| 需求准入与四维评估                          | 已实现（复用）    | 阶段 0 + decision-routing §2 已具备，需求侧任务直接复用                       |
| 意图识别（双信号 + 消歧）                     | **新增**     | 现有无此层；新增 intent 对象与消歧规则                                        |
| 任务分类（task_type 扩展 2 类）             | **改造**     | 原六类保留；新增 `requirement_quality_analysis` / `requirement_review` |
| 需求质量分析的专业流程                        | **新增**     | 复用阶段 0 分析动作，新增独立输出物与门禁                                         |
| 需求文档评审的专业流程                        | **新增**     | 复用评审视角，新增 3R 阶段（作用于需求而非用例）                                     |
| 新设计 / 修订 / 用例评审 / TMP / 压量 / 导出    | 已实现（不变）    | 六类行为、阶段序列、输出物完全保留                                              |
| 专业分析规则库                            | 已实现（复用）    | requirement-intake / design-standard / coverage-checks 等不改     |
| 路径路由（阶段序列 + task_sequence）         | 已实现（扩展）    | 机制不变，路由表新增两行 + 复合序列一例                                          |
| 模板选择（阶段 0 确定 profile）              | **改造**     | "模板选填/用内置"上移为独立 profile 选择层，默认零配置 fallback                     |
| 默认九列布局定义                           | **改造（抽取）** | 从多处硬编码抽为内置 default profile，输出与现状一致                             |
| 客户模板解析 / 适配                        | **新增**     | template_adapter + profile 映射 + 差异报告                           |
| 通用渲染底座 xlsx_writer                 | 已实现（复用）    | payload 驱动，天然解耦，微改承载样式策略                                       |
| 校验列定位（列位置 → 语义 key）                | **改造**     | 校验脚本按 profile 语义 key 定位，默认九列断言不变                               |
| 输出结果（Excel / 评审意见）                 | 已实现（不变）    | 现有输出契约不改                                                       |
| 输出结果（质量报告 / 需求评审意见）                | **新增**     | 新增两类输出物契约                                                      |
| routing 数据结构（intent + template 字段） | **改造**     | 扩展字段，保持旧字段兼容                                                   |
| 契约校验器 task_type/stage 集合           | **改造**     | 扩展枚举与集合，旧输入行为不变                                                |
| EVAL 场景（32～35）                     | **新增**     | 现有 EVAL-01～31 不动；32～34 任务路由，35 客户定制模板                          |

### 7.2 对现有规范文档的影响

| 文件                                                                  | 影响类型    | 具体变化                                                                                   | 兼容策略                                |
| ------------------------------------------------------------------- | ------- | -------------------------------------------------------------------------------------- | ----------------------------------- |
| `SKILL.md`                                                          | 改造      | 执行规则 1 增加意图识别与模板选择；task_type 枚举 +2；交付底线改为"按 profile 渲染"；按需索引 +需求侧任务 +template-contract | 原执行规则 2～7 与交付底线约束不动；默认 profile 等同现状 |
| `references/decision-routing.md`                                    | 改造      | §4 任务类型表 +2；§5.1 摘要展示值 +2；新增需求侧识别规则；§9 契约补 stage 集合                                    | §2 四维评估、§3 设计矩阵、§6 动态升级全部保留         |
| `references/codex-workflow.md`                                      | 改造      | 「路由」表 +需求侧请求；新增 3R 阶段定义；阶段 0/6 增模板选择/渲染                                                | 阶段 0–7 编号与职责不变；3–5 用户触发条件不变；规则稿在波次 1/2 冻结，仓库文件在波次 4 落地 |
| `references/field-spec.md`                                          | 改造      | §1 默认九列抽为内置 profile 引用；§9 合并到统一 profile 模型                                             | 九列值规则、编号规则、粒度规则等业务规范零改动             |
| `references/template-contract.md`                                   | **新增**  | profile schema、内置默认、客户模板接入、别名与降级                                                       | 独立新文件，不影响既有规范                       |
| `references/output-formats.md`                                      | 改造      | JSON 增 `template` 字段说明                                                                 | schema v1 四数组不变，template 为扩展字段      |
| `references/requirement-intake-and-testability.md`                  | 复用（不改）  | 作为需求侧任务的唯一依据被引用                                                                        | 零改动，降低回归面                           |
| `references/quality-gates.md`                                       | 复用（不改）  | 需求侧任务引用现有 ERROR/WARNING 分级                                                             | 零改动                                 |
| `templates/default-case-layout.md`、`default-testcase-template.csv`  | 复用（作基准） | 作为内置 default profile 的规范与样例基准                                                          | 内容不动，profile 复刻其定义                  |
| 其他 references（design-standard / coverage-checks / field-spec 业务部分等） | 无影响     | 需求侧任务不进入设计阶段；模板改动不触碰业务规则                                                               | 零改动                                 |


### 7.3 对契约脚本与产物的影响

| 对象                                                                         | 影响类型               | 具体变化                                                                                                                     | 回归风险与缓解                                                    |
| -------------------------------------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------- |
| `scripts/intake_contract.py`                                               | 改造                 | task_type 枚举 +2；stage_execution 精确集合 +2 组；需求侧 assessment 规则；新增 intent / template 可选字段校验                                  | 中：枚举扩展须保持旧值通过；以 `selftest_intake.py` 全量回归 + 旧样例回放缓解        |
| `scripts/template_profile.py` / `template_adapter.py`                      | **新增**             | profile 解析/校验、客户模板→profile 映射与差异报告                                                                                       | 低：新增脚本，不改既有脚本行为                                            |
| `scripts/build_testcase_workbook.py`                                       | 改造                 | 默认九列上移为内置 profile，改为 IR + profile 驱动                                                                                     | 高：内置 profile 须通过规范化结构/行为比较；契约测试 + 旧样例回放双重验证，生成器确定性成立时才附加逐字节比较                   |
| `scripts/xlsx_writer.py`                                                   | 复用 / 微改            | 保持通用 payload 底座，必要时承载 profile 样式策略                                                                                       | 低：payload 接口不变，仅扩展                                         |
| `scripts/design_validation.py` / `validation_contract.py` / `proofread.py` | 改造                 | 列位置 → 语义 key，按 profile 校验                                                                                                | 中：默认九列 profile 断言须与现状一致；全量校验单测                             |
| `scripts/validate_skill.py`                                                | 改造（联动）             | 校验新 EVAL 场景与文档链接完整性                                                                                                      | 低：仅增不删                                                     |
| `work/intake_report.json`                                                  | 改造（扩展）             | routing 新增 intent、template 对象、task_type 新值                                                                               | 低：均为扩展字段，旧报告仍通过结构校验                                        |
| `work/cases.json`                                                          | **无影响**            | 需求侧任务不创建/修改用例基线；模板只改布局不改内部 IR                                                                                            | 零：唯一基线契约不变                                                 |
| `work/progress.json`                                                       | 有限影响（扩展 artifacts） | 需求侧任务不写设计检查点、不改状态机；复合任务跨任务传递时，`progress.json.artifacts` 登记需求报告、评审记录、cases_input/阶段快照及 template_snapshot 的稳定引用键到相对路径映射；指纹、source_manifest、规则指纹与失效条件统一保存在 routing 根节点 `artifacts_passing[]`（见 §14.3）。单任务需求侧分析不写 progress | 低：复用既有可扩展 `artifacts`；`progress_contract.py` 校验逻辑零改动，边与指纹由 `intake_contract.py` / 消费前检查校验 |
| Excel 交付（默认九列 / 客户 profile）                                                | 改造（扩展）             | 默认 profile 输出等同现状；客户 profile 按表头渲染                                                                                       | 中：默认零回归硬约束；客户模板差异显式披露                                      |
| 新增产物：需求质量报告 / 需求评审意见                                                       | **新增**             | 位于 `work/`，用户要求时另出 Markdown                                                                                              | 低：不进 Excel，不影响导出门禁                                         |

### 7.4 对评测与门禁的影响

| 对象                       | 影响类型    | 具体变化                                                              |
| ------------------------ | ------- | ----------------------------------------------------------------- |
| EVAL-01～31               | 无影响     | 现有场景、评分维度、发布门槛全部不动                                                |
| EVAL-32/33/34            | **新增**  | 需求质量分析、需求文档评审、意图识别消歧；需补 `scenarios.json` 与门禁清单                    |
| EVAL-35                  | **新增**  | 客户定制模板：默认零回归 + 客户 profile 表头/布局正确 + 映射差异披露                        |
| `scripts/eval_runner.py` | 无影响（联动） | 汇总器无需改逻辑；场景数由清单驱动                                                 |
| 发布门槛                     | 改造（扩展）  | 综合分门槛 9.5 不变；关键失败清单按需新增场景的关键失败项                                   |
| 全量评测触发                   | 触发条件    | 新增 task_type、路由契约与核心渲染契约属"核心变化"，按 CAPABILITY-ASSESSMENT §6 触发全量评测 |

### 7.5 回归风险清单

| 风险                                        | 等级 | 缓解措施                                                         |
| ----------------------------------------- | -- | ------------------------------------------------------------ |
| 新增 task_type 导致旧指令被误分类                    | 中  | 消歧规则默认保守；旧六类识别顺序优先；旧样例回放回归                                   |
| intent / template 字段破坏 intake_report 结构校验 | 低  | 设为可选扩展字段；`validate_skill.py` 验证旧报告仍通过                        |
| stage_execution 精确集合比较失败                  | 中  | 新集合与 §9.1 规则一致；`selftest_intake.py` 补充新任务用例                  |
| 需求侧任务误生成 Excel 或改写 cases.json             | 高  | 输出契约显式禁止；EVAL-32/33 设"未生成用例"为关键失败断言                          |
| 默认模板抽取后输出变化                               | 高  | 内置 profile 通过规范化结构/行为比较；契约测试 + 旧样例回放；生成器确定性成立时附加逐字节比较                   |
| 客户模板列语义误映射                                | 中  | 别名表 + 差异报告；关键列（步骤/预期）缺失阻断                                    |
| 校验器漏改仍按固定列字母                              | 中  | 全量校验脚本单测 + EVAL-35；默认九列 profile 断言与现状一致                      |
| 对话框摘要与内部 routing / template 不一致           | 低  | 展示值与内部枚举映射固定于 §5.1 / §6.6，联动校验                               |
| 文档规范间口径漂移（R4 / T1）                        | 中  | 沿用唯一来源表（codex-workflow「规范职责」）；模板布局规则只写入 template-contract.md |

### 7.6 影响面结论

- **零改动区**（低回归）：阶段 0 准入/四维评估、所有设计类业务规范（编号/粒度/覆盖/门禁）、`cases.json`、`progress.json` 状态机与门禁语义、EVAL-01～31、质量门禁规范。（`progress.json.artifacts` 的跨任务产物登记为扩展字段，见 §14.3；不改状态机。）
- **扩展区**（中回归）：SKILL.md、decision-routing、codex-workflow、field-spec、output-formats、intake_contract.py、validate_skill.py、routing 数据结构、发布门槛。
- **改造区（模板）**（中高回归）：build_testcase_workbook.py、三个校验脚本、默认九列布局定义。
- **新增区**（需验证）：意图识别层、2 类需求侧任务、2 类输出物、模板契约/解析器/客户 profile、EVAL-32～35。
- **设计原则**：以"扩展而非重写"为主线，旧输入行为零回归是硬性验收项；需求侧任务严格只读，不触碰用例基线；默认模板零配置且输出不变，客户模板走同一管线但差异显式披露。

---

## 8. 解决方案（对应第 3 章问题清单）

### 8.1 A 类：能力短板（CAP-01～CAP-11）

| 编号     | 方案要点                                         | 依赖 / 顺序           |
| ------ | -------------------------------------------- | ----------------- |
| CAP-01 | 固定环境跑完 31 场景，独立评审判分，按发布门槛验收（≥9.5/10 且关键失败为零） | 作为验证阶段主项          |
| CAP-02 | 针对三类复合链路设计真实任务，逐阶段核对产物                       | 与 CAP-01 同批       |
| CAP-03 | 构造多模块/共享前置样本，核对阻断闭包与导出隔离                     | 与 CAP-01 同批       |
| CAP-04 | 对 Codex / Claude Code 两个既定宿主按七项清单冒烟          | 依赖两宿主运行时文档（已存在）   |
| CAP-05 | 在评测结果中采集成本/质量字段，按复杂度分层建基线                    | 依赖 CAP-01 的真实运行数据 |
| CAP-06 | 建立规则→规范→脚本→测试→EVAL 映射并做定期一致性检查               | 独立可先行，服务 G2       |
| CAP-07 | 新增长链路修订评测场景与证据                               | 依赖 CAP-01 机制      |
| CAP-08 | 评测结果版本化存储与趋势比较                               | 依赖 CAP-01/CAP-05  |
| CAP-09 | 规范唯一来源检查，消除重复维护                              | 依赖 CAP-06 映射      |
| CAP-10 | 扩充脱敏业务样本集                                    | 独立                |
| CAP-11 | 建立交付兼容性矩阵                                    | 独立                |

> 排序原则：先补证据（P1），再建度量与映射（P2），最后做覆盖面与兼容性（P3）。

### 8.2 B 类：治理（G1 / G2）

- **G1**：以最新 `main` 做只读基线核对，记录评估基准 commit、日期与 CI 链接；基线 CI 全绿后可先创建仅用于评审修复的隔离分支。双轨满分门通过前，不得在该分支开始功能实现；`main` 始终只读。若需更新 `CAPABILITY-ASSESSMENT.md`，在功能实现准入后作为实现波次的文档变更落地；不改动等级结论，直到有新证据。
- **G2**：落地 CAP-06 的映射表，作为后续一致性检查的唯一入口。

### 8.3 C 类：任务路由与意图识别（R1～R5）

- **R1～R5**：按第 5 章设计实施，落地顺序见第 5.9 节清单；先扩展 `decision-routing.md` 与 `codex-workflow.md`（规范与路径），再扩展 `intake_contract.py`（契约校验），最后补 EVAL-32～34（行为证据）。
- 验收：新增任务可正确识别、走对路径、产出对应输出物；现有六类任务行为不回归；`validate_skill.py` 与 `selftest_intake.py` 通过。

### 8.4 D 类：模板解耦与客户定制（T1～T5）

- **T1**：新增 `references/template-contract.md` 作为模板布局的唯一来源；`field-spec.md` §1、`default-case-layout.md`、`default-testcase-template.csv`、`SKILL.md` 交付底线改为引用内置 default profile，消除重复维护。
- **T2 / T3**：把"默认模板"与"客户模板"统一为 profile 抽象；阶段 0 增模板选择层，`intake_report.json.template` 记录选择结果；阶段 6 由 IR + profile 驱动渲染，不再内嵌默认布局。
- **T4**：校验脚本改为按 profile 语义 key 定位列，默认九列 profile 断言与现状一致。
- **T5**：提供客户 profile 目录/注册表，支持按客户沉淀复用。
- 落地顺序见第 6.9 节清单：先新增 `template-contract.md` 与两个脚本（规范与解析），再改造 `build_testcase_workbook.py` 与校验脚本（渲染与校验），最后补 EVAL-35（行为证据）。
- 验收：默认模板规范化结构与行为等同现状；仅在生成器确定性成立时附加逐字节一致门禁（零回归）；客户模板表头/布局正确、映射差异显式披露；`cases.json` 未被模板改动；`validate_skill.py` 与相关 selftest 通过。

---

## 9. 优化方向与路线图

| 阶段     | 主题            | 包含项                        | 退出条件                                                |
| ------ | ------------- | -------------------------- | --------------------------------------------------- |
| 阶段 0   | 文档基线（本次）      | 产出本 SDD，作为评估基线             | 本文作为独立功能分支的输入，经 PR 合入                               |
| 阶段 1   | 治理基线          | G1                         | 评估基线与 main 一致                                       |
| 阶段 2   | 多任务意图识别与需求侧任务 | R1～R5、第 5 章设计落地、EVAL-32～34 | 新任务识别/路径/输出正确，现有六类不回归，契约校验通过                        |
| 阶段 2.5 | 模板解耦与客户定制     | T1～T5、第 6 章设计落地、EVAL-35    | 默认模板零回归，客户 profile 表头/布局正确、映射差异披露，校验按语义 key         |
| 阶段 3   | 能力验证          | CAP-01～04                  | 31+3+1 场景真实评测达门槛、关键失败为零；Codex / Claude Code 两宿主冒烟留证 |
| 阶段 4   | 工程增强          | CAP-05～08、G2               | 成本/质量基线可比、映射表可用、评测结果可版本化比较                          |
| 阶段 5   | 质量优化          | CAP-09～11                  | 规范去重、样本覆盖与兼容性矩阵建立                                   |

**依赖关系**：阶段 1 → 阶段 2 → 阶段 2.5 → 阶段 3 → 阶段 4 → 阶段 5；CAP-06 可提前并行；阶段 3 是全量评测触发点，需满足能力评估文档「全量评测触发条件」后再启动。阶段 2（核心路由变化）与阶段 2.5（核心渲染契约变化）落地时均触发全量评测；阶段 2.5 依赖阶段 2 的 `intake_report.json.template` 字段约定。宿主范围固定为 Codex / Claude Code，无新增宿主阶段。

---


## 10. 验收标准汇总

| 编号        | 验收标准                                                                        | 证据形式                              |
| --------- | --------------------------------------------------------------------------- | --------------------------------- |
| R1～R5     | 需求侧两类任务可识别、路径与输出正确；意图消歧生效；现有六类不回归                                           | EVAL-32～34 + `selftest_intake.py` |
| T1～T5     | 默认模板规范化结构与行为等同现状（零回归）；生成器确定性成立时附加逐字节比较；客户 profile 表头/布局正确、映射差异披露；校验按语义 key；`cases.json` 未被模板改动 | EVAL-35 + 契约测试 + 旧样例回放            |
| CAP-01～04 | 真实评测达门槛、关键失败为零、宿主冒烟留证                                                       | `eval_runner.py` 报告 + 原始产物        |
| G1        | 评估基线与 main 一致                                                               | `CAPABILITY-ASSESSMENT.md` 更新记录   |

---

## 11. 风险与约束

1. **写权限与实施边界**：已成功创建 `review/v1.10-binary-gate-fixes`，仓库元数据显示当前连接具备 push 权限。该分支是本轮评审修订与后续实现的隔离目标；当前分支代码仍保持基线状态，v1.11 方案修订稿暂存于本地文件，尚未提交到仓库。只有设计轨与规则轨均达到 10/10 后，才允许在该分支开始功能实现。`main` 不直接提交、不合并；实现完成后通过 PR 评审。
2. **证据口径纪律**：不得把 CI 通过写成 Agent 行为通过；不得把 EVAL「已定义」写成「已执行」；不得将未验证能力标为 L4/L5。
3. **新增任务兼容性风险**：新增 task_type 必须保证旧输入行为不变（§5.8）；契约校验器扩展需同步单测，否则可能误拒既有路由。
4. **默认模板零回归风险**：模板解耦的最大风险是抽取 profile 后输出变化；须以内置 profile 通过规范化结构/行为比较，并通过契约测试与旧样例回放双重验证；仅生成器确定性成立时附加逐字节比较（§6.7、§7.5）。
5. **商业授权**：README 明确本仓库非标准开源，商业使用需另行授权；适配工作不改变许可条款。

---

## 12. 场景化端到端工作流与路由复杂度匹配分析

本章把第 5、6 章设计的能力落成**可枚举的场景清单**，逐场景给出"输入 → 阶段 → 输出"的完整工作流，并重点分析**流程路由是否与任务复杂度匹配**，据此给出效率提升点。路由依据来自 `references/decision-routing.md` §3（基础模式与路由矩阵）、§4（任务类型路由）、§9（契约闭环）与 `references/design-depth.md` §2（按风险选择设计深度）；需求侧任务与模板分支依据第 5、6 章设计。

> 复杂度匹配的核心纪律（来自规范，非本节新创）：规模 large 不自动触发 deep；risk=high 只触发**范围级**风险强化、不自动全局 deep；输入质量低不得走 fast；FAST 与 risk_enhanced 不共存；非设计任务 `base_mode=not_applicable`、不伪造评估。效率的正确口径是"达到合格交付的实际成本"，不是单纯 Token 最少（decision-routing §7）。

### 12.1 场景枚举总览

匹配度图例：**✓ 匹配** ｜ **⚠ 过度风险**（可能投入超出必要）｜ **⚠ 不足风险**（可能投入低于需要）。

| 场景    | 用户输入意图（示例）         | 关键四维信号                              | 路由决策（task_type + mode + overlay）                 | 阶段序列（输入 → 输出）                   | 输出物             | 匹配度                       |
| ----- | ------------------ | ----------------------------------- | ------------------------------------------------ | ------------------------------- | --------------- | ------------------------- |
| SC-01 | "评估这份需求能不能测/质量如何"  | 需求侧，非设计                             | `requirement_quality_analysis` + not_applicable  | 0 准入/可测试性 → 7 → 质量报告            | 质量分档/阻断范围/可行性   | ✓                         |
| SC-02 | "从测试角度评审这份需求文档"    | 需求侧，非设计                             | `requirement_review` + not_applicable            | 0 → 3R 需求评审 → 7 → 评审意见          | 编号评审意见清单        | ✓                         |
| SC-03 | "给单字段校验写用例"        | small/low/high/low/high             | `new_design` + **fast** + none                   | 0→1→2A→2C→6→7（2B/E2E 跳过）        | 九列 Excel        | ✓（五条件齐备才可用 fast）          |
| SC-04 | "一个模块增删改查设计用例"     | medium/medium/medium/low/medium     | `new_design` + **standard** + none               | 0→1→2A→2B→2C→6→7                | 九列 Excel        | ✓ 默认模式                    |
| SC-05 | "多条件组合+状态流转的用例"    | medium/high/high/medium/high        | `new_design` + **deep** + none                   | 0→1→2A→2B→2C→6→7（判定表/状态迁移/逐格覆盖） | 九列 Excel        | ✓ complexity high 触发 deep |
| SC-06 | "支付/权限场景设计用例"      | small/medium/high/high/high         | `new_design` + standard/deep + **risk_enhanced** | 全流程 + 风险范围专项强化                  | 九列 Excel        | ✓ risk 高只强化范围，不全局 deep    |
| SC-07 | "跨 8 个模块但规则都很简单"   | large/low/medium/low/medium         | `new_design` + **standard** + none               | 全流程，按模块组织，不 deep                | 九列 Excel        | ✓ 规模大 ≠ deep              |
| SC-08 | "需求多处冲突/边界不清还要设计"  | medium/medium/**low**/medium/medium | `new_design` + standard + **PARTIAL_PASS**       | 0 局部阻断 → 仅独立范围设计 → 7            | Excel + 疑点/阻断说明 | ✓ 准入与模式分离，不靠 deep 补缺失     |
| SC-09 | "需求变了，更新已有用例"      | 变更 + 已有基线                           | `revision` + 按影响范围 + none                        | 0→5（影响集+局部修订）→6→7               | 同一 Excel 更新     | ✓ 只重做受影响范围                |
| SC-10 | "修订后编号/引用要保持一致"    | 修订 + 稳定身份契约                         | `revision` + revision_contract                   | 0→5→6→7（case_uid 引用同步）          | 同一 Excel（编号稳定）  | ✓                         |
| SC-11 | "补充澄清后原风险已排除，收敛投入" | 修订 + 新证据                            | `revision` + 收敛 overlay + history                | 0→5→6→7（局部重算+旧校验失效）             | 同一 Excel        | ✓ 有证据才收敛                  |
| SC-12 | "评审这批用例，别改"        | 已有用例 + 需求                           | `review` + not_applicable                        | 0→3→4→7（不自动改写）                  | 用例评审意见          | ✓                         |
| SC-13 | "用例太多，去重压量"        | 已有用例                                | `compression` + not_applicable                   | 0→2C→6→7                        | 精简版 Excel       | ✓                         |
| SC-14 | "校验后重新导出"          | 已确认基线                               | `export_only` + not_applicable                   | 0→6→7                           | Excel（导出）       | ✓                         |
| SC-15 | "只要测试要点/先列 TMP"    | 需求                                  | `tmp_only` + 按范围                                 | 0→1→7（跳过功能/E2E 用例）              | TMP（内部 JSON）    | ✓                         |
| SC-16 | "评审完再按意见改"         | 评审 + 修改                             | `task_sequence=[review,revision]`                | 0→3→4→5→6→7                     | 评审意见 + 更新 Excel | ✓ 复合逐阶段执行                 |
| SC-17 | "评审完顺手压量"          | 评审 + 压量                             | `[review,compression]`                           | 0→3→4→2C→6→7                    | 评审意见 + 精简 Excel | ✓                         |
| SC-18 | "改完再压量，最后导出"       | 修订 + 压量 + 导出                        | `[revision,compression,export_only]`             | 0→5→2C→6→7                      | 精简 Excel        | ✓ export_only 仅末阶段        |
| SC-19 | "评审→修订→压量→导出一条龙"   | 四段复合                                | `[review,revision,compression,export_only]`      | 0→3→4→5→2C→6→7                  | 评审意见 + 精简 Excel | ✓ 最长合法序列                  |
| SC-20 | "压量后导出"            | 压量 + 导出                             | `[compression,export_only]`                      | 0→2C→6→7                        | 精简 Excel        | ✓                         |
| SC-21 | "先审需求，通过后再设计用例"    | 需求评审 + 新设计                          | `[requirement_review,new_design]`                | 0→3R→1→2A→2B→2C→6→7             | 评审意见 + Excel    | ✓ 新增复合链路                  |
| SC-22 | "按需求设计用例"（未给模板）    | 设计 + 无模板                            | 内置 `builtin` profile                             | 选默认 profile → 全流程 → 九列逐步骤       | 九列 Excel        | ✓ 零配置                     |
| SC-23 | "照我这个表头出用例"        | 设计 + 单次模板文件                         | `user` profile（表头解析+别名映射）                        | 选 profile → wide 一行一用例 → 校验     | 客户表头 Excel      | ✓ 差异显式披露                  |
| SC-24 | "用我们客户的标准模板"       | 设计 + 客户 profile                     | `customer` profile（schema 校验加载）                  | 选 profile → 按客户布局 → 校验          | 客户模板 Excel      | ✓ 可复用                     |

### 12.2 端到端工作流明细（按组）

**组 A · 单任务需求侧只读任务（SC-01、SC-02）**

- 输入：需求文档（+ 可选模板/客户材料）。
- 工作流：阶段 0 准入与四维感知 → 意图识别（双信号）→ 判为单任务需求侧任务 → 不走 1–2A/2B/2C 用例生成阶段 → 需求质量分析走 `0→7`、需求评审走 `0→3R→7` → 输出报告/意见写入 `work/`。
- 输出：质量报告（分档 + 可测试性四维 + 阻断范围 + open_questions + 可行性）或编号评审意见清单；**不生成用例、不出 Excel**。
- 路由要点：单任务 `base_mode=not_applicable`、无用例生成阶段、`risk_overlay=none` 且 `risk_scopes` 为空（无例外，需求侧仅报告信号）；复合 SC-21 的主任务为 `new_design`，规则见组 E。

**组 B · 新设计（SC-03～SC-08）**

- 输入：需求文档（+ 可选模板）。
- 工作流：阶段 0 四维感知 + confidence → 基础模式选择（fast/standard/deep）+ 风险强化判定 → 阶段 1 需求/TMP → 2A 功能用例 → 2B E2E（按适用性）→ 2C 归并压量 → 6 交付 → 7 汇编 → 校对 + 结构/语义校验 → Excel。
- 分支：`fast` 须 scope=small ∧ complexity=low ∧ input_quality=high ∧ risk=low ∧ confidence=high；出现 `signals`（interacting_state_rules 等任一）必须 `deep` 且禁 fast；设计类任务 risk=high/unknown 叠加范围级 `risk_enhanced`；需求侧分析类仅报告风险信号、不启用 overlay；input_quality=low 走 PARTIAL_PASS + 局部阻断。
- 输出：单 Sheet「测试用例」九列（或客户 profile 布局）Excel + `work/` 基线。

**组 C · 修订（SC-09～SC-11）**

- 输入：变更说明/澄清/评审意见 + 已有用例基线。
- 工作流：核验既有基线（文件 + case_uid 身份映射）→ 计算受影响 REQ/TMP/用例/覆盖集 → 阶段 5 局部修订 → 引用同步 → 旧校验指纹失效 + 语义回归 → 6 更新同一 Excel → 7。
- 输出：同一份更新后的 Excel（未受影响用例身份/编号稳定）。

**组 D · 评审 / 压量 / 导出 / TMP（SC-12～SC-15）**

- 输入：已有用例或需求。
- 工作流：阶段 0 短准入 → 按类型进入 3→4（评审）、2C（压量）、6（导出）、1（TMP）→ 7；评审/压量/导出不重跑完整需求分析。
- 输出：评审意见 / 精简 Excel / 导出 Excel / TMP；`base_mode=not_applicable`。

**组 E · 复合任务（SC-16～SC-21；含需求评审→设计）**

- 输入：组合意图（如"评审后改再导出"）。
- 工作流：`task_sequence` 逐阶段 + `stage_execution` 精确集合；遵守有序组合（review 或 analysis 只能首位、export_only 只能末位、最多一个用例设计阶段、tmp_only 不组合）；每阶段用各自门禁，主任务不覆盖子阶段门禁。
- SC-21 特例：`requirement_review` 是只读前序阶段，输出 `open_questions`；`new_design` 是主任务，`assessment`/`base_mode`/`execution_plan` 按 `new_design` 判定，设计阶段重新执行风险与准入评估，前序问题仅作为输入，不视为已确认需求。
- 输出：按阶段产物（评审意见 + 最终 Excel）。

**组 F · 模板分支（SC-22～SC-24，横切所有 Excel 产出任务）**

- 输入：需求/既有基线 + 无模板 / 单次模板文件 / 客户 profile；新设计选择，修订/压量/导出继承基线 profile。
- 工作流：阶段 0 确定 `template_profile`（builtin/user/customer）→ 写入 `intake_report.json.template` → 布局无关 IR → 渲染适配层按 profile 生成 payload → `xlsx_writer` → 按语义 key 校验 → 交付。
- 输出：默认九列或客户表头布局的 Excel；不复制样式/公式/辅助 sheet。


### 12.3 路由与复杂度匹配分析（核心）

#### 12.3.1 匹配良好的判定依据

| 场景       | 为什么匹配                                                        |
| -------- | ------------------------------------------------------------ |
| SC-03    | fast 五条件全部满足才启用，精简的是重复解释与不适用深化分析，功能用例/覆盖/语义校验仍保留             |
| SC-05    | 显式 `signals`（复杂规则分支/交互状态）触发 deep，与"complexity high"一致，非凭规模误升 |
| SC-06    | risk=high 只叠加范围级 `risk_enhanced`，基础模式仍按复杂度判断，避免全局 deep       |
| SC-07    | large scope + low complexity → standard 按模块组织，未被规模误导为 deep   |
| SC-08    | 输入质量低走 PARTIAL_PASS + 局部阻断，未用模式改变准入结论                        |
| SC-09    | 修订只重算影响集，复用未受影响 REQ/TMP/用例/覆盖证据                              |
| SC-12/14 | 非设计任务 `not_applicable`，不伪造四维评估，省去无效分析                        |
| SC-22    | 默认 profile 零配置，无额外选择成本                                       |

#### 12.3.2 过度投入（over-engineering）风险场景

| 风险点          | 表现                         | 规范约束（如何避免）                                                        | 关联场景     |
| ------------ | -------------------------- | ----------------------------------------------------------------- | -------- |
| 规模误升深度       | 因模块多/文档厚直接判 deep           | 规模 large 单独不触发 deep；按复杂度、跨模块依赖与规则关系决定                             | SC-07    |
| 关键词误升风险      | 出现"支付/金额"就全局 risk_enhanced | risk 触发看业务后果信号（high_consequence/irreversible 等），强化落到具体 REQ/TMP 范围 | SC-06    |
| 修订重跑全流程      | 改动一个字段却完整重做需求分析            | revision 只做影响集，复用已验证证据                                            | SC-09    |
| 低风险强加 E2E 矩阵 | 简单字段校验配整套端到端               | E2E 按适用性；快速模式只精简不适用深化分析                                           | SC-03    |
| 客户模板过度复刻     | 试图复制样式/合并/公式/辅助 sheet      | 模板只在支持边界内映射表头与值，差异显式披露                                            | SC-23/24 |
| 风险强化难关闭      | 风险已排除仍长期强化                 | 关闭须新证据 + overlay history，不得因"用例写完了"关闭                             | SC-11    |

#### 12.3.3 投入不足（under-engineering）风险场景

| 风险点         | 表现                           | 规范约束（如何避免）                                | 关联场景        |
| ----------- | ---------------------------- | ----------------------------------------- | ----------- |
| 低质量走 fast   | 输入质量 low 仍用 fast 省事          | 输入质量低/冲突/缺失不得走快速路径                        | SC-08       |
| 未知风险处置错误 | 设计类 risk=unknown 直接 overlay=none；或需求侧分析误启用 overlay | 设计类按可识别范围保守强化并列待核实；需求侧只报告 unknown，强制 overlay=none | SC-06 / SC-01 / SC-02 |
| 需求侧误生成用例    | 单任务需求评审却出了 Excel             | 单任务需求侧任务只读、不进用例生成阶段、不出 Excel（EVAL 关键失败断言） | SC-01/02 |
| FAST + 强化并存 | 既要 fast 又标 risk_enhanced     | 两者不共存；需强化则 base_mode 至少 standard          | SC-06       |
| 复合阶段门禁被覆盖   | 用主任务门禁代替子阶段                  | stage_execution 精确集合、各阶段各自门禁              | SC-16～19    |
| 语义复核被跳过     | 只改 deep 标签仍做浅层分析             | deep 必须 required + required + deep，不能只改标签 | SC-05       |
| 模板映射静默漏列    | 无法无损映射却静默处理                  | 报告差异、保留可审阅产物、不静默漏步骤/预期                    | SC-23/24    |

#### 12.3.4 可执行匹配检查清单

1. 任务类型是否由"指令信号 × 材料类型"判定，而非仅凭关键词？（R1/R2）
2. 若 `fast`：scope/complexity/input_quality/risk/confidence 是否五项全满足且无关键冲突？
3. 若 `deep`：是否有 complexity high 或显式 `signals` 证据，而非仅因 scope large？
4. 若为设计类任务且 risk=high/unknown：`risk_overlay` 是否启用且 `risk_scopes` 落到真实 REQ/TMP？是否与 fast 冲突？若为需求侧分析类，是否仅报告风险信号并保持 `risk_overlay=none`、`risk_scopes=[]`？
5. 若 input_quality=low：是否 PARTIAL_PASS + 局部阻断，而非用模式掩盖？
6. 复合任务：`stage_execution` 是否与 `task_sequence` 顺序一致、精确集合是否匹配、export_only 是否仅在末位？
7. 单任务需求侧任务：是否只读、无用例生成阶段、未生成 Excel？复合 `A→new_design/revision`：是否由设计主任务生成顶层 execution_plan 并重新评估？
8. 模板：是否零回归（默认）/差异披露（客户），且未触碰 `cases.json`？

### 12.4 效率提升建议（按杠杆排序）

| 优先级 | 杠杆        | 具体做法                                   | 预期收益（定性）      | 度量方式（不估算）            |
| --- | --------- | -------------------------------------- | ------------- | -------------------- |
| P0  | 阶段 0 单次感知 | 一次准入同时收齐四维信号 + 意图 + 模板选择，避免多轮往返        | 减少重复分析与等待     | 工具调用数、返工回合           |
| P0  | 复杂度精确分级   | 严格落实"large≠deep""risk 强化是范围级"，消除全局过度深化 | 避免无关模块深度投入    | 各范围实际分析深度 vs 需要      |
| P0  | 局部重算      | 修订/风险收敛只算影响集，复用已验证 REQ/TMP/覆盖证据        | 大幅压缩修订成本      | 受影响阶段数、重算耗时          |
| P1  | 模板选择前置    | 阶段 0 定 profile，避免渲染后返工；默认零配置           | 消除模板试错与重导出    | 模板相关返工次数             |
| P1  | 需求侧只读直达   | 需求质量/评审任务直接走 0→7 / 0→3R→7，不进设计阶段       | 需求侧请求零用例开销    | 是否误生成 Excel（断言）      |
| P1  | 动态收敛      | 发现原路由过度投入且证据充分时收敛后续工作并记 history        | 回收多余投入        | overlay/mode history |
| P2  | 评测证据版本化   | EVAL-32～35 留存 commit/模型/宿主/成本/质量分      | 避免重复评测、支持趋势比较 | 评测记录完整性              |
| P2  | 诚实披露降级    | 无法无损映射时一次说清差异，不反复试探                    | 减少无效澄清往返      | 澄清轮次                 |

> 口径纪律：以上收益均为定性预期。按 decision-routing §7，须用同一批可比需求对照真实用量（Token、工具调用、耗时、返工、质量分、关键失败）验证；没有真实基线时只能报告"尚未验证节省效果"，不得估算或伪造节省比例。

### 12.5 路由决策与复杂度匹配图

**图 12-1 从输入到输出的路由决策**（灰 = 已实现，青 = 新增，蓝 = 改造/判定）：

```mermaid
flowchart TD
    IN["输入：指令 + 材料（需求/用例/变更/评审/模板）"]:::done
    P0["阶段 0：准入 + 四维感知 + 模板选择"]:::done
    INT["意图识别（双信号 + 消歧）"]:::added
    Q{"是否需求侧任务？"}:::changed

    IN --> P0 --> INT --> Q
    Q -->|是| RONLY["需求质量分析 / 需求文档评审（只读，不出 Excel）"]:::added
    Q -->|否| TASK["任务分类：new/revision/review/compression/tmp/export"]:::done

    TASK --> DESIGN{"是否含设计阶段？"}:::changed
    DESIGN -->|否| ND["not_applicable：评审/压量/导出直达"]:::done
    DESIGN -->|是| CMP{"复杂度与信号判定"}:::changed

    CMP -->|五条件齐备| FAST["fast"]:::done
    CMP -->|complexity high 或 signals| DEEP["deep"]:::done
    CMP -->|其余| STD["standard"]:::done
    CMP -->|input_quality low| PART["PARTIAL_PASS + 局部阻断"]:::done

    RISK{"risk=high/unknown 或后果信号？"}:::changed
    STD --> RISK
    DEEP --> RISK
    RISK -->|是| RE["risk_enhanced（范围级，禁与 fast 并存）"]:::done
    RISK -->|否| GO["执行设计阶段"]:::done
    RE --> GO

    GO --> IR["布局无关 IR → 按 profile 渲染 → xlsx_writer → 校验"]:::changed
    RONLY --> OUT2["质量报告 / 评审意见"]:::added
    ND --> OUT3["评审意见 / 精简或导出 Excel"]:::done
    IR --> OUT1["单 Sheet Excel 交付"]:::done

    classDef done fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef added fill:#cffafe,stroke:#0891b2,color:#083344
    classDef changed fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
```

> 图读法：所有场景在阶段 0 收齐信号；先分流需求侧（只读、青色）与设计侧；设计侧先判是否含设计阶段，再按复杂度选 fast/standard/deep，风险只叠加范围级强化；最后统一走"布局无关 IR → 模板渲染 → 校验 → 输出"。效率来自"少走不该走的路"（需求侧不进设计、非设计任务不伪造评估、修订只算影响集、规模不误导深度）。

---

## 13. 优化方案设计：改动相互影响、任务排序与满分验收口径

本章回答三个问题：**改动之间如何相互影响**、**按什么顺序执行才合理**、**用什么口径验收**。与第 9 章的关系：第 9 章给"阶段划分"，本章给"影响约束下的可执行排序 + 评分口径"，是对第 9 章的细化与纠偏。影响分析覆盖全部改动项，含质量门禁相关改动（输出契约关键失败断言、校验脚本、发布门槛）。

### 13.1 设计目标与验收口径

用户要求：整个方案执行，**从设计到规则都要达到 10 分满分**；**实践可以不在评分范围内**。据此确立"双轨一口径"：

| 轨道            | 范围                                                                                                        | 计分          | 含义                          |
| ------------- | --------------------------------------------------------------------------------------------------------- | ----------- | --------------------------- |
| 设计轨（Design）   | 第 5 章意图识别 / 任务分类 / 路径 / 输出契约设计、第 6 章模板解耦设计、第 12 章场景与复杂度匹配设计                                               | **10 分满分制** | 逐项达标即满分；任一项不达标即未达满分，须修复重验   |
| 规则轨（Rules）    | `SKILL.md` 执行规则、`decision-routing` 路由规则、`field-spec` 字段规则、`intake_contract` 契约规则、`template-contract` 模板规则 | **10 分满分制** | 同上，追求规范自洽、唯一来源、向后兼容、诚实性     |
| 实践轨（Practice） | CAP-01～04 真实评测、宿主冒烟、CAP-05/08 基线、交付兼容性矩阵                                                                  | **不评分，仅留证** | 只标注"已验证 / 未验证"并留存证据，不计入方案得分 |

**为什么实践不评分**：真实 Agent 行为评测受模型版本、宿主版本、运行环境与样本随机性影响，其结果衡量的是"某次运行表现"，不是方案本身的设计质量；把实践纳入评分会引入不可复现的波动。实践仍必须执行并留证——它是"设计是否落地"的证据，只是不作为分数。

**满分的定义**：设计轨与规则轨各由 5 个可核查项构成，每项 2 分，**逐项二元判定（达标 / 不达标）**，全部达标 = 10/10；任一不达标则该轨未满分，须回到对应波次修复后重验。不接受"部分达标给部分分"的模糊计分。


### 13.2 改动项相互影响矩阵

影响类型：**依赖**（A 须先于 B）｜**文件冲突**（多项写同一文件，须合并批次）｜**促进**（A 降低 B 的成本）｜**门槛**（A 是 B 的准入条件）。

| 改动项            | 受影响项                                                | 类型   | 影响说明                                                               | 批次约束                |
| -------------- | --------------------------------------------------- | ---- | ------------------------------------------------------------------ | ------------------- |
| G1 基线更新        | CAP-01、CAP-04、全量评测结论                                | 门槛   | 评测结论必须基于最新 main，否则 G1 自身"基线过期"问题复现                                 | 波次 0，先于一切评测         |
| D-INT 意图识别设计   | R1、`SKILL.md`、契约脚本、EVAL-34                          | 依赖源  | 是 R1 的落地设计；`intent` 字段写入 `intake_report.json`，须与 `template` 字段同批定义 | 波次 1，与 D-TPL 联合     |
| D-TASK 任务分类与路径 | R2、契约脚本、EVAL-32/33                                  | 依赖源  | 新增两个 task_type 决定契约枚举与 EVAL 场景                                     | 波次 1                |
| D-OUT 输出契约     | R3、校验脚本、EVAL-32/33                                  | 门槛   | "需求侧不出 Excel / 不改 cases.json"须由输出契约 + EVAL 关键失败断言双重保证              | 波次 1                |
| D-TPL 模板解耦设计   | T1～T5、新增脚本、渲染 / 校验脚本                                | 依赖源  | profile schema 是脚本与校验的唯一依据                                         | 波次 1，与 D-INT 联合     |
| R1～R5 路由规范     | `decision-routing`、`codex-workflow`、契约脚本            | 促进   | 规范定稿后契约脚本一次写入，避免反复改                                                | 波次 1                |
| T1～T5 模板规范     | `field-spec`、`SKILL.md`、`template-contract.md`、校验脚本 | 促进   | 九列上移为 profile，同时消解 CAP-09 的一部分                                     | 波次 1                |
| SKILL-R 规则集成   | R1/R2、T1/T3                                         | 文件冲突 | 两处改动都写 `SKILL.md`                                                  | 波次 2，一次性集成          |
| S-INT 契约脚本     | R、T、G2                                              | 文件冲突 | task_type / stage / template / 映射都写 `intake_contract.py`           | 波次 2 定稿规则，波次 4 一次写入 |
| S-GEN 生成脚本     | T3、默认零回归、CAP-01 基线                                  | 门槛   | 内置 profile 须通过规范化结构/行为比较，否则旧 EVAL 基线失效；生成器确定性成立时附加逐字节比较                                  | 波次 4                |
| S-VAL 校验脚本     | T4、默认零回归、D-OUT                                      | 依赖   | 语义 key 定位依赖 profile 定稿                                             | 波次 4，在 S-TPL 之后     |
| EVAL-32～35     | `evals/`、CAP-01                                     | 门槛   | 场景定稿后才能跑全量评测                                                       | 波次 1/2 定义，波次 5 集成，波次 6 执行     |
| G2 / CAP-06 映射 | 规则轨 RU3、CAP-09                                      | 促进   | 映射表是唯一来源检查与规范去重的依据                                                 | 波次 2 定规则，波次 5 落地    |
| CAP-01～04 评测   | G1、EVAL、S-GEN                                       | 门槛   | 依赖前述全部完成                                                           | 波次 6，不评分            |
| CAP-05/08 基线   | CAP-01                                              | 依赖   | 依赖真实评测数据                                                           | 波次 6，不评分            |
| CAP-09～11 质量   | G2、T1                                               | 促进   | 规范去重依赖映射；兼容性矩阵依赖模板 profile                                         | 波次 6，不评分            |


### 13.3 共享文件冲突点（必须合并批次）

| 文件                                   | 涉及改动                                        | 冲突风险                    | 合并策略                                            |
| ------------------------------------ | ------------------------------------------- | ----------------------- | ----------------------------------------------- |
| `SKILL.md`                           | R1/R2 意图与 task_type、T1/T3 交付底线与模板选择         | **高**：分散提交会互相覆盖，且规则口径漂移 | 波次 2 冻结完整规则变更规格；通过波次 3 后在波次 4 一个变更集写入执行规则 + 索引 + 交付底线 |
| `intake_contract.py`                 | R 的 task_type/stage、T 的 template 字段、G2 映射校验 | **高**：契约枚举与字段漏一处即校验失效   | 波次 2 冻结规则规格；通过波次 3 后在波次 4 一次写入并用 `selftest_intake.py` 全量回归 |
| `codex-workflow.md`                  | R 路由表 + 3R 阶段、T 阶段 0 模板 + 阶段 6 渲染           | 中：阶段编号与职责易错位            | 波次 1 冻结设计规格；通过波次 3 后在波次 4 写入，保持阶段 0～7 编号不变 |
| `evals/README.md` + `scenarios.json` | EVAL-32～35 场景、CAP-01 结果                     | 中：场景编号与门禁清单分散维护         | 波次 1/2 定义场景契约；波次 5 集成可执行场景；波次 6 回填真实执行结果                |

### 13.4 任务执行顺序（6 个实施波次；另设波次 0.5 评审修复分支）

排序原则：**先基线 → 创建隔离评审修复分支 → 设计复核与修订 → 规则复核与修订 → 独立满分门 → 功能实现 → 场景/映射集成 → 实践留证**。波次 0.5 仅创建隔离分支，不代表功能实现获准；分支创建与功能实现准入是两个不同门槛。

| 波次 | 主题 | 包含项 | 依赖 | 产出 | 退出条件 | 为什么在这个位置 |
|---|---|---|---|---|---|---|
| 0 | 基线准备 | G1 | 无 | 最新 `main` 的只读基线核对记录（commit、CI、关键文件版本） | 基线与最新 `main` 一致；记录 commit 与 CI；**所有必需矩阵 job 成功**；被取消/跳过的 job 必须重跑；不写入 `main` | 后续评审必须基于准确基线，且分支必须从全绿基线创建 |
| 0.5 | 隔离评审修复分支 | 评审修复分支创建 | 波次 0 | 从已核验 commit 创建独立分支；记录分支名与起始 SHA | 分支创建成功且 HEAD 与波次 0 commit 一致；只允许文档/契约规格修订，不开始功能实现；`main` 不变 | 用户明确要求先创建分支，再进行独立复核与未通过项修订；该分支用于隔离修订，不绕过实现门槛 |
| 1 | 设计定稿（设计轨） | D-INT / D-TASK / D-OUT / D-TPL、R1～R5、T1～T5 的设计定义 | 波次 0.5 | 第 5/6 章及 §14.4 的完整设计稿（包括未来 `template-contract.md` 的 Schema/词表/default profile 内容）；在评审修复分支内更新设计规格 | 设计轨评审材料完整，可逐项按 D1～D5 判定 | 先冻结能力边界、数据模型和模板契约 |
| 2 | 规则定稿（规则轨） | SKILL-R、契约规则、G2 唯一来源规则、兼容/诚实性规则 | 波次 1 | `SKILL.md`、`decision-routing`、契约 schema 与规则映射的变更规格；在评审修复分支内更新规则规格 | 规则轨评审材料完整，可逐项按 RU1～RU5 判定；前置规格不依赖尚未开发的脚本或 CI 产物 | 规则必须建立在已定稿设计上；实现证据留到波次 4/5 |
| 3 | 独立满分门与功能实现准入 | D1～D5、RU1～RU5 独立复核 + G1 基线门 | 波次 0～2 | 两份独立评分记录、缺陷清单或通过结论 | **设计轨 10/10、规则轨 10/10，且分支仍基于已核验的全绿 main commit**；满足后才允许开始功能实现 | 这是功能实现前硬门槛；评分未满分退回波次 1/2，不得以分支已创建为由提前实现 |
| 4 | 核心实现 | 规范文件落地、S-INT、S-TPL → S-GEN → S-VAL | 波次 3 | `SKILL.md`/references/`template-contract.md` 等规范文件、契约脚本、模板解析/适配、渲染与校验脚本 | `selftest_intake.py` 等契约测试通过；默认模板规范化结构/行为零回归；RU2/RU3 实现后证据满足 §13.6 与 §14.3.6/§14.5.2 | 仅在设计/规则冻结并获准后实现，按解析→渲染→校验串行推进 |
| 5 | 场景与映射集成验收 | EVAL-32～35 可执行化、G2 映射生成与校验、CI 集成 | 波次 4 | 可运行 EVAL 场景、映射表、CI 报告 | 新增场景可运行；映射五层完整；相关 CI/selftest 全通过；失败项回到波次 4 或必要时波次 1/2 修订 | 场景定义在波次 1/2 完成，执行器与映射在实现后集成验证 |
| 6 | 实践留证（不评分） | CAP-01～04、CAP-05/08、宿主冒烟、CAP-09～11 | 波次 5 | 评测报告、原始产物、证据索引、版本化记录 | 标注已验证/未验证；不把未运行场景写成已验证 | 真实 Agent 与宿主行为受模型/环境影响，只留证不计入设计/规则评分 |

**门禁边界**：波次 0 全绿是创建评审修复分支的前置条件；波次 0.5 只授权在隔离分支上修订设计/规则规格，不授权功能实现。波次 3 的双轨 10/10 是开始功能实现的硬门槛。波次 4/5 的测试与 CI 是实现质量证据，不得反向替代或提前宣称设计/规则评分。实现中若发现设计缺陷，必须暂停相关实现，回到波次 1/2 修订并重新独立评分；不得以“代码能跑”豁免设计/规则门槛。

### 13.5 设计轨 10 分评分表（每项 2 分，二元判定）

| 项           | 分 | 达标判据（须全部满足）                                                                                                                                     |
| ----------- | - | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| D1 意图识别设计   | 2 | 双信号（指令 × 材料）定义完整；5 条消歧规则齐备；冲突时先确认且不默认 `new_design`；`intent` 证据字段已定义                                                                             |
| D2 任务分类与路径  | 2 | 8 类 task_type 定义齐全（含需求侧 2 类）；每类阶段序列明确；`3R` 到 `semantic_review` 的工作流/契约映射明确；复合 `task_sequence` 唯一语法与 §14.1.3 一致；各 task 的阶段集合与 §14.1.4 一致；主任务映射可验证；需求侧严格只读                                                                  |
| D3 输出契约设计   | 2 | 5 类输出物各有存放位置与门禁；需求侧"不出 Excel / 不改 cases.json"为关键失败断言；诚实性表述约束明确                                                                                  |
| D4 模板解耦设计   | 2 | profile schema 字段完整（id / source / layout / columns / execution_result_key / validations / style_policy）；**`ir_binding.sources[]` 多来源 + `value_by_row_scope` 条件值 + 9 个语义 key 唯一词表（content 为步骤/前置条件唯一列级 key）齐备（§14.4.1/§14.4.5）**；机器可读 `row_rules` Schema 与规则类型（§14.4.2）齐全；`content_fingerprint` canonicalization / 失效规则（§14.4.4）可复算；冲突优先级（§14.4.3）、版本兼容、失败回退齐全；分层管线清晰；三种接入方式齐备；revision/compression/export_only profile 继承与 template_snapshot 不可变规则齐备；内置 default 零回归**含 §14.4.7 全 12 项行为**；差异披露规则明确 |
| D5 场景与复杂度匹配 | 2 | 24 场景（SC-01～24）逐条有输入 / 路由 / 阶段 / 输出 / 匹配度；过度与不足风险各列全；8 项检查清单可执行；效率口径定性且不估算                                                                      |

### 13.6 规则轨 10 分评分表（每项 2 分，二元判定）

| 项                 | 分 | 达标判据（须全部满足）                                                                                                                                      |
| ----------------- | - | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| RU1 SKILL.md 规则自洽 | 2 | 执行规则 1 含意图识别与模板选择；task_type 枚举 +2；交付底线改为按 profile 渲染；按需索引 + 需求侧任务 + `template-contract`；原规则 2～7 不改                                               |
| RU2 契约规则一致        | 2 | **分支前评分（规格完整性）**：task_type 新枚举、stage_execution 精确集合 +2 组、`intent` / `template` 可选字段、需求侧 assessment 规则齐全；`3R → semantic_review` 映射唯一；`semantic_review` 按 §14.1.4 集合唯一取值（quality=skipped / review=standard）；`artifacts_passing[]` 仅在 routing 根节点、六要素/source_manifest/rule_fingerprint/artifact_key/consume_as、生产者/消费者任务与阶段、不可变快照、`producer_task_id` / `producer_run_id`、AR-1～8、唯一组合语法及**确定性序列生成算法与完整正反例测试向量**均有完整可判定规格；旧报告兼容规则明确。**不要求波次 4 的生成器代码或运行结果作为分支前评分证据**。**实现后证据门禁**：波次 4 必须实现生成器并按规格穷举全部合法序列与负例；产物边、递归失效、DAG、快照与旧报告兼容测试全部通过，详见 §14.3.6。 |
| RU3 唯一来源          | 2 | **分支前评分（规格完整性）**：九列布局与 9 个语义 key 仅有一个拟定权威来源；`content` 为步骤/前置条件唯一 key，`step/precondition` 仅为 row_scope；`SKILL.md` / `field-spec` / layout / csv / build 脚本的引用/迁移清单、规则映射 manifest Schema、权威锚点、确定性生成算法、冲突/缺失/失效判据均完整。**不要求波次 5 的映射生成脚本、生成文件或 CI 运行结果作为分支前评分证据**。**实现后证据门禁**：波次 4/5 必须生成五层映射表并由 `validate_skill.py` 自动校验唯一来源、覆盖完整性与失效引用；结果须进入 CI，详见 §14.5.2。 |
| RU4 向后兼容          | 2 | 旧六类识别顺序优先、旧输入零回归；默认模板规范化结构与行为等同现状；仅在生成器确定性成立时附加逐字节一致门禁；`cases.json` schema v1 四数组不变；`intent` / `template` 为扩展字段                                                          |
| RU5 诚实性           | 2 | 需求侧不生成用例 / 不导出 Excel；不把 CI 通过写成行为通过、不把"已定义"写成"已执行"；模板差异显式披露；不宣称 L4/L5                                                                            |

### 13.7 实践轨：不评分留证清单

| 项                | 留证内容                               | 状态标注      | 不评分说明    |
| ---------------- | ---------------------------------- | --------- | -------- |
| CAP-01 全量评测      | 35 场景结果、commit / 模型 / 宿主 / 环境、原始产物 | 已验证 / 未验证 | 受模型与宿主波动 |
| CAP-02/03 复合与阻断  | 逐阶段产物核对记录                          | 已验证 / 未验证 | 同上       |
| CAP-04 宿主冒烟      | Codex / Claude Code 两宿主七项检查证据      | 已验证 / 未验证 | 宿主版本差异   |
| CAP-05/08 基线与版本化 | 成本 / 质量字段、跨版本趋势                    | 已采集 / 未采集 | 依赖评测数据   |
| CAP-11 兼容性矩阵     | OS / 中文路径 / 文件占用 / 在线权限证据          | 已验证 / 未验证 | 环境相关     |

> 纪律：实践轨结果只回填"状态 + 证据"，**不得反向修改设计轨 / 规则轨的满分结论**；若实践暴露设计缺陷，走波次 1/2 修复流程重新验收，而不是在评分表上打折。

### 13.8 依赖关系图

**图 13-1 改动依赖与波次**（灰 = 基线 / 实现与适配，青 = 设计轨，蓝 = 规则轨，黄 = 满分验收门，紫 = 实践留证）：

```mermaid
flowchart TD
    subgraph P0["波次0 · 基线准备（只读）"]
        G1["G1 核对最新 main 基线"]:::base
    end
    subgraph P05["波次0.5 · 隔离评审修复分支"]
        BR["从全绿 main 创建 review 分支"]:::base
    end
    subgraph P1["波次1 · 设计定稿（设计轨）"]
        D1["D-INT / D-TASK / D-OUT"]:::design
        D2["D-TPL 模板解耦设计"]:::design
        R1["R1~R5 路由设计"]:::design
        T1["T1~T5 模板设计"]:::design
    end
    subgraph P2["波次2 · 规则定稿（规则轨）"]
        SK["SKILL / 路由 / 契约规则规格"]:::rule
        CT["唯一来源与兼容规则"]:::rule
    end
    subgraph P3["波次3 · 功能实现准入门"]
        GATE{"设计 10/10、规则 10/10 且基线仍有效？"}:::gate
    end
    subgraph P4["波次4 · 功能分支核心实现"]
        SI["规范文件 + S-INT 契约脚本"]:::base
        ST["S-TPL 解析 / 适配"]:::base
        SG["S-GEN 渲染"]:::base
        SV["S-VAL 校验"]:::base
    end
    subgraph P5["波次5 · EVAL / 映射 / CI 集成"]
        EV["EVAL32~35 可执行化"]:::base
        MP["G2 映射生成与校验"]:::base
        CI["集成测试与 CI"]:::base
    end
    subgraph P6["波次6 · 实践留证（不评分）"]
        PR["CAP评测 + 双宿主冒烟 + 证据归档"]:::practice
    end

    G1 --> BR
    BR --> D1
    BR --> D2
    G1 --> GATE
    D1 --> R1
    D2 --> T1
    R1 --> SK
    T1 --> SK
    R1 --> CT
    T1 --> CT
    SK --> GATE
    CT --> GATE
    GATE -->|"满分 / 允许实现"| SI
    GATE -->|"满分 / 允许实现"| ST
    GATE -->|"设计未满分 / 退回"| D1
    GATE -->|"规则未满分 / 退回"| D2
    GATE -->|"基线失效 / 退回波次0"| G1
    SI --> SV
    ST --> SG --> SV
    R1 --> EV
    T1 --> EV
    CT --> MP
    SV --> EV
    SV --> MP
    SV --> CI
    EV --> CI
    MP --> CI
    CI --> PR

    classDef base fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef design fill:#cffafe,stroke:#0891b2,color:#083344
    classDef rule fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef gate fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef practice fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
```

> 图读法：波次 0 只读核对基线；波次 0.5 在 CI 全绿后创建隔离评审修复分支；波次 1/2 在该分支冻结设计与规则；波次 3 独立复核双轨 10/10，未满分不得开始功能实现；通过后进入波次 4 落地规范、契约、解析、渲染与校验；波次 5 集成 EVAL、映射和 CI；波次 6 进行真实实践留证。全程不含新增宿主适配任务。

### 13.9 与第 9 章路线图的对齐与纠偏

| 第 9 章阶段 | 本章波次 | 说明 |
|---|---|---|
| 阶段 0 文档基线 | 波次 0 | 对齐 |
| 阶段 1 治理基线 | 波次 0 | G1 先行，刷新评估基线 |
| 阶段 2 多任务意图识别 | 波次 1/2 设计与规则 + 波次 4 实现 + 波次 5 集成 | 先定设计/规则，过门后才实现 |
| 阶段 2.5 模板解耦 | 波次 1/2 设计与规则 + 波次 4 实现 + 波次 5 集成 | 与路由共享契约文件按波次合并 |
| 阶段 3 能力验证 | 波次 6 实践 | 真实评测留证，不评分 |
| 阶段 4/5 工程与质量优化 | 波次 6 实践延伸 | 不评分，仅留证 |

**纠偏点（v1.11）**：波次 0.5 允许在基线 CI 全绿后先创建隔离评审修复分支；波次 3 仍是不可豁免的功能实现前独立门，只有设计轨与规则轨均 10/10 才可开始波次 4。波次 5 是实现后的场景/映射集成验收，不是设计/规则评分门。宿主范围固定为 Codex / Claude Code，全程无新增宿主任务。

### 13.10 规则边界与定义明确性专项（v1.5.2 新增）

本章回应用户追问："规则边界问题、定义不明确问题，这次分析是否识别到、是否给出解决方案"。

#### 13.10.1 识别状态（诚实标注）

- **部分识别，但未成体系**：先前分析确实触及若干边界/定义问题，但分散在不同章节、以别的名义出现，没有以"规则边界 / 定义明确性"为独立维度集中梳理，也缺少针对性解决方案。
- **已触及的项**：R1（指令意图边界模糊、易默认 new_design）、R2（review 与需求评审的边界）、R4（专业分析映射分散）、T1/T2/T4（模板列定义、客户模板支持边界、列位置硬编码）、CAP-09（规范唯一来源漂移）、G2（文档与实现一致性）、§12.3 的"large≠deep / risk 范围级 / FAST 不共存"等边界纪律。
- **未识别的项**：多数"术语定义不明确"问题（如 confidence 阈值、risk=unknown 判定、"范围级强化"的粒度、需求侧"只读"的具体禁写清单、客户模板"支持范围保持不变"的精确边界）此前未列为独立问题。
- **本节补齐**：将上述分散项归并为 **BD 规则边界系列** 与 **DF 定义明确性系列**，逐项给出边界定义与解决方案，并纳入规则轨验收。

#### 13.10.2 BD 系列：规则边界问题与解决方案

| 编号   | 边界问题                                                       | 现状证据                                               | 风险                            | 解决方案（边界定义）                                                         | 落地载体                                       |
| ---- | ---------------------------------------------------------- | -------------------------------------------------- | ----------------------------- | ------------------------------------------------------------------ | ------------------------------------------ |
| BD-1 | `review`（评审用例）与 `requirement_review`（评审需求）边界不清             | R2：`review` 定义为"评审已有用例产物"，需求侧评审无独立类型               | 用户说"评审"时路由到错误任务、产物不符          | 按**作用对象**划界：对象=用例产物→`review`；对象=需求文档→`requirement_review`；写入判定表    | decision-routing §4 + intent.material_type |
| BD-2 | `requirement_quality_analysis` 与 `requirement_review` 边界不清 | §5.2 已有定性区分（客观评估 vs 评审意见），但无硬性判据                   | 两类需求侧任务互相串味                   | 按**产出形态**划界：出"分档+可行性结论"→质量分析；出"逐条位置/问题/建议"→评审意见；用户未明确时先确认          | §5.2 边界表 + 输出契约                            |
| BD-3 | 设计类任务（new_design）与需求侧只读任务边界                                | §5.1"单一基线"原则，需求侧禁写用例                               | 需求侧任务误生成 Excel / 改 cases.json | 定义**只读禁写清单**：禁建/改 cases.json、禁进 1–2A/2B/2C、禁导出 Excel；仅写 work/ 报告   | EVAL-32/33 关键失败断言 + §5.6                   |
| BD-4 | 修订（revision）与新设计（new_design）边界                             | §4.1 识别顺序①"改基线→revision"                           | 小改动被当新设计重跑全流程                 | 按**是否已有基线 + 是否改基线**划界：已有 cases.json 且目标为改动→revision；无基线→new_design | decision-routing §4 + revision_impact      |
| BD-5 | `risk_enhanced` 与 fast / deep 的模式边界                        | §12.3：FAST 与 risk_enhanced 不共存；risk 只做范围级          | 既要 fast 又强化、或全局 deep 过度投入     | 硬规则：risk 强化是**范围级 overlay**，base_mode 至少 standard；需强化时禁用 fast      | decision-routing §3/§7 + §12.3.2           |
| BD-6 | 客户模板"支持范围保持不变"的精确边界                                        | T2：`field-spec.md` §9 明示"不复制样式/合并/公式/原验证/辅助 sheet" | 承诺过度复刻或静默漏列                   | 固定边界：只映射表头与值 + 语义 key；样式/公式/合并/辅助 sheet 明确不支持；差异显式披露               | template-contract.md + §6.8                |
| BD-7 | 模板 profile 改变时修订任务的适用性边界                                   | §6.6"更换 profile 须重算映射并提示用户"                        | 换模板后 case_uid 引用/编号错位         | 定义：revision 中**不得静默换 profile**；换 profile 触发重新映射 + 引用核对 + 用户确认      | §6.6 + revision_gate_contract              |

#### 13.10.3 DF 系列：定义不明确问题与解决方案

| 编号   | 定义不明确项                 | 现状                        | 风险                            | 解决方案（明确定义）                                                         | 落地载体                                  |
| ---- | ---------------------- | ------------------------- | ----------------------------- | ------------------------------------------------------------------ | ------------------------------------- |
| DF-1 | confidence 的取值与阈值未定义   | §4.1 提到 confidence，但无取值口径 | fast 五条件中 confidence=high 无判据 | 定义 confidence 取值（high/medium/low）及 high 的判定条件；与四维评估一致性挂钩           | decision-routing §2/§3                |
| DF-2 | risk=unknown 的判定与处置未定义 | 旧口径未区分设计类与需求侧分析类 | 直接判 none 导致投入不足，或需求分析误启用设计强化 | 设计类任务：定义 unknown 触发条件并对可识别范围保守强化；需求侧分析类：只报告 unknown 与待确认事项，强制 `risk_overlay=none`、`risk_scopes=[]` | §14.5 DF-2 + decision-routing 风险规则 |
| DF-3 | "范围级强化"的粒度未定义          | §12.3"强化落到具体 REQ/TMP 范围"  | 强化范围随意、无法验收                   | 设计类任务定义粒度=到 REQ/TMP 编号级并列出 risk_scopes；需求侧分析类只记录风险信号，不启用 risk_scopes/overlay                      | risk_overlay.risk_scopes 契约           |
| DF-4 | "只读"任务的具体禁写集合未定义       | §5.1/§5.6 定性描述            | 边界靠理解、易越界                     | 枚举禁写产物清单（cases.json、Excel、progress.json 状态/检查点字段、设计检查点）+ 允许写清单（work/ 报告/意见；复合任务仅允许扩展 progress.json.artifacts） | §5.6 输出契约 + EVAL 断言                   |
| DF-5 | "语义 key"的取值域未定义        | §6.3 给出 key 示例但未成词表       | 客户模板映射不一致、校验失效                | 建立语义 key 标准词表（case_id/content/expected/execution_result 等）；step/precondition 仅为 row_scope，不是独立 key + 别名映射规则  | template-contract.md §词表              |
| DF-6 | "默认模板零回归"的判定口径未定义 | 多处旧口径写"逐字节对齐" | ZIP 元数据可能造成假失败 | 规范化工作簿结构/行为与基准一致 + 契约测试全绿 + 旧样例回放通过；仅生成器具备确定性时附加逐字节比较 | §14.4.7 + EVAL-35 门禁 |
| DF-7 | "客户模板差异披露"的范围未定义       | §6.8"报告具体差异"              | 披露不充分或过度曝光                    | 定义必披露字段（unmapped_columns/degraded_notes/关键列缺失）+ 披露格式               | intake_report.json.template + §6.6    |

#### 13.10.4 落地与验收

- **落地位置**：BD-1～2 进 decision-routing §4 判定表与 §5.2；BD-3/DF-4 进 §5.6 输出契约与 EVAL 断言；BD-5/DF-2/DF-3 进 decision-routing §2/§3/§7 与 risk_overlay 契约；BD-6/DF-5/DF-7 进 template-contract.md；BD-7 进 §6.6 与 revision 门禁；DF-1 进 §2/§3；DF-6 进 §6.7 与 EVAL-35。
- **波次归属**：全部落在**波次 1（设计轨）与波次 2（规则轨）**——边界与definition 属于设计/规则范畴，非实现或实践；在满分门前必须完成。
- **验收方式**：并入规则轨 RU1/RU2/RU5 的达标判据——每条 BD/DF 须有明确书面定义 + 至少一个契约字段或 EVAL 断言承载；缺任一即对应 RU 项不满分，退回波次 1/2 修补。
- **口径纪律**：定义必须可判定（有取值、有阈值、有正反例），不接受"视情况""合理判断"等不可验收表述；否则规则轨不予满分。

### 13.11 多轮执行的产物识别与复用（v1.5.3 新增）

本章回应："多轮执行时能否识别到前面的文档，从而减少重新分析？"结论分两层——**同一任务跨会话续跑：已完整实现，是既有能力；复合任务间前序产物消费：契约缺口，需补设计**。依据为 `references/agent-execution-contract.md` 实读，不引入未验证假设。

#### 13.11.1 已实现：同一任务的跨会话恢复与局部复用（非缺口）

现有契约已把"识别前面文档、避免重跑"做成强制机制，证据如下：

| 机制        | 契约条款（`agent-execution-contract.md`）                                                  | 对"减少重新分析"的作用        |
| --------- | ------------------------------------------------------------------------------------ | ------------------- |
| 检查点恢复     | §2：新会话先读 `progress.json`、`cases.json` 及来源清单，验证文件存在 / JSON 可解析 / 契约版本 / 关键关联；非零退出不得续跑 | 自动识别前序产物，不凭进度标记跳过校验 |
| 最后有效检查点续跑 | §2：只从最后一个有效检查点继续，先算受影响范围，再重做依赖该范围的步骤；**不得无故重跑或覆盖未受影响的用户数据**                          | 直接减少重复分析的核心条款       |
| 进度重建      | §2：进度缺失或与实际文件矛盾时以可验证的实际文件为准重建；无法确认来源/版本则 `BLOCKED`，不猜测                               | 文档与进度不一致时仍能识别真实产物   |
| 状态-产物对应门  | §1：每个状态（SOURCE_READY→…→DELIVERED）规定必须留下的可恢复产物；`progress_contract.py` 按状态强制检查         | 前序产物是否"可复用"有客观判据    |
| 最小回归范围    | §6 变更类型矩阵：来源/需求/TMP/用例/编号/门禁/仅模板变化各有明确回归范围，**未受影响范围复用**                              | 需求变化不重跑全流程，只回归依赖闭包  |
| 校验指纹新鲜度   | §6/§10：任一内容变化使指纹失效，禁止复用旧 `VALIDATED`/`EXPORTED`；须重新封存                                | 防止错误复用过期产物，保证复用安全   |
| 澄清作增量来源   | §3：澄清答复作为原任务基线的**增量来源记录**，不默认启动全新设计；沿用原任务 ID、基线、输出路径（§5）                             | 多轮澄清不会重建基线或新文件      |

**结论**：用户所说的"多轮执行识别前面文档、减少重新分析"——在**同一任务的续跑、修订、澄清、风险收敛**场景下，现有契约已完整覆盖且是硬性要求，无需新增能力。此前 SDD 第 8.2 节 CAP-05/§12.4 的"局部重算"杠杆也源于此。

#### 13.11.2 缺口：复合任务间"前序产物识别与消费"未定义

| 缺口                   | 表现                                                                                                                             | 证据                                                   |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------- |
| P1 跨任务产物传递无契约        | 复合序列（如 `requirement_review→new_design`、`review→revision`）中，前序任务产物（质量报告、评审意见）如何被后序任务"识别并作为输入"，`stage_execution` 只定义阶段集合，未定义产物传递 | §5.5/§5.7 只有阶段序列与 task_type，无 `artifacts_passing` 字段 |
| P2 需求侧报告无稳定引用名       | 需求质量报告 / 需求评审意见写入 `work/`，但无约定的文件命名与引用键，后序任务难以确定性识别                                                                            | §5.6 仅"位于 work/，用户要求时另出 Markdown"                    |
| P3 复用与重分析的边界未在复合场景定义 | 单一任务有 §6 最小回归矩阵，但跨任务的"哪些前序结论可直接消费、哪些必须重新验证"未列明                                                                                 | §10 仅覆盖路由变更，不覆盖跨 task_type 传递                        |

#### 13.11.3 解决方案

| 缺口 | 方案（摘要；权威定义见 §14.3 六要素闭环）                                                                                                               | 落地载体                                                     | 波次     |
| -- | ------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------ |
| P1 | 在 **routing 根节点**增加 `artifacts_passing[]`（权威路径，不嵌套在 `stage_execution` 内）：声明前序产物作为后序输入（如需求评审意见 → new_design 的 open_questions、用例评审意见 → revision 的 review_findings、revision → compression 的 cases 基线）。须含产物版本 / 来源身份 / 内容指纹 / source_manifest 与需求版本 / rule_fingerprint / 失效条件 / 消费前验证六要素，并使用不可变快照 | 波次 1/2 冻结规则规格；波次 4 在 `decision-routing.md` / `agent-execution-contract.md` / `intake_contract.py` 落地；波次 5 集成验证 |
| P2 | 为需求侧报告、用例评审记录及复合任务用例阶段快照定义稳定引用键；引用值指向按 `routing.run_id` 隔离的不可变路径并登记到 `progress.json.artifacts`（既有可扩展字段），后序按引用键识别，不靠文件名猜测 | 波次 1/2 定义契约；波次 4 落地 run_id 路径与原子引用登记；波次 5 验证 |
| P3 | 新增"跨任务复用矩阵"：明确前序产物哪些可直接消费（如已确认需求边界、可测试性结论）、哪些须重验（如风险范围、校验指纹、身份映射），沿用 §6 新鲜度规则；前序缺失须显式降级 / 阻断 | 波次 1/2 定义；波次 5 集成验证 |

**纪律**：产物复用不等于跳过门禁——消费前序产物仍须验证其指纹/契约版本有效（复用 §10 新鲜度规则）；需求正文或规则变化后，前序结论按 §6 最小回归矩阵失效并只重算受影响范围。复用收益是"少走不该走的路"，不是"降低合格门槛"。产物传递的完整字段结构、失效条件、消费前验证与缺失策略见 §14.3（本版权威定义）。

#### 13.11.4 验收（并入规则轨）

- RU2 增补：routing 根节点支持 `artifacts_passing[]`（权威路径）且六要素、`source_manifest`、`rule_fingerprint`、`artifact_key` / `consume_as`、`producer_task_id` / `producer_run_id` 齐全；需求分析、用例评审、用例基线三类传递边均有正反例；旧任务无该字段仍通过；新增产物稳定引用键与不可变快照写入 `progress.json.artifacts`。
- RU3 增补：跨任务复用矩阵与 §6 新鲜度规则一致，无"可直接消费却要求重跑"或"须重验却跳过"的错配。
- 实践轨仅留证：记录复用前后的对比（哪些阶段被跳过、哪些被重算、产物指纹状态），不评分。

---

## 14. 阻断问题修订与达标复核（v1.6 建立，v1.7/v1.8 按独立评审持续收敛）

本章回应独立评审给出的 **7.5/10「暂不达标」** 结论。评审的 4 项阻断问题**全部成立**：本版以仓库真实契约（`scripts/intake_contract.py`、`references/decision-routing.md`、`references/agent-execution-contract.md`、`references/field-spec.md` 重新实读，commit `48e8c21`）为准逐项修订。本章为**权威定义**：与前文（第 5/6/7/13 章）冲突时，以本章为准；前文合理架构主线不变。

### 14.0 评审结论与修订原则

| 评审发现 | 本版处理 |
|---|---|
| 总体 7.5/10，暂不达标 | 接受结论；不进入实施，先修订到"设计轨 10/10、规则轨 10/10"再评审 |
| 阻断：任务路由与现有契约不兼容 | §14.1 给出两个新 task_type 的完整组合规则、合法序列、主任务判定、精确 stage 集合 |
| 阻断：单任务/复合任务 `stage_execution` 矛盾 | §14.2 明确两种契约结构与字段出现条件 |
| 阻断：跨任务产物复用不完整 + 文档矛盾 | §14.3 六要素闭环 + 修复 §7.3/§13.11 的 `progress.json` 表述（已改） |
| 阻断：Template Profile 未达可实现程度 | §14.4 补齐 IR 映射、逐步骤行、冲突优先级、版本兼容、失败回退、零回归完整行为清单 |
| P1/P2 其他项 | §14.5 逐项落实 |
| 达标标准 5 项 | §14.6 达标自查表（对照评审 5 项 + 双轨 10 分） |

**修订原则**：① 以可执行校验器为准——凡写入的契约字段必须能被 `intake_contract.py` / `progress_contract.py` 校验；② 不推倒合理架构——保留意图识别、需求侧只读、Template Profile 分层、双轨满分验收四条主线；③ 定义可判定——每条规则有取值、集合、正反例；④ 修一处查全文——同一事实（如 `progress.json`）在所有章节口径一致。

---



### 14.1 阻断问题 1：任务路由与现有契约完整化

#### 14.1.1 既有契约事实（实读 `scripts/intake_contract.py` @ SHA dcb7487）

以下内容描述**当前基线实现**，不是本 SDD 的目标扩展规则。表中旧 task_type、旧排序、旧主任务优先级及旧组合限制是兼容性基线；目标扩展只能在明确列出的新增分析链中增加行为，不得反向放宽旧序列。

| 契约点 | 当前基线事实（`_sequence_errors` / `validate_routing` 实读） |
|---|---|
| 合法 task_type 集合 | `ROUTING_TASKS = {new_design, revision, review, compression, tmp_only, export_only}`；`task_sequence` 每个元素必须属于此集合 |
| 设计阶段集合 | `DESIGN_TASKS = {new_design, revision, tmp_only}`；决定是否需要 `assessment` 与非 `not_applicable` 模式 |
| review 位置与后继 | `review` 若在序列中必须是首位，且只能跟 `revision` 或 `compression`；不能与 `new_design` / `tmp_only` 组合 |
| new_design 组合 | 复合任务中 `new_design` **只能**与 `compression` 组合，序列恰为 `[new_design, compression]`；不得追加 `export_only` |
| revision 组合 | `revision` 可单独执行；复合时可为 `[revision, compression]` 或 `[revision, compression, export_only]` |
| tmp_only | 不可与其他阶段组合 |
| compression / export_only | `[compression, export_only]` 合法；`export_only` 必须末位，且不能直接跟在 `new_design` 或 `tmp_only` 后 |
| 排序表 | `order = {review:0, new_design:1, revision:1, tmp_only:1, compression:2, export_only:3}`；序列必须按此非降序 |
| 最多一个设计阶段 | 序列中 `new_design/revision/tmp_only` 至多 1 个 |
| 主任务判定 | `primary` 按 `(revision, new_design, tmp_only, compression, review, export_only)` 首次命中；**必须等于** `task_type` |
| 精确集合校验 | 复合任务 `required_stages` / `skipped_stages` 必须与 `required_by_task` / `skipped_by_task` **集合完全相等**（不接受子集），且不相交 |

**当前基线允许的既有复合序列（精确集合）**：

- `[review, revision]`
- `[review, compression]`
- `[review, revision, compression, export_only]`
- `[new_design, compression]`
- `[revision, compression]`
- `[revision, compression, export_only]`
- `[compression, export_only]`

上述事实仅用于描述 `intake_contract.py @ dcb7487` 的当前基线。新增分析任务后的目标组合规则统一由 §14.1.3 定义；目标规则不得改变以上既有序列的合法性，也不得把当前基线明确拒绝的序列默认为兼容行为。
**既有精确集合（逐字抄录，作为扩展基线，禁止改动旧值）**：

| task | required_stages | skipped_stages |
|---|---|---|
| new_design | requirement_perception, business_testability, req_tmp_analysis, functional_cases, coverage_check, semantic_review | （空） |
| revision | requirement_perception, business_testability, req_tmp_analysis, functional_cases, coverage_check, semantic_review | （空） |
| tmp_only | requirement_perception, business_testability, req_tmp_analysis, coverage_check, semantic_review | functional_cases, e2e_cases |
| review | coverage_check, semantic_review | requirement_perception, business_testability, req_tmp_analysis, functional_cases, e2e_cases, risk_analysis |
| compression | coverage_check, semantic_review | requirement_perception, business_testability, req_tmp_analysis, functional_cases, e2e_cases, risk_analysis |
| export_only | structural_validation, export_validation | requirement_perception, business_testability, req_tmp_analysis, functional_cases, e2e_cases, risk_analysis, semantic_review |

> 注：`export_only` 的 `required_stages` 使用门禁名 `structural_validation`/`export_validation`（不在 `STAGE_KEYS` 中，靠 `allowed_stage_names` 并集放过）。新任务不得仿此例外，除非同步扩展 `allowed_stage_names`。

#### 14.1.2 关键发现：需求侧任务不能被当作"非设计任务"简单塞入

评审指出 SC-21 无法通过，其根因比表面更深：`validate_routing()` 只有 **has_design / 非设计** 二分。非设计分支强制 `requirement_perception`、`business_testability`、`req_tmp_analysis` 等设计阶段全部 `skipped`，且 `base_mode=not_applicable`、`risk_overlay=none`。但需求侧任务的**本质工作就是需求感知与可测试性分析**——若归入非设计分支，契约会强制跳过它唯一要做的事，自相矛盾。

**解决方案**：引入第三类 `ANALYSIS_TASKS`，在契约中与设计任务、非设计任务三分，而不是复用现有二分。下表的 `base_mode` 是该任务作为单任务根节点时的值；复合任务根节点仍由主任务决定（§14.1.4）。

| 任务类别 | 成员 | assessment | base_mode | 设计专属阶段 | 语义复核 |
|---|---|---|---|---|---|
| 设计类 `DESIGN_TASKS` | new_design, revision, tmp_only | 必填完整六字段 | fast/standard/deep | 按模式 | standard/deep |
| 分析类 `ANALYSIS_TASKS`（新增） | `requirement_quality_analysis` / `requirement_review` | 必填需求侧子集（见 §14.1.4） | `not_applicable` | 复用需求感知/可测试性，跳过功能/E2E 用例阶段 | 分别为 `skipped` / `standard`（均不出 Excel） |
| 非设计类 | review, compression, export_only | 不强制 | `not_applicable` | 全 skipped | standard/deep 或 export 跳过 |

#### 14.1.3 新增两个 task_type 的完整组合规则

**新增枚举**：`ROUTING_TASKS` 扩展为八类，追加 `requirement_quality_analysis`、`requirement_review`；`ANALYSIS_TASKS = {requirement_quality_analysis, requirement_review}`。

**合法序列定义（v1.10：显式产生式为唯一权威来源，序列全集由程序生成）**

记 `A` = 分析类（`requirement_review` / `requirement_quality_analysis`），`D_case` = 用例设计类（仅 `new_design` / `revision`，不等同于完整 `DESIGN_TASKS`；`tmp_only` 虽属设计类，但不消费需求分析产物，因此明确排除）。以下语法是唯一权威定义；合法序列全集、总数及测试参数必须由 `scripts/selftest_intake.py` 按语法展开生成，禁止手工维护第二套白名单。

```text
A := requirement_review | requirement_quality_analysis

单任务 := A | new_design | revision | review | compression | tmp_only | export_only

新增分析复合链 :=
    A new_design
  | A revision
  | A revision compression
  | A revision compression export_only

既有复合链 :=
    review revision
  | review revision compression export_only
  | review compression
  | new_design compression
  | revision compression
  | revision compression export_only
  | compression export_only

合法任务序列 := 单任务 | 新增分析复合链 | 既有复合链
```

**语法解释与生成器契约**：以上采用显式产生式，不使用嵌套可选项表达后缀。特别是 `review revision compression export_only` 是一个完整产生式；不存在 `review revision compression` 产生式。`A` 在展开时分别替换为 `requirement_review` 与 `requirement_quality_analysis`。生成器必须逐个展开产生式、按 task_type 笛卡尔展开 `A`、去重并按固定字典序输出；不得自行推导额外后缀，也不得用“前缀合法”推断更长序列合法。当前语法展开结果用于测试报告，不把序列总数写成第二个权威常量。

**主任务映射校验**：对生成的每条序列，按 AR-8 的优先级计算 `primary`，并断言 `primary == task_type`。具体地，`A→new_design` 的 `task_type=new_design`；`A→revision` 及其压量/导出后缀的 `task_type=revision`；`review→revision` 的 `task_type=revision`；`review→compression` 与 `compression→export_only` 的 `task_type=compression`；单任务的 `task_type` 等于自身。该映射是生成器的第二个独立断言，不以序列合法性替代主任务校验。

约束补充：
- 复合任务中的 `requirement_quality_analysis` 产物封存到 `work/artifacts/<routing.run_id>/requirement_quality_report.json`；`requirement_review` 产物封存到 `work/artifacts/<routing.run_id>/requirement_review.json`，分别登记稳定引用键并按 §14.3 传递。单任务时写入 `work/` 普通交付路径，不创建 `progress.json`。
- `A` 只能出现在复合序列首位，最多一个；`A` 后必须且只能有一个 `D_case` 阶段。若该设计阶段为 `new_design`，分析链仅允许 `[A, new_design]`；若为 `revision`，可继续追加 `compression`，再可选末位 `export_only`。该差异用于保持 `new_design` 不得追加 `export_only` 的既有契约。
- `review` 只能首位；其后可选 `revision` 或 `compression`。若选择 `revision`，只允许继续追加完整后缀 `compression → export_only`；若直接选择 `compression`，序列止于 `compression`，不得追加 `export_only`。不得生成 `[review, revision, compression]`。
- `new_design` 的复合链仅允许 `[new_design, compression]`，不得追加 `export_only`；`revision` 的复合链允许 `[revision, compression]` 或 `[revision, compression, export_only]`。`new_design`、`revision` 不得同序列共存。
- `tmp_only` 只能单独执行；`export_only` 只能末位且必须有前序可导出的用例基线；任何阶段不得重复。
- 全序列必须满足 `order` 非降序：`{review:0, requirement_quality_analysis:0, requirement_review:0, new_design:1, revision:1, tmp_only:1, compression:2, export_only:3}`；不得同时包含 `review` 与分析类任务。
- 本节语法是**目标契约**的唯一权威来源，但不得覆盖或放宽 §14.1.1 所列的当前基线兼容性约束。所有既有合法序列必须继续通过；当前基线明确不允许的序列不得因语法简写而变为合法。新增行为仅限本节明确列出的分析链，且必须由正向与反向测试证明边界。

**关键判定（明确回答分析链与导出链的边界）**：

| 问题 | 判定 | 理由 |
|---|---|---|
| `A → compression` / `A → export_only` | **非法** | 分析报告不产生用例基线，不能直接压量或导出 |
| `A → D_case` | **合法** | 分析结果作为用例设计/修订输入，设计阶段重新执行自身门禁 |
| `A → new_design → compression` | **非法** | `new_design` 的既有复合契约只允许 `[new_design, compression]`，不因前置分析任务而扩大后继集合 |
| `A → revision → compression` | **合法** | 修订既有用例基线后可压量 |
| `A → revision → compression → export_only` | **合法** | 复用既有用例基线修订后再压量导出 |
| `A → tmp_only` / `A → review` / `A → A` | **非法** | 不符合分析链单一入口与唯一设计阶段约束 |

**`export_only` 基线解析与兼容规则**：
- `task_sequence` 含 `export_only` 时，必须在导出前解析到唯一、当前有效的用例基线；此规则是运行前置门禁，不新增必填 routing 字段，避免破坏既有 `export_only` 输入结构。
- 若同一 `task_sequence` 中存在更早的 `revision` / `compression`，使用本次运行最后一个 `compression` 阶段封存的 `progress.json.artifacts.cases_compression` 快照作为导出基线；否则（单任务 `[export_only]`）使用 `progress.json.artifacts.cases` 指向的既有基线。
- 基线必须存在、schema v1 可解析、通过现有结构/语义校验，且其当前内容指纹与已封存指纹一致；状态必须为现有契约认可的可导出状态（`VALIDATED` 或其后继 `EXPORTED`）。同时必须解析 `progress.json.artifacts.template_snapshot`，校验 profile schema 版本、profile 版本与 `content_fingerprint`；缺失/不兼容按 §14.4.4/§14.4.6 阻断或走经确认的 legacy 推断。缺失、过期、状态不符或指纹不一致均阻断导出，不得回退到空表或旧文件。
- 该解析结果仅作为本次执行的内部 `export_baseline` 证据，不额外写入 `routing`；校验复用现有 cases/progress 契约，除非实现评审证明现有校验能力不足，不得擅自改写状态机。

**组合规则（对应 `_sequence_errors` 的补丁，逐条可单测）**：

| 编号 | 规则 | 与既有规则的衔接 |
|---|---|---|
| AR-1 | 分析类可作为单任务，也可作为复合序列唯一的首个分析阶段 | 分析任务不能出现在中间或末位 |
| AR-2 | 分析类阶段最多一个；两个分析任务不共存 | 防止需求质量分析与需求评审阶段重复 |
| AR-3 | 分析类后必须且只能接一个用例设计阶段 `D_case`（`new_design` 或 `revision`，不含 `tmp_only`） | 不允许分析报告直接进入压量/导出 |
| AR-4 | 分析链若接 `new_design`，序列止于 `new_design`；若接 `revision`，可追加 `compression`，再可选追加末位 `export_only` | 保持 `new_design` 的既有后继限制；revision 可复用既有导出链 |
| AR-5 | `review` 只能首位；后续可选 `revision` 或 `compression`；直接接 `compression` 后不得再追加 `export_only` | 与既有评审先行语义一致 |
| AR-6 | `review → revision` 后可结束；若继续追加，只允许完整后缀 `compression → export_only`；`review → compression` 到此结束 | 保留既有 `[review, revision, compression, export_only]`，禁止新增 `[review, revision, compression]` 与 `[review, compression, export_only]` |
| AR-7 | `new_design` 复合链仅为 `new_design → compression`；`revision` 复合链为 `revision → compression → (export_only)?`；`tmp_only` 不可组合 | 保留两类设计任务不同的既有后继约束 |
| AR-8 | 主任务优先级为 `(revision, new_design, tmp_only, compression, review, export_only, requirement_review, requirement_quality_analysis)`；复合分析链由设计阶段作为主任务 | 主任务必须等于 `task_type` |

**全集生成与穷举测试（替代手工 27 条列表）**：

1. `selftest_intake.py` 必须实现本节语法的确定性展开器，生成全部合法序列；生成结果同时用于正向断言和测试报告。
2. 生成器必须去重，并校验每条序列满足：任务枚举合法、阶段顺序合法、设计阶段最多一个、分析阶段最多一个且仅首位、`tmp_only` 不组合、`export_only` 末位且有可导出基线、主任务判定正确。
3. 负向测试按约束生成最小反例，至少覆盖：分析非首位、两个分析任务、`A→compression`、`A→export_only`、`A→tmp_only`、`A→review`、两个设计阶段、`review` 非首位、重复阶段、排序倒置、无基线 `export_only`。
4. 文档不得手工写死合法序列总数。CI 输出生成数量、序列清单及校验摘要；本版按显式产生式独立展开得到 23 条作为当前自检结果，但 23 不得写成第二个权威常量；文档始终以“由语法生成的全集”为准。
5. `export_only` 基线门禁须分别测试：单任务外部基线存在且有效时通过；无 `progress.json.artifacts.cases`、文件缺失、schema 不兼容、未达 `VALIDATED`、指纹过期时阻断；复合序列必须消费本次最后一个 `compression` 阶段封存的 `cases_compression` 不可变快照。
6. 必须对以下近似序列做反向断言：`[review, revision, compression]`、`[review, compression, export_only]`、`[new_design, compression, export_only]`、`[A, new_design, compression]`、`[A, revision, export_only]` 均非法；其中 `A` 两个具体 task_type 均须分别测试。不得仅测试“明显错误”的乱序输入。

#### 14.1.4 两个新任务的精确 stage 集合与 assessment 规则

**解释边界**：下表定义的是每个 `stage_execution[i].task` 的阶段集合，不直接覆盖复合 routing 根节点的 `base_mode` / `assessment` / `execution_plan`。复合任务根节点三者统一由 `task_type`（主任务）决定；例如 SC-21 的 `requirement_review` 子阶段按需求评审集合执行，但根节点 `task_type=new_design`，故顶层评估与设计计划按 `new_design` 判定。

**新增精确集合（`required_by_task` / `skipped_by_task` 补丁，集合完全相等校验）**：

| task | required_stages（精确） | skipped_stages（精确） |
|---|---|---|
| requirement_quality_analysis | requirement_perception, business_testability, coverage_check | req_tmp_analysis, functional_cases, e2e_cases, risk_analysis, semantic_review |
| requirement_review | requirement_perception, business_testability, coverage_check, semantic_review | req_tmp_analysis, functional_cases, e2e_cases, risk_analysis |

**`3R` 与契约阶段键的唯一映射**：

| 工作流展示值 | 适用 task_type | 契约阶段键 | `required_stages` / `execution_plan` 写法 | 输入对象与输出 |
|---|---|---|---|---|
| `3R` | `requirement_review` | `semantic_review` | 只写 `semantic_review`；不得写 `3R` | 输入需求文档；输出编号需求评审意见 |
| `3`（用例评审） | `review` | `semantic_review` | 只写 `semantic_review` | 输入既有用例基线；输出用例评审记录 |
| `7` | 所有任务 | `coverage_check` 或相应收尾门禁，按 task 精确集合 | 仅使用 §14.1.4 列出的契约阶段键 | 任务收尾与交付检查 |

`3R` 是工作流层的展示别名/宏阶段，不是契约枚举；不得扩展 `STAGE_KEYS`，也不得将 `3R` 写入 `required_stages`、`skipped_stages`、`execution_plan` 或 `artifacts_passing.from_stage/to_stage`。`artifacts_passing` 的 `from_stage` / `to_stage` 一律使用 `semantic_review` 等正式契约阶段键。两个 `semantic_review` 的业务语义由 `task_type`、阶段输入对象和产物类型区分，不以新增阶段键区分。

> 设计理由：分析类任务必须执行"需求感知 + 可测试性"（否则无法分析），保留 `coverage_check` 作为一致性核对；**跳过功能用例/E2E 生成**（`functional_cases`/`e2e_cases`）与风险强化专属阶段（`risk_analysis`），因此"不出用例、不出 Excel"由契约而非仅由文档约束。`requirement_review` 额外保留 `semantic_review`（逐条意见需语义复核）；质量分析为客观分档，用 `coverage_check` 核对即可。`allowed_stage_names` 无需扩展（全部为既有 `STAGE_KEYS` 成员）。

**assessment 规则（解决 §5.7 悬而未决的"需求侧 assessment"）**：

- `validate_routing()` 的 assessment 判定从 `has_design` 二分扩展为三分：`has_design` → 必填完整六字段；`has_analysis` → 必填需求侧子集；非设计 → 不强制。
- 需求侧子集：`input_quality`、`risk`、`confidence` 必填（取值沿用既有枚举），`signals` 必填（可为空数组）；`scope`、`complexity` **不强制**（需求侧不做设计模式选择），但若填写须为合法枚举。
- `route.base_mode` 对分析类强制 `not_applicable`；`risk_overlay` 对分析类强制 `none`、`risk_scopes` 必须为空——需求侧只识别并**报告**风险信号，不执行设计风险强化。
- `execution_plan` 对分析类：`requirement_perception`/`business_testability` 必须 `required`（这是分析类存在的前提，区别于非设计类的全 skipped）；`functional_cases`/`e2e_cases` 必须 `skipped`；`coverage_check` 必须 `required` 或 `compact`。`semantic_review` **按 analysis 子类且与上表精确集合逐字一致**：`requirement_review = standard`（在 required 集合内，逐条意见需语义复核），`requirement_quality_analysis = skipped`（在 skipped 集合内，客观分档用 `coverage_check` 核对即可，不做语义复核）。
- **唯一口径纪律（v1.7 修订）**：`semantic_review` 的取值由上表 `required_by_task`/`skipped_by_task` 唯一决定，`execution_plan` 必须与该集合一致——凡在 `skipped_stages` 中的阶段，`execution_plan` 取值必须为 `skipped`。此前"质量分析 semantic_review=standard"的表述作废，全文以本条为准。
- 对话摘要（§5.1）：任务类型展示增加 `REQUIREMENT_QUALITY_ANALYSIS` / `REQUIREMENT_REVIEW`；分析类设计模式恒显示"不适用（需求侧只读分析）"，风险强化恒显示"未启用（仅报告信号）"。

#### 14.1.5 SC-21 的完整可校验样例

`[requirement_review, new_design]` 按修订后契约的 `routing` 对象（关键字段，其余沿用 §5.7 结构）：

```json
{
  "contract_version": 1,
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "new_design",
  "task_sequence": [
    "requirement_review",
    "new_design"
  ],
  "stage_execution": [
    {
      "task": "requirement_review",
      "required_stages": [
        "requirement_perception",
        "business_testability",
        "coverage_check",
        "semantic_review"
      ],
      "skipped_stages": [
        "req_tmp_analysis",
        "functional_cases",
        "e2e_cases",
        "risk_analysis"
      ]
    },
    {
      "task": "new_design",
      "required_stages": [
        "requirement_perception",
        "business_testability",
        "req_tmp_analysis",
        "functional_cases",
        "coverage_check",
        "semantic_review"
      ],
      "skipped_stages": []
    }
  ],
  "assessment": {
    "scope": "medium",
    "complexity": "medium",
    "input_quality": "high",
    "risk": "low",
    "confidence": "high",
    "signals": []
  },
  "route": {
    "base_mode": "standard",
    "risk_overlay": "none",
    "risk_scopes": [],
    "rationale": [
      "前置需求评审已确认需求边界，设计段按实际影响选模式"
    ]
  },
  "execution_plan": {
    "requirement_perception": "required",
    "business_testability": "required",
    "req_tmp_analysis": "required",
    "functional_cases": "required",
    "e2e_cases": "conditional",
    "risk_analysis": "skipped",
    "coverage_check": "required",
    "semantic_review": "standard"
  },
  "artifacts_passing": [
    {
      "from_task": "requirement_review",
      "from_stage": "semantic_review",
      "to_task": "new_design",
      "to_stage": "requirement_perception",
      "artifact_key": "requirement_review",
      "consume_as": "open_questions",
      "artifact_version": 1,
      "producer_task_id": "logical-task-id",
      "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
      "content_fingerprint": "sha256:ab12…",
      "source_version": "REQ-BASE-v2",
      "source_manifest": [
        {
          "source_key": "sources",
          "source_version": "REQ-BASE-v2",
          "source_fingerprint": "sha256:cd34…",
          "source_kind": "external_source"
        }
      ],
      "source_fingerprint": "sha256:ab34…",
      "rule_fingerprint": "sha256:ef56…",
      "invalidation": [
        "on_source_change",
        "on_rule_change",
        "on_fingerprint_mismatch"
      ],
      "consume_check": [
        "verify_contract_version",
        "resolve_ref_key",
        "verify_artifact_version",
        "verify_rule_fingerprint",
        "verify_fingerprint",
        "verify_source_version"
      ]
    }
  ]
}
```

- 主任务为 `new_design`（AR-8），满足 `primary == task_type`；
- 两个 `stage_execution` 项与 §14.1.4 精确集合逐字一致；
- `artifacts_passing` 位于 **routing 根节点**（权威路径），含 §14.3.2 全部六要素，样例与 §14.3.2 条目结构逐字一致；`artifact_key` 引用 §14.3 定义的需求侧产物引用键；
- 评审阶段产物封存到 `work/artifacts/<routing.run_id>/requirement_review.json` 并登记到 `progress.json.artifacts`（§14.3），设计阶段据 §6 最小回归复用未受影响范围。

---

### 14.2 阻断问题 2：单任务与复合任务的 `stage_execution` 契约自洽

#### 14.2.1 既有契约事实

`validate_routing()` 明确规定：

- **仅当** `len(task_sequence) > 1`（复合任务）时才校验 `stage_execution`，且必须与序列**等长、同序、每项一条**。
- **单任务携带 `stage_execution` 会直接报错**：`stage_execution is only allowed for composite task_sequence`。
- 复合任务缺少或长度不符同样报错：`composite task_sequence requires one stage_execution entry per task in the same order`。

因此 §5.7 原文"为两个新任务定义 required_stages / skipped_stages 精确集合"必须澄清：**这些集合只在复合任务的 `stage_execution` 中出现**；单任务不得携带该字段。

新契约另定义 routing 根节点 `run_id`：所有新生成的 routing 输出均必须生成；同一执行中断恢复可沿用。旧报告若无 `run_id` 且无 `artifacts_passing[]`，仍按旧契约解析。该字段不写入 `progress.json`，避免改变现有进度状态机。

#### 14.2.2 修订后的契约结构（二元分明）

| 路由形态 | `task_sequence` | `stage_execution` | 阶段执行如何表达 | assessment |
|---|---|---|---|---|
| 单任务（8 类任一） | `[task]`（长度 1） | **禁止出现** | 由 `execution_plan`（8 阶段的 `ROUTING_LEVELS` 取值）+ `route.base_mode` 表达；新 routing 必须含 `run_id` | 按任务类别（§14.1.4 三分） |
| 复合任务（含新序列） | 长度 ≥2 | **必须出现**，长度 = 序列长度，同序 | 每阶段一条 `{task, required_stages, skipped_stages}` + 全局 `execution_plan`/`route`；根节点必须含 `run_id` 与 `artifacts_passing[]` | 按主任务类别；分析阶段自身门禁由 stage 集合保证 |

**硬规则**：
1. 单任务 routing 中若出现 `stage_execution` → 校验失败（沿用现有错误）。
2. 复合任务必须逐阶段给出精确集合；新任务的集合由 §14.1.4 定义，旧任务集合逐字沿用 §14.1.1，**不得**用主任务集合覆盖分析阶段。
3. `stage_execution[i].task` 必须等于 `task_sequence[i]`；顺序即执行顺序。
4. 分析阶段作为复合首阶段时，其产物通过 **routing 根节点的 `artifacts_passing[]`**（权威路径，§14.3）传给后序，既不嵌套在 `stage_execution` 内，也不改写后序的 `stage_execution`。

#### 14.2.3 单任务的阶段表达样例（需求质量分析）

```json
{
  "contract_version": 1,
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "task_type": "requirement_quality_analysis",
  "task_sequence": [
    "requirement_quality_analysis"
  ],
  "assessment": {
    "input_quality": "medium",
    "risk": "medium",
    "confidence": "high",
    "signals": []
  },
  "route": {
    "base_mode": "not_applicable",
    "risk_overlay": "none",
    "risk_scopes": [],
    "rationale": [
      "需求侧只读分析，不进入用例设计"
    ]
  },
  "execution_plan": {
    "requirement_perception": "required",
    "business_testability": "required",
    "req_tmp_analysis": "skipped",
    "functional_cases": "skipped",
    "e2e_cases": "skipped",
    "risk_analysis": "skipped",
    "coverage_check": "required",
    "semantic_review": "skipped"
  },
  "constraints": {
    "preserve_traceability": true,
    "allow_assumption": false,
    "partial_blocking": true
  },
  "escalation_triggers": [
    "critical_rule_missing",
    "source_conflict"
  ],
  "history": [],
  "usage": {
    "input_tokens": null,
    "output_tokens": null,
    "tool_calls": null,
    "elapsed_seconds": null,
    "rework_rounds": null
  }
}
```

> 该样例无 `stage_execution`，符合"单任务禁止该字段"；`assessment` 只含需求侧子集；`execution_plan` 保留分析所需阶段、跳过所有用例生成阶段。其中 `semantic_review=skipped` 与 §14.1.4 `requirement_quality_analysis` 的 `skipped_stages` 逐字一致（质量分析不做语义复核）。可单测通过 `validate_routing()`。

#### 14.2.4 契约脚本改动清单（波次 4，一次写入）

| 文件 | 改动 | 兼容保证 |
|---|---|---|
| `scripts/intake_contract.py` | `ROUTING_TASKS` +2；新增 `ANALYSIS_TASKS`；`_sequence_errors` 按 AR-1～8 补丁；`validate_routing()` 校验新 routing `run_id`、producer task/run 身份、`source_kind`、`source_edge_ref` 唯一性与递归依赖 DAG；校验 `artifacts_passing[]` 六类信息 | 既有合法序列与既有集合逐字不变；旧报告无新字段仍按旧契约解析；新报告字段严格校验 |
| `scripts/selftest_intake.py` | 补 §14.1.3 合法序列全集 + 非法序列断言 + 两个单任务样例 + 精确集合正反例；补 run_id 续跑/重跑、source_edge_ref 递归、DAG 循环、路径穿越与失效传播用例 | 旧用例零回归 |
| `references/decision-routing.md` §4/§9 | task_type 表 +2；§9.1 有序组合规则补 AR-1～8 与 §14.1.1 精确集合表；补 run_id 与 artifacts_passing 结构契约 | §2/§3/§6/§7 不变 |
| `references/agent-execution-contract.md` | 记录 run_id 与 progress.task_id 分工、run-scoped 不可变快照、artifacts 原子写入后登记、来源边递归验证；不改变现有状态机 | `progress.json` 状态/门禁语义不变 |
| `references/codex-workflow.md` | 「路由」表 +需求侧请求与 3R 阶段；阶段 0–7 编号不变 | 既有请求路由不变 |

---

### 14.3 阻断问题 3：跨任务产物传递六要素闭环

#### 14.3.1 既有契约的复用基础（非缺口）

`references/agent-execution-contract.md` §2/§6/§10 已实现**同一任务跨会话**的检查点恢复、最小回归与指纹新鲜度；§2 建议结构中 `artifacts` 已是 `progress.json` 的既有可扩展对象（示例含 `cases`/`intake_report`/`sources`）。因此本修订**复用**该机制，不新建恢复体系；`artifacts` 扩展需求侧产物键属字段扩展，不改状态机与 `progress_contract.py` 的门禁语义。

#### 14.3.2 六要素闭环（评审要求逐项补齐）

**唯一权威字段路径（v1.8 建立，v1.10 扩展）**：`artifacts_passing[]` 定义在 **routing 根节点**，与 `task_sequence` / `stage_execution` / `route` 同级，**不嵌套在 `stage_execution` 内**。它是一条生产者到消费者的有向传递边，必须同时定位来源任务/阶段与目标任务/阶段；`intake_contract.py` 在 routing 层统一校验。§14.1.5 样例、§14.3.2 结构、§13.11.3 方案表及 RU2 均以此为准。

复合序列中每个前序→后序的产物传递，用 routing 根节点的 `artifacts_passing[]` 声明，每条必须含**六类信息**，其中第二类为生产者与消费者身份定位（由 `from_task`、`from_stage`、`to_task`、`to_stage`、`producer_task_id`、`producer_run_id` 六个字段共同表达），缺一即规则轨 RU2 不满分：

| 要素 | 字段 | 定义（可判定） | 示例 |
|---|---|---|---|
| ① 产物版本 | `artifact_version` | 整数，与产物 schema 版本绑定；消费者只接受声明版本 | `1` |
| ② 来源与目标身份 | `from_task` + `from_stage` + `to_task` + `to_stage` + `producer_task_id` + `producer_run_id` | `from_task`/`to_task` 是 `task_sequence` 中的 task_type；`from_stage`/`to_stage` 是阶段键；`producer_task_id` 是逻辑任务 ID，必须等于 `progress.task_id`；`producer_run_id` 是执行运行 ID，必须等于 `routing.run_id`；`from_task` 单独标识生产者 task_type。不得混淆逻辑任务 ID、运行 ID 与 task_type | `requirement_review` / `semantic_review` / `new_design` / `requirement_perception` / `logical-task-id` / `550e8400-e29b-41d4-a716-446655440000` |
| ③ 内容指纹 | `content_fingerprint` | 按 canonical JSON 规则计算的产物内容 SHA-256；消费前重算比对，不一致即失效 | `sha256:ab12…` |
| ④ 关联需求/规则版本 | `source_version` + `source_manifest[]` + `source_fingerprint` + `rule_fingerprint`（本节六类复合边稳定产物均必填） | `source_manifest` 列出本产物全部来源引用；`source_fingerprint` 是该清单的 canonical SHA-256；`source_version` 标识主要需求版本；`rule_fingerprint` 是权威规则集合指纹 | `REQ-BASE-v2` / `source_manifest[]` / `sha256:<manifest>` / `sha256:<rules>` |
| ⑤ 失效条件 | `invalidation` | 枚举：`on_source_change` / `on_rule_change` / `on_fingerprint_mismatch` / `never`（仅允许来源无关、内容不可变且不依赖需求版本的只读产物；本节六类复合边稳定产物必须声明前三项） | `[on_source_change, on_rule_change, on_fingerprint_mismatch]` |
| ⑥ 消费前验证 | `consume_check` | 消费者必须按序执行的验证动作：`verify_contract_version` → `resolve_ref_key` → `verify_artifact_version` → `verify_rule_fingerprint` → `verify_fingerprint` → `verify_source_version` | 有序数组 |

**边身份校验**：`from_task` 必须存在于 `task_sequence`，`to_task` 必须位于 `from_task` 之后；`from_stage` 必须属于来源任务的 required stage，`to_stage` 必须属于目标任务的 required stage；同一条边不得指向不存在的任务或 skipped 阶段。`producer_task_id` 是逻辑任务 ID，必须等于 `progress.task_id`；`producer_run_id` 是本次执行运行 ID，必须等于 routing 根节点 `run_id`。`from_task` 才标识该运行中的具体生产者 task_type。当前契约不为每个 `stage_execution` 项另设独立 task_id，禁止实现者自行假设存在 stage-local task_id。若一个产物被多个目标阶段消费，必须声明多条独立边，每条边分别校验目标阶段与消费用途。

**`run_id` 唯一性**：`run_id` 是 routing 根节点字段，写入 `intake_report.json.routing.run_id`；新执行尝试必须生成新的 UUID/ULID。仅在同一运行的中断恢复/澄清续跑且不重跑生产阶段时沿用原 `run_id`；若重跑任一产物生产阶段或重新生成快照，必须生成新 `run_id`。`progress.task_id` 是逻辑任务身份，可按 §3 的增量澄清规则保持不变。所有新生成的 routing 输出均必须包含 `run_id`；旧报告若无 `run_id` 且无 `artifacts_passing[]`，按旧契约解析。`progress.json` 不新增顶层 `run_id` 字段，避免改变 `progress_contract.py` 状态契约。

**来源清单与指纹计算**：

```json
[
  {"source_key":"sources","source_kind":"external_source","source_version":"REQ-BASE-v2","source_fingerprint":"sha256:<file-or-tree>"},
  {"source_key":"cases_input","source_kind":"run_snapshot","source_version":"cases-v1","source_fingerprint":"sha256:<snapshot>","producer_run_id":"550e8400-e29b-41d4-a716-446655440000"},
  {"source_key":"review_record","source_kind":"produced_artifact","source_version":"REQ-BASE-v2","source_fingerprint":"sha256:<artifact-bytes>","source_edge_ref":{"artifact_key":"review_record","producer_run_id":"550e8400-e29b-41d4-a716-446655440000","from_task":"review","from_stage":"semantic_review","to_task":"revision","to_stage":"req_tmp_analysis"}}
]
```

上例仅演示三种来源类型；`source_edge_ref` 指向同一 routing 对象中更早的生产边（此片段省略该上游边本身）；真实 `source_manifest[]` 按 `source_key` 排序并只包含本产物实际消费的来源。
- 每条边必须包含 `source_manifest[]`，至少一项；每项基础结构为 `{source_key, source_kind, source_version, source_fingerprint}`。`source_key` 只能引用 `progress.json.artifacts` 中已登记的键（`sources` / `cases_input` / `requirement_quality_report` / `requirement_review` / `review_record` / `cases_new_design` / `cases_revision` / `cases_compression`）；不得引用可变的 `cases` 当前工作路径，不得使用任意路径。
- `source_kind` 仅允许 `external_source` / `run_snapshot` / `produced_artifact`：`sources` 使用 `external_source`；`cases_input` 使用 `run_snapshot`，并额外携带 `producer_run_id`；其余六类产物键使用 `produced_artifact`，并额外携带 `source_edge_ref={artifact_key, producer_run_id, from_task, from_stage, to_task, to_stage}`。`source_edge_ref` 必须唯一命中本 routing `artifacts_passing[]` 中一个更早的生产边，且 `artifact_key` 等于 `source_key`；引用边的 `to_task` 必须等于当前产物的生产任务，`to_stage` 必须是该生产任务实际消费来源产物的阶段。
- `verify_source_version` 对 `external_source` 重算文件/目录指纹；对 `run_snapshot` 校验 `producer_run_id` 与路径所属 `routing.run_id` 一致并重算指纹；对 `produced_artifact` 除重算产物文件指纹外，还必须确认 `source_version` 与上游边一致，并通过 `source_edge_ref` 递归验证上游边的 artifact/schema、内容指纹、规则指纹及其自身 `source_manifest`。边只能引用 `task_sequence` 中更早的任务，形成有向无环依赖；禁止循环引用。由此上游规则或来源失效会传递到下游，不得只检查上游文件当前字节。
- `source_manifest[]` 按 `source_key` 字典序排列、键不重复；每个来源项的 `source_version` 使用来源显式版本，未提供时写 `unversioned:<该项 source_fingerprint>`；`produced_artifact` 的来源版本必须与 `source_edge_ref` 命中的上游生产边 `source_version` 完全一致。清单 canonical JSON 使用与 `content_fingerprint` 相同的序列化规则但不排除任何字段；`source_fingerprint`（边级）是该清单 canonical JSON 的 SHA-256。`source_version`（边级）为主要需求来源版本；若无需求文档来源，则沿用输入 cases 快照中的来源版本；无显式版本时使用 `unversioned:<边级 source_fingerprint>`。
- 复合任务若其首个用例消费阶段是 `review` / `revision` / `compression`（即此前没有 `new_design` 作为本次运行内的用例生产者），启动时先将外部 `work/cases.json` 封存为 `cases_input`，后续生产阶段不得再以可变 `cases` 路径作为来源引用；若序列以 `new_design` 开始（如 `[new_design, compression]`），则不创建 `cases_input`，后续改用 `cases_new_design`。`review_record` 的来源至少包含 `cases_input`；`cases_revision` 的来源包含 `cases_input`、其实际消费的需求分析/评审报告；`cases_compression` 的来源包含其直接消费的前一用例快照（`cases_new_design` / `cases_revision` / `cases_input`）以及实际消费的 `review_record`（若有）。`cases_new_design` 的来源包含需求源及其实际消费的分析报告。未实际消费的来源不得伪造写入清单。

**指纹计算与规则集合唯一来源**：
- `content_fingerprint`：对产物 JSON 做 canonical JSON 序列化（UTF-8、LF、对象键按字典序、数组保持原顺序、无多余空白、仅排除根级 `metadata` 对象中的 `generated_at`、`updated_at`、`elapsed_ms`、`run_duration_ms`、`token_usage`；其他位置同名字段仍参与哈希，除此之外不得删字段或改写业务值），再计算 SHA-256。不得对数组排序，不得删除业务字段。
- `source_manifest[]` 中每个来源项的指纹：文件/不可变快照按原始字节计算 SHA-256；若 `source_key=sources` 指向目录，则递归枚举普通文件，按 POSIX 相对路径字典序拼接“相对路径 + LF + 文件 SHA-256 + LF”，再计算目录级 SHA-256；拒绝符号链接，空目录视为无有效来源并阻断。边级 `source_fingerprint` 则对规范化后的整个 `source_manifest[]` 计算 SHA-256。`source_version` 使用主要需求来源的显式版本，未提供版本时写 `unversioned:<source_fingerprint>`，不得伪造版本号。
- `rule_fingerprint`：对下表对应的权威规则文件清单按相对路径字典序排列，逐项拼接“相对路径 + LF + 文件规范化内容 + LF”，整体计算 SHA-256。文件内容统一 UTF-8/LF；规则文件清单必须逐项列出精确相对路径，不允许 glob、目录猜测或运行时扩展；不得包含文件时间戳或本地绝对路径。清单本身属于契约，不得由运行时自由猜测。

| `artifact_key` | `rule_fingerprint` 规则文件清单（按相对路径字典序；均为精确路径） |
|---|---|
| `requirement_quality_report` | `SKILL.md`、`references/decision-routing.md`、`references/design-depth.md`、`references/quality-gates.md`、`references/requirement-intake-and-testability.md`、`references/roles/requirement-testpoint-analyst.md`、`scripts/intake_contract.py` |
| `requirement_review` | `SKILL.md`、`references/decision-routing.md`、`references/quality-gates.md`、`references/requirement-intake-and-testability.md`、`references/roles/requirement-testpoint-analyst.md`、`scripts/intake_contract.py` |
| `review_record` | `SKILL.md`、`references/coverage-checks.md`、`references/design-depth.md`、`references/design-standard.md`、`references/field-spec.md`、`references/quality-gates.md`、`references/roles/dev-testcase-reviewer.md`、`references/roles/product-testcase-reviewer.md`、`references/roles/qa-testcase-reviewer.md`、`references/writing-rules.md`、`scripts/case_contract.py`、`scripts/coverage_contract.py`、`scripts/design_validation.py`、`scripts/intake_contract.py`、`scripts/revision_gate_contract.py`、`scripts/validation_contract.py`、`templates/review-record-template.md` |
| `cases_new_design` | `SKILL.md`、`references/agent-execution-contract.md`、`references/coverage-checks.md`、`references/decision-routing.md`、`references/design-depth.md`、`references/design-standard.md`、`references/field-spec.md`、`references/output-formats.md`、`references/quality-gates.md`、`references/roles/testcase-author.md`、`references/roles/testcase-delivery-editor.md`、`references/writing-rules.md`、`scripts/case_contract.py`、`scripts/coverage_contract.py`、`scripts/design_validation.py`、`scripts/intake_contract.py`、`scripts/progress_contract.py`、`scripts/revision_gate_contract.py`、`scripts/validation_contract.py` |
| `cases_revision` | `SKILL.md`、`references/agent-execution-contract.md`、`references/coverage-checks.md`、`references/decision-routing.md`、`references/design-depth.md`、`references/design-standard.md`、`references/field-spec.md`、`references/output-formats.md`、`references/quality-gates.md`、`references/roles/testcase-author.md`、`references/roles/testcase-delivery-editor.md`、`references/writing-rules.md`、`scripts/case_contract.py`、`scripts/coverage_contract.py`、`scripts/design_validation.py`、`scripts/intake_contract.py`、`scripts/migrate_legacy_json.py`、`scripts/progress_contract.py`、`scripts/revision_gate_contract.py`、`scripts/revision_impact.py`、`scripts/validation_contract.py` |
| `cases_compression` | `SKILL.md`、`references/agent-execution-contract.md`、`references/coverage-checks.md`、`references/decision-routing.md`、`references/design-depth.md`、`references/design-standard.md`、`references/field-spec.md`、`references/output-formats.md`、`references/quality-gates.md`、`references/roles/testcase-author.md`、`references/roles/testcase-delivery-editor.md`、`references/writing-rules.md`、`scripts/case_contract.py`、`scripts/coverage_contract.py`、`scripts/design_validation.py`、`scripts/intake_contract.py`、`scripts/progress_contract.py`、`scripts/revision_gate_contract.py`、`scripts/validation_contract.py` |

**模板规则独立指纹**：`cases_*` 的 `rule_fingerprint` 只覆盖用例语义、字段、覆盖、写作与校验规则；工作簿模板文件及客户 Profile 不混入该清单。实际渲染所用模板由独立 `template_snapshot` 记录 `template_schema_version`、profile 版本与 `content_fingerprint`；内置模板源文件或客户模板映射变化时生成新的 snapshot，旧基线继续引用旧 snapshot，不因新模板版本而被静默重渲染。

**规则变更失效校验**：本节六类复合边稳定产物（`requirement_quality_report` / `requirement_review` / `review_record` / `cases_new_design` / `cases_revision` / `cases_compression`）均必须声明 `on_source_change`、`on_rule_change`、`on_fingerprint_mismatch`，并必须携带 `rule_fingerprint`；`consume_check` 固定包含 `verify_rule_fingerprint`。其他未来新增、确属来源无关的只读产物才可申请 `never`，须单独论证并新增契约测试。

**引用与消费字段**：除六类信息外，每条边还必须包含 `artifact_key` 与 `consume_as`。`artifact_key` 只能取 §14.3.3 声明的稳定键（`requirement_quality_report` / `requirement_review` / `review_record` / `cases_new_design` / `cases_revision` / `cases_compression`）；`consume_as` 必须取目标阶段输入契约中声明的消费槽位；本版定义 `open_questions`（需求评审意见中的待确认问题）、`requirement_quality_context`（需求质量报告中的分档、可测试性结论、阻断范围和风险信号）、`review_findings`（用例评审意见）与 `case_baseline`（当前有效用例基线），不得使用未注册值。`resolve_ref_key` 解析 `artifact_key` 对应的 `progress.json.artifacts` 相对路径，不得拼接任意路径；必须拒绝绝对路径、`..` 路径穿越及解析后逃逸 workspace 根目录的符号链接；路径解析成功后才允许执行 schema、规则、内容与来源指纹校验。`verify_contract_version` 校验 routing 根节点的 `contract_version` 与消费者支持范围；`verify_artifact_version` 将 `artifact_version` 与产物 JSON 的 `schema_version` 比较；二者不得混用。`consume_check` 必须与表中六步顺序完全一致，不得省略、重排或增加未注册动作。

**来源阶段与消费者唯一性（所有允许的复合边）**：

| 来源 task | `from_stage` | 目标 task | `to_stage` | `artifact_key` | `consume_as` |
|---|---|---|---|---|---|
| `requirement_quality_analysis` | `coverage_check` | `new_design` / `revision` | `requirement_perception` | `requirement_quality_report` | `requirement_quality_context` |
| `requirement_review` | `semantic_review` | `new_design` / `revision` | `requirement_perception` | `requirement_review` | `open_questions` |
| `review` | `semantic_review` | `revision` | `req_tmp_analysis` | `review_record` | `review_findings` |
| `review` | `semantic_review` | `compression` | `coverage_check` | `review_record` | `review_findings` |
| `new_design` | `semantic_review` | `compression` | `coverage_check` | `cases_new_design` | `case_baseline` |
| `revision` | `semantic_review` | `compression` | `coverage_check` | `cases_revision` | `case_baseline` |
| `compression` | `semantic_review` | `export_only` | `structural_validation` | `cases_compression` | `case_baseline` |

表中每个来源阶段必须属于来源任务的 `required_stages`，每个目标阶段必须属于目标任务的 `required_stages`。该表列出允许的边类型；仅当后序阶段实际直接消费该产物时才创建对应边。若中间阶段已消费并把结果封存在不可变 cases 快照中，后序只消费该快照时，不重复创建对更早产物的直接边；上游来源通过前序边的 `source_manifest` 保留。除表中列出的边外，不得自行创造新的 task-to-task 传递边；若未来新增消费者或阶段，须先扩展本表、稳定键和契约测试。`requirement_perception` 消费需求侧分析产物，不是其生产阶段；`semantic_review` 是需求评审/用例评审结构化意见以及设计/修订/压量后用例基线的封存阶段；`coverage_check` 是需求质量报告的最终汇总阶段。
**示例说明**：下列 `sha256:*` 值均为结构占位符，不代表可复用的真实摘要；实际实现必须按本节 canonical 算法计算。

**需求质量分析产物边样例**（与需求评审边共用同一 Schema，仅来源阶段、引用键和消费槽位不同）：

```json
{
  "from_task": "requirement_quality_analysis",
  "from_stage": "coverage_check",
  "to_task": "new_design",
  "to_stage": "requirement_perception",
  "artifact_key": "requirement_quality_report",
  "consume_as": "requirement_quality_context",
  "artifact_version": 1,
  "producer_task_id": "logical-task-id",
  "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
  "content_fingerprint": "sha256:ab12…",
  "source_version": "REQ-BASE-v2",
  "source_manifest": [
    {
      "source_key": "sources",
      "source_version": "REQ-BASE-v2",
      "source_fingerprint": "sha256:cd34…",
      "source_kind": "external_source"
    }
  ],
  "source_fingerprint": "sha256:ab34…",
  "rule_fingerprint": "sha256:ef56…",
  "invalidation": [
    "on_source_change",
    "on_rule_change",
    "on_fingerprint_mismatch"
  ],
  "consume_check": [
    "verify_contract_version",
    "resolve_ref_key",
    "verify_artifact_version",
    "verify_rule_fingerprint",
    "verify_fingerprint",
    "verify_source_version"
  ]
}
```

`artifacts_passing[]` 条目完整结构（需求评审边样例，与 §14.1.5 样例一致）：

```json
{
  "from_task": "requirement_review",
  "from_stage": "semantic_review",
  "to_task": "new_design",
  "to_stage": "requirement_perception",
  "artifact_key": "requirement_review",
  "consume_as": "open_questions",
  "artifact_version": 1,
  "producer_task_id": "logical-task-id",
  "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
  "content_fingerprint": "sha256:ab12…",
  "source_version": "REQ-BASE-v2",
  "source_manifest": [
    {
      "source_key": "sources",
      "source_version": "REQ-BASE-v2",
      "source_fingerprint": "sha256:cd34…",
      "source_kind": "external_source"
    }
  ],
  "source_fingerprint": "sha256:ab34…",
  "rule_fingerprint": "sha256:ef56…",
  "invalidation": [
    "on_source_change",
    "on_rule_change",
    "on_fingerprint_mismatch"
  ],
  "consume_check": [
    "verify_contract_version",
    "resolve_ref_key",
    "verify_artifact_version",
    "verify_rule_fingerprint",
    "verify_fingerprint",
    "verify_source_version"
  ]
}
```

**既有用例评审/用例基线传递样例**：

```json
[
  {
    "from_task": "review",
    "from_stage": "semantic_review",
    "to_task": "revision",
    "to_stage": "req_tmp_analysis",
    "artifact_key": "review_record",
    "consume_as": "review_findings",
    "artifact_version": 1,
    "producer_task_id": "logical-task-id",
    "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
    "content_fingerprint": "sha256:ab12…",
    "source_version": "REQ-BASE-v2",
    "source_manifest": [
      {
        "source_key": "cases_input",
        "source_version": "cases-v1",
        "source_fingerprint": "sha256:cd34…",
        "source_kind": "run_snapshot",
        "producer_run_id": "550e8400-e29b-41d4-a716-446655440000"
      },
      {
        "source_key": "sources",
        "source_version": "REQ-BASE-v2",
        "source_fingerprint": "sha256:ab34…",
        "source_kind": "external_source"
      }
    ],
    "source_fingerprint": "sha256:bc45…",
    "rule_fingerprint": "sha256:ef56…",
    "invalidation": [
      "on_source_change",
      "on_rule_change",
      "on_fingerprint_mismatch"
    ],
    "consume_check": [
      "verify_contract_version",
      "resolve_ref_key",
      "verify_artifact_version",
      "verify_rule_fingerprint",
      "verify_fingerprint",
      "verify_source_version"
    ]
  },
  {
    "from_task": "revision",
    "from_stage": "semantic_review",
    "to_task": "compression",
    "to_stage": "coverage_check",
    "artifact_key": "cases_revision",
    "consume_as": "case_baseline",
    "artifact_version": 1,
    "producer_task_id": "logical-task-id",
    "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
    "content_fingerprint": "sha256:ef34…",
    "source_version": "REQ-BASE-v2",
    "source_manifest": [
      {
        "source_key": "cases_input",
        "source_version": "cases-v1",
        "source_fingerprint": "sha256:cd34…",
        "source_kind": "run_snapshot",
        "producer_run_id": "550e8400-e29b-41d4-a716-446655440000"
      },
      {
        "source_key": "review_record",
        "source_version": "REQ-BASE-v2",
        "source_fingerprint": "sha256:ab12…",
        "source_kind": "produced_artifact",
        "source_edge_ref": {
          "artifact_key": "review_record",
          "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
          "from_task": "review",
          "from_stage": "semantic_review",
          "to_task": "revision",
          "to_stage": "req_tmp_analysis"
        }
      },
      {
        "source_key": "sources",
        "source_version": "REQ-BASE-v2",
        "source_fingerprint": "sha256:ab34…",
        "source_kind": "external_source"
      }
    ],
    "source_fingerprint": "sha256:bc56…",
    "rule_fingerprint": "sha256:ef56…",
    "invalidation": [
      "on_source_change",
      "on_rule_change",
      "on_fingerprint_mismatch"
    ],
    "consume_check": [
      "verify_contract_version",
      "resolve_ref_key",
      "verify_artifact_version",
      "verify_rule_fingerprint",
      "verify_fingerprint",
      "verify_source_version"
    ]
  }
]
```

**压量到导出的不可变基线边样例**：

```json
{
  "from_task": "compression",
  "from_stage": "semantic_review",
  "to_task": "export_only",
  "to_stage": "structural_validation",
  "artifact_key": "cases_compression",
  "consume_as": "case_baseline",
  "artifact_version": 1,
  "producer_task_id": "logical-task-id",
  "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
  "content_fingerprint": "sha256:ef56…",
  "source_version": "REQ-BASE-v2",
  "source_manifest": [
    {
      "source_key": "cases_revision",
      "source_version": "REQ-BASE-v2",
      "source_fingerprint": "sha256:ef34…",
      "source_kind": "produced_artifact",
      "source_edge_ref": {
        "artifact_key": "cases_revision",
        "producer_run_id": "550e8400-e29b-41d4-a716-446655440000",
        "from_task": "revision",
        "from_stage": "semantic_review",
        "to_task": "compression",
        "to_stage": "coverage_check"
      }
    }
  ],
  "source_fingerprint": "sha256:bc67…",
  "rule_fingerprint": "sha256:ef78…",
  "invalidation": [
    "on_source_change",
    "on_rule_change",
    "on_fingerprint_mismatch"
  ],
  "consume_check": [
    "verify_contract_version",
    "resolve_ref_key",
    "verify_artifact_version",
    "verify_rule_fingerprint",
    "verify_fingerprint",
    "verify_source_version"
  ]
}
```

#### 14.3.3 稳定引用键与 `progress.json` 登记（修复文档矛盾）

- **复合任务稳定引用键**固定为：`requirement_quality_report → work/artifacts/<routing.run_id>/requirement_quality_report.json`、`requirement_review → work/artifacts/<routing.run_id>/requirement_review.json`、`review_record → work/artifacts/<routing.run_id>/review_record.json`、`cases_new_design → work/artifacts/<routing.run_id>/cases_after_new_design.json`、`cases_revision → work/artifacts/<routing.run_id>/cases_after_revision.json`、`cases_compression → work/artifacts/<routing.run_id>/cases_after_compression.json`；`cases_input → work/artifacts/<routing.run_id>/cases_input.json`。既有 `cases → work/cases.json` 仅用于单任务 `export_only` 的外部当前基线解析，不属于 `artifacts_passing[].artifact_key` 枚举；六个 `artifacts_passing[].artifact_key` 是复合任务内的**不可变阶段快照/报告引用**，`cases_input` 是供复合 `source_manifest` 引用及单任务 revision/compression 回滚的新鲜度快照。单任务需求侧分析（`requirement_quality_analysis` / `requirement_review`）不创建 `progress.json`，只写 `work/` 下的普通交付路径；既有单任务用例 `review` 按原进度契约运行，但不创建 `artifacts_passing[]` 边；复合任务按下方起始基线快照规则**按需**创建 `cases_input`，各生产阶段完成后再封存对应报告/用例快照。
- 登记位置：`progress.json.artifacts` 新增键 `requirement_quality_report` / `requirement_review` / `review_record` / `cases_input` / `cases_new_design` / `cases_revision` / `cases_compression`，值为包含当前 `routing.run_id` 的相对路径；另新增元数据引用键 `template_snapshot`，指向本用例基线使用的不可变 profile 快照；既有 `cases` 键继续指向当前 `work/cases.json`。这些键与 `intake_report` / `sources` 共存。`template_snapshot` 不是 `artifacts_passing[].artifact_key`，不属于跨任务业务产物边。
- **起始基线快照规则**：若复合任务的首个用例消费阶段是 `review` / `revision` / `compression`（即前面没有 `new_design` 作为本次运行内的用例生产者），在首阶段执行前将既有 `work/cases.json` 复制到 `work/artifacts/<routing.run_id>/cases_input.json` 并登记 `cases_input`；单任务 `revision` / `compression` 若会原位更新 `work/cases.json`，也须在写入前保存并登记本次运行的输入快照用于回滚与新鲜度核验，但该快照仅作本任务内部基线，不创建 `artifacts_passing[]` 边；之后所有生产/消费均引用该不可变副本或后续阶段快照，不得引用会被覆盖的 `cases` 路径。

**不可变快照规则**：每个作为后序输入的 `requirement_quality_analysis` / `requirement_review` / `review` 报告、复合任务开始时的既有用例基线（`cases_input`），以及 `new_design` / `revision` / `compression` 阶段的用例基线，在对应生产阶段完成并通过校验后，必须封存到以本次复合任务 `routing.run_id` 为目录名的路径，登记引用键与指纹；后续阶段只能更新 `work/cases.json` 当前工作基线，不得覆盖此前快照。快照路径不可复用、不可原位修改；重新执行生产阶段必须使用新的 `routing.run_id` 目录；`progress.task_id` 可保持不变。只有当所有消费者完成且审计保留期结束，才可按独立清理策略回收快照；不得在活动任务中清理。这样同一复合任务中的 `revision→compression→export_only` 不会因当前 `cases` 路径被后续阶段覆盖而使前序边指纹失效。
- 新建 `template_snapshot` 时路径固定为 `work/artifacts/<routing.run_id>/template_snapshot.json`，继承时 `progress.json.artifacts.template_snapshot` 保留原不可变路径；至少含 `template_schema_version`、`profile_id`、`profile_version`、`source`、`layout`、完整 `profile_payload`、`content_fingerprint`、`columns_map`、`validations`、`style_policy`。`profile_payload` 是经 Schema 校验后的完整 profile 副本，除 `content_fingerprint` 外不得裁剪参与渲染/校验的字段。`new_design` 创建；`revision` 默认沿用原路径，只有用户确认换模板时创建新快照并更新引用；`compression` / `export_only` 正常情况下只继承、不修改。唯一例外是 legacy baseline 缺少快照且已验证与 builtin default 完全一致时，可创建一次性 bootstrap 快照；快照不可原位覆盖。
- 最小产物结构：`requirement_quality_report.json` 必须含 `schema_version`、`quality_grade`、`testability_dimensions`、`blocked_scopes`、`open_questions`、`risk_signals`、`feasibility`；`requirement_review.json` 必须含 `schema_version`、`findings[]`、`open_questions[]`；`review_record.json` 必须含 `schema_version`、`findings[]`，每条 finding 至少含 `finding_id`、`case_uid`、`location`、`issue`、`impact`、`recommendation`；`cases.json` 沿用既有 schema v1 四数组。`artifact_version` 必须与对应产物的 `schema_version` 一致。
- **矛盾修复结论**（统一 §7.3 与 §13.11）：`progress.json` 的**状态机、门禁语义、`progress_contract.py` 校验规则零改动**；仅扩展既有 `artifacts` 对象，增加需求报告/用例评审引用、`cases_input` 与阶段快照引用、`template_snapshot` 元数据引用；既有 `cases` 当前基线键保持不变。引用边与指纹由 routing 根节点 `artifacts_passing[]` 和 `intake_contract.py` 校验。§7.3、§7.6、§13.11、§14.3.3 四处口径一致。

**基线代码证据（main @ `48e8c21`）**：`scripts/progress_contract.py` blob SHA `792c5dfd60136b3a07ab52a87b938ee2b1ce10db`。当前实现遍历 `progress.artifacts.items()`，校验键名非空、值为相对路径、拒绝绝对路径/`..`/解析后逃逸 task root，并要求路径存在；没有固定 artifact key allowlist。因此可扩展 `artifacts` 键而不修改 `progress_contract.py`，但新键必须遵守相同路径约束。**写入顺序**：先将产物写入临时文件并原子替换到 run-scoped 目标路径，确认文件存在/可读后，再更新 `progress.json.artifacts`；禁止先登记后落盘，避免进度校验在中间态失败。
- 单任务需求侧分析不写设计检查点、不创建 `progress.json`；只有在**复合任务**中作为前序阶段时才封存报告并登记相应 artifacts。

#### 14.3.4 跨任务复用矩阵（哪些可直接消费 / 必须重验）

| 前序产物内容 | 后序可否直接消费 | 依据 |
|---|---|---|
| 已确认的需求边界、范围排除、来源版本 | 可复用，但消费前仍校验 source_manifest | 语义稳定，§6 准入证据 |
| 可测试性结论（KNOWN/NOT_APPLICABLE） | 可复用 | 有明确判定与理由 |
| 需求质量报告中的分档、四维结论、blocked scopes、风险信号 | 可复用为 `requirement_quality_context` 输入；后序设计重新执行设计门禁 | 由 `coverage_check` 形成；风险范围不可直接套用 |
| 需求评审意见中的 `open_questions` / 待确认清单 | 可复用为 `open_questions` 输入；不得视为已确认需求 | 由 `requirement_review.semantic_review` 形成 |
| 用例评审意见中的缺陷/建议 | 可复用为 `review_findings` 输入；revision/compression 仍须核对受影响范围 | 由 `review.semantic_review` 形成 |
| 已校验的用例基线 | 可复用为 `case_baseline` 输入 | 单任务导出使用既有 `cases`；复合任务使用 `cases_input` 或 `cases_new_design` / `cases_revision` / `cases_compression` 不可变快照 |
| 风险信号识别（列表） | 必须重验后序设计路由 | 后序进入设计阶段后按 §3 重新定级，不可直接套 overlay |
| 用例身份映射 `case_uid` | 必须核对 | `revision_gate_contract.py` 验证，不得假设稳定 |
| 模板渲染契约 | revision/compression/export_only 必须继承并校验 `template_snapshot`；不得静默切换 | §6.6、§14.4.4 |


#### 14.3.5 前序产物缺失/失效的降级与阻断策略（评审要求补）

| 情形 | 检测 | 处置 |
|---|---|---|
| 产物文件缺失 | `resolve_ref_key` 失败 | **阻断**该 `artifacts_passing` 边并报错；不得静默当作空输入继续 |
| 阶段快照被覆盖/原位修改 | 快照内容指纹与边记录不一致 | 阻断消费；从对应生产阶段重新生成新的不可变快照，不得覆盖历史快照 |
| 来源清单缺失/引用键未登记 | `source_manifest` 校验或 `resolve_ref_key` 失败 | 阻断边；不得退化为只校验主需求版本 |
| `source_edge_ref` 缺失/不唯一/循环引用 | 生产边解析或 DAG 校验失败 | 阻断边；不得只校验上游文件字节而跳过上游规则/来源指纹 |
| 上游产物规则或来源失效 | 递归 `verify_source_version` 发现上游边失效 | 当前产物及所有依赖它的后续边一并失效，按最小回归重跑上游生产阶段 |
| 内容指纹 / 需求版本 / 规则指纹变化 | `verify_fingerprint` / `verify_source_version` / `verify_rule_fingerprint` 失败 | 前序产物**失效**，按 §6 最小回归重跑对应生产阶段，重新封存后再传；不复用旧结论 |
| 契约版本不兼容 | `verify_contract_version` 失败 | 阻断并提示升级/迁移；不猜测兼容 |
| 产物 schema 版本不兼容 | `verify_artifact_version` 失败 | 阻断并提示升级/迁移；不得仅因 JSON 可解析就视为兼容 |
| 上游为纯只读报告且无下游设计阶段 | 无 `artifacts_passing` 边 | 不要求登记 artifacts；单任务独立交付（§14.3.3） |

#### 14.3.6 规格评分与实现后证据门禁（RU2）

**分支前（RU2 规格评分）**：只检查本节是否已把 `artifacts_passing[]` 的字段结构、六要素、`source_manifest` 三类来源、`rule_fingerprint`、`artifact_key` / `consume_as`、生产者/消费者任务与正式阶段键、`producer_task_id` / `producer_run_id`、不可变快照、递归失效、DAG 无环、路径隔离、原子登记、旧任务兼容和缺失/失效策略定义到可直接实现的程度；并要求合法/非法序列生成算法、输入边正反例与预期校验结果齐全。该阶段不得要求 `selftest_intake.py` 生成器或 CI 执行结果已经存在。

**实现后（RU2 执行证据门禁）**：波次 4 必须实现并运行以下证据：
- 合法任务序列由正式生成器按唯一语法确定性展开，穷举全集；非法序列反例全部拒绝，测试输出包含生成数量、序列清单与校验摘要；
- routing 根节点 `artifacts_passing[]` 六要素、`source_manifest`、`rule_fingerprint`、`artifact_key` / `consume_as`、`producer_task_id` / `producer_run_id` 正反例通过；
- external_source / run_snapshot / produced_artifact 三类来源均有正反例；递归失效、DAG 无环、run_id 路径隔离、快照不可变、原子登记测试通过；
- 旧任务无该字段仍通过；报告/评审/用例快照与 `template_snapshot` 元数据引用正确登记到 `progress.json.artifacts`；`progress_contract.py` 不被无必要修改，边校验由 `intake_contract.py` 执行。

实践轨仅留证：记录复用前后对比（跳过/重算阶段、指纹状态），不评分。

---


### 14.4 阻断问题 4：Template Profile 补到可实现程度

评审指出 §6.3 的 Profile Schema 缺少六类关键设计，且"默认零回归 ≠ 九列顺序一致"。本节逐项补齐到**可直接编写解析器 / 渲染器 / 校验器**的程度，权威依据为 `field-spec.md` §1/§8/§9 实读。

#### 14.4.1 字段与 IR 的数据映射（补齐"无法确定如何取值"）

Profile 的 `columns[]` 每列必须声明到 IR 的取值规则。评审指出单值 `path` 无法表达"F 列同列多来源"与"E 列按行类型输出不同值"，故 v1.7 将 `ir_binding` 升级为**多来源 + 按行作用域条件取值**模型：

| 字段 | 含义 | 取值 / 约束 |
|---|---|---|
| `ir_binding.sources[]` | 该列的取值来源列表（**可多个**），按 `row_scope` 分派到不同行 | 每项 = `{row_scope, path, join, on_empty, empty_value?, alignment?, pair_group?}`；同一列可同时含 `precondition` 与 `step` 两个来源 |
| `sources[].row_scope` | 该来源落在哪种行 | 枚举：`precondition`（前提条件行）/ `step`（步骤行）/ `case`（wide 单行）；固定值不属于 row_scope，使用 `value_by_row_scope` 或 `constant` 表达 |
| `sources[].path` | IR 取值路径（IR = `cases.json` schema v1） | 如 `cases[].用例编号` / `cases[].前置条件` / `cases[].步骤[].动作` / `cases[].步骤[].预期`；在 `layout=step_rows` 且 `row_scope=step` 时，步骤数组路径必须用当前 `row_context.step_index` 取单个元素，不得把整组步骤数组传给 `join=none` |
| `sources[].on_empty` | 来源无值时的处理 | `blank` / `literal` / `error`；默认 `error`，`literal` 时必须声明 `empty_value`。`null`、空字符串、空数组均视为无值；数组中夹杂空元素按数据错误处理，不静默过滤 |
| `sources[].join` | 该来源多值序列化规则 | `none`（要求恰好一个值；零值按 `on_empty` 处理，多值报错）/ `nonewline`（按原顺序直接拼接，不插入分隔符）/ `numbered_newline`（一个值原样输出；两个及以上按 `1. 值`、`2. 值` 编号并以换行分隔） |
| `sources[].alignment` / `sources[].pair_group` | 跨列数组按索引配对（仅 wide 布局） | `alignment=by_index` 时必须声明 `pair_group`；同一组内 `content` 的动作数组与 `expected` 的预期数组长度必须相等，第 k 项一一对应。配对只做索引一致性校验，各列随后独立按自身 `join` 序列化；不允许错位、截断或静默补空 |
| `ir_binding.value_by_row_scope` | **条件值/无来源行回退**：按行类型输出不同值（可显式输出空字符串） | 可与 `sources[]` 并存，但同一 row_scope 不得同时声明 source 与 value；例如 A–D 列在 step 行回退为空，G 列在 precondition 行回退为空。缺少当前 row_scope 的 source 与 value 时视为 Schema 错误 |
| `ir_binding.constant` | 所有行共用的固定值，仅适用于所有 row_scope 值相同的列 | 与 `sources[]`、`value_by_row_scope` 完全互斥；需要按行区分时必须使用 `value_by_row_scope`，不得再依赖 row_rules 覆盖常量 |

**唯一求值顺序（解析器必须按序执行，不得自行调换）**：
1. 校验 `template_schema_version`、语义 key 唯一性、`row_scope` 枚举及绑定结构；
2. 按 `layout` 与 IR 数据结构确定目标行集合及每行 `row_context`；`row_rules` 不参与生成，只在末步执行断言；
3. 对当前列/当前行，按互斥关系选择唯一来源：命中 `sources[].row_scope` 则解析 `path`；在 `step_rows + row_scope=step` 下，`cases[].步骤[].字段` 必须按 `row_context.case_index` 与 `row_context.step_index` 解析为当前步骤的单个字段值；在 `wide + row_scope=case` 下才解析完整步骤数组；否则取对应 `value_by_row_scope`；否则取 `constant`；三者均无适用值即 Schema 错误；
4. 对来源结果执行空值判定与 `on_empty`；`value_by_row_scope` 中显式 `""` 是合法值，不触发 `on_empty`；
5. 对声明 `alignment=by_index` 的 wide 来源按 `pair_group` 校验各数组长度及索引一一对应；
6. 对来源值执行 `join` 序列化：`none` 只接收一个值；`nonewline` 直接串接；`numbered_newline` 单值不编号、多值按 1..N 编号换行；
7. 执行 `row_rules` 的行数、字段落点、步骤/预期配对及格式断言。`row_rules` 只校验，不得覆盖 `ir_binding` 已求出的单元格值；`constant` 不允许被任何行规则覆写。

**语义关系澄清（统一 step / content / precondition 三者，解决评审指出的词表冲突）**：
- `content` 是**语义 key / 表头列**（标准表头"用例内容"），表示一个列概念。
- `precondition` 与 `step` **不是独立语义 key**，而是 `content` 列在 `row_scope=precondition` / `row_scope=step` 两种行上的**取值来源**，通过 `sources[]` 表达。
- 因此关键列词表只列 `content`（唯一语义 key），不列 `step`/`precondition`；§14.4.3、§14.4.5、§14.4.6 中的"关键列"统一为 `content` 与 `expected`，`step` 一词仅表示行作用域或来源路径，不再作为可映射的表头 key。

**内置 default profile 的九列绑定（逐列，作为零回归基准）**：

| 列 | 语义 key | ir_binding |
|---|---|---|
| A 用例编号 | `case_id` | `sources:[{row_scope:precondition,path:cases[].用例编号,join:none}]`; `value_by_row_scope:{step:""}` |
| B 用例标题 | `title` | `sources:[{row_scope:precondition,path:cases[].用例标题,join:none}]`; `value_by_row_scope:{step:""}` |
| C 优先级 | `priority` | `sources:[{row_scope:precondition,path:cases[].优先级,join:none}]`; `value_by_row_scope:{step:""}` |
| D 用例类型 | `case_type` | `sources:[{row_scope:precondition,path:cases[].用例类型,join:none}]`; `value_by_row_scope:{step:""}` |
| E 标识 | `row_marker` | `value_by_row_scope:{precondition:"前提条件",step:"步骤"}` |
| F 用例内容 | `content` | `sources:[{row_scope:precondition,path:cases[].前置条件,join:numbered_newline,on_empty:literal,empty_value:"无"},{row_scope:step,path:cases[].步骤[].动作,join:none}]` |
| G 预期结果 | `expected` | `sources:[{row_scope:step,path:cases[].步骤[].预期,join:none}]`; `value_by_row_scope:{precondition:""}` |
| H 执行结果 | `execution_result` | `value_by_row_scope:{precondition:"",step:"NOT RUN"}`（按行直接取值；前提行明确为空，步骤行默认 NOT RUN） |
| I 备注 | `remarks` | `value_by_row_scope:{precondition:"",step:""}`（显式留空；无来源） |

> 该表即为解析器 / 渲染器的**唯一取值依据**：F 列两个来源分别落在前提行与步骤行，E 列按行类型取不同值，均无需开发者推断。

#### 14.4.2 逐步骤行与前置条件行的行映射规则（补齐"重复行规则 / 行映射"）

**内置默认布局（`layout=step_rows`，`field-spec.md` §1 逐条落地）**：

| 规则 | 精确定义 |
|---|---|
| 行结构 | 每个用例 = 1 个前提条件行 + N 个步骤行（N = 该用例步骤数）；用例之间无空行 |
| A–D | 只在前提条件行填写；步骤行留空 |
| E 标识 | 前提条件行="前提条件"；步骤行="步骤" |
| F 内容 | 前提条件行=前置条件（多条在同一格编号换行，一条不编号，无条件写"无"，整格 ≤100 字符）；步骤行=一个具体动作 |
| G 预期 | 前提条件行留空；每个步骤行填该步一个可观察、可判定结果 |
| H 执行结果 | 前提条件行留空；步骤行默认 `NOT RUN`，四状态下拉 |
| I 备注 | 留空 |
| 步骤配对 | 第 k 个步骤行的 F/G/H 必须来自同一 `步骤[k]`，不得错位（渲染断言） |
| 边界 | 末步边框分界；行高/列宽按实际文本计算；只筛选 H 列、不排序 |
| sheet | 仅「测试用例」一个 sheet，无隐藏辅助页签 |

**客户 wide 布局（`layout=wide`，`field-spec.md` §9 落地）**：一行一用例；动作与预期分别从 `cases[].步骤[].动作`、`cases[].步骤[].预期` 取数组，二者声明同一 `pair_group=steps` 与 `alignment=by_index`，长度必须相等且第 k 项对应；各列再独立使用 `numbered_newline` 序列化为单元格文本。执行结果按相同步骤索引映射；不复制样式/合并/公式/原验证/辅助 sheet。

**`row_rules` 机器可读 Schema（`template_schema_version=1`）**：`row_rules` 必须是对象，不接受自然语言字符串或任意键值；`row_rules.schema_version` 当前为 `1`，独立标识 row_rules 子结构版本；`template_schema_version` 仍负责整个 Profile Schema 版本。结构如下：

```json
{
  "schema_version": 1,
  "rules": [
    {
      "id": "default.precondition.count",
      "type": "row_count",
      "scope": "per_case",
      "when": {"row_scope": "precondition"},
      "params": {"equals": 1},
      "on_failure": "error"
    },
    {
      "id": "default.step.count",
      "type": "row_count",
      "scope": "per_case",
      "when": {"row_scope": "step"},
      "params": {"equals_ir_path": "cases[].步骤.length"},
      "on_failure": "error"
    },
    {
      "id": "default.step.metadata.blank",
      "type": "cells_blank",
      "scope": "per_row",
      "when": {"row_scope": "step"},
      "params": {"column_keys": ["case_id", "title", "priority", "case_type"]},
      "on_failure": "error"
    },
    {
      "id": "default.precondition.expected.blank",
      "type": "cells_blank",
      "scope": "per_row",
      "when": {"row_scope": "precondition"},
      "params": {"column_keys": ["expected", "execution_result"]},
      "on_failure": "error"
    },
    {
      "id": "default.step.expected.pair",
      "type": "paired_values",
      "scope": "per_case",
      "params": {
        "left_column_key": "content",
        "left_ir_path": "cases[].步骤[].动作",
        "right_column_key": "expected",
        "right_ir_path": "cases[].步骤[].预期",
        "pair_group": "steps",
        "alignment": "by_index",
        "require_equal_length": true
      },
      "on_failure": "error"
    },
    {
      "id": "default.workbook.sheet.count",
      "type": "sheet_count",
      "scope": "workbook",
      "params": {"equals": 1},
      "on_failure": "error"
    },
    {
      "id": "default.sheet.name",
      "type": "sheet_name",
      "scope": "sheet",
      "params": {"equals": "测试用例"},
      "on_failure": "error"
    },
    {
      "id": "default.sheet.no_blank_rows",
      "type": "no_blank_rows",
      "scope": "sheet",
      "params": {"enabled": true},
      "on_failure": "error"
    }
  ]
}
```

**机器可执行 JSON Schema（Draft 2020-12）**：下列 Schema 是 `row_rules` 的结构校验权威；紧随其后的文字规则补充跨字段语义约束（如 `id` 唯一、`scope` 与 `when` 兼容）。

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:qaflow:template-profile:row-rules:1",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version", "rules"],
  "properties": {
    "schema_version": {"const": 1},
    "rules": {
      "type": "array",
      "items": {"oneOf": [
        {"$ref": "#/$defs/row_count"},
        {"$ref": "#/$defs/cells_blank"},
        {"$ref": "#/$defs/cell_equals"},
        {"$ref": "#/$defs/paired_values"},
        {"$ref": "#/$defs/sheet_count"},
        {"$ref": "#/$defs/sheet_name"},
        {"$ref": "#/$defs/no_blank_rows"}
      ]}
    }
  },
  "$defs": {
    "base": {
      "type": "object",
      "additionalProperties": false,
      "required": ["id", "type", "scope", "params"],
      "properties": {
        "id": {"type": "string", "pattern": "^[a-z0-9][a-z0-9._-]{0,63}$"},
        "type": {"enum": ["row_count", "cells_blank", "cell_equals", "paired_values", "sheet_count", "sheet_name", "no_blank_rows"]},
        "scope": {"enum": ["workbook", "sheet", "per_case", "per_row"]},
        "when": {"$ref": "#/$defs/when"},
        "params": {"type": "object"},
        "on_failure": {"enum": ["error", "warning"], "default": "error"}
      }
    },
    "when": {
      "type": "object",
      "additionalProperties": false,
      "minProperties": 1,
      "properties": {
        "layout": {"enum": ["step_rows", "wide"]},
        "row_scope": {"enum": ["precondition", "step", "case"]}
      },
      "anyOf": [{"required": ["layout"]}, {"required": ["row_scope"]}]
    },
    "row_count": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"required": ["when"], "properties": {
          "type": {"const": "row_count"},
          "scope": {"const": "per_case"},
          "when": {"oneOf": [{"type": "object", "required": ["row_scope"], "properties": {"row_scope": {"enum": ["precondition", "step"]}}}, {"type": "object", "required": ["layout", "row_scope"], "properties": {"layout": {"const": "wide"}, "row_scope": {"const": "case"}}}]},
          "params": {"oneOf": [
            {"type": "object", "additionalProperties": false, "required": ["equals"], "properties": {"equals": {"type": "integer", "minimum": 0}}},
            {"type": "object", "additionalProperties": false, "required": ["equals_ir_path"], "properties": {"equals_ir_path": {"const": "cases[].步骤.length"}}}
          ]}
        }}
      ]
    },
    "cells_blank": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"required": ["when"], "properties": {
          "type": {"const": "cells_blank"},
          "scope": {"const": "per_row"},
          "when": {"type": "object", "required": ["row_scope"], "properties": {"row_scope": {"enum": ["precondition", "step", "case"]}}},
          "params": {"type": "object", "additionalProperties": false, "required": ["column_keys"], "properties": {"column_keys": {"type": "array", "minItems": 1, "uniqueItems": true, "items": {"enum": ["case_id", "title", "priority", "case_type", "row_marker", "content", "expected", "execution_result", "remarks"]}}}}
        }}
      ]
    },
    "cell_equals": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"required": ["when"], "properties": {
          "type": {"const": "cell_equals"},
          "scope": {"const": "per_row"},
          "when": {"type": "object", "required": ["row_scope"], "properties": {"row_scope": {"enum": ["precondition", "step", "case"]}}},
          "params": {"type": "object", "additionalProperties": false, "required": ["column_key", "equals"], "properties": {"column_key": {"enum": ["case_id", "title", "priority", "case_type", "row_marker", "content", "expected", "execution_result", "remarks"]}, "equals": {"type": ["string", "number", "boolean"]}}}
        }}
      ]
    },
    "paired_values": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"properties": {
          "type": {"const": "paired_values"},
          "scope": {"const": "per_case"},
          "params": {"type": "object", "additionalProperties": false, "required": ["left_column_key", "left_ir_path", "right_column_key", "right_ir_path", "pair_group", "alignment", "require_equal_length"], "properties": {
            "left_column_key": {"const": "content"},
            "left_ir_path": {"const": "cases[].步骤[].动作"},
            "right_column_key": {"const": "expected"},
            "right_ir_path": {"const": "cases[].步骤[].预期"},
            "pair_group": {"type": "string", "minLength": 1},
            "alignment": {"const": "by_index"},
            "require_equal_length": {"const": true}
          }}
        }}
      ]
    },
    "sheet_count": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"properties": {"type": {"const": "sheet_count"}, "scope": {"const": "workbook"}, "params": {"type": "object", "additionalProperties": false, "required": ["equals"], "properties": {"equals": {"type": "integer", "minimum": 1}}}}}
      ]
    },
    "sheet_name": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"properties": {"type": {"const": "sheet_name"}, "scope": {"const": "sheet"}, "params": {"type": "object", "additionalProperties": false, "required": ["equals"], "properties": {"equals": {"type": "string", "minLength": 1}}}}}
      ]
    },
    "no_blank_rows": {
      "allOf": [
        {"$ref": "#/$defs/base"},
        {"properties": {"type": {"const": "no_blank_rows"}, "scope": {"const": "sheet"}, "params": {"type": "object", "additionalProperties": false, "required": ["enabled"], "properties": {"enabled": {"type": "boolean"}}}}}
      ]
    }
  }
}
```

**Schema 约束（严格拒绝未知字段）**：
- 根对象只允许 `schema_version`、`rules`；`schema_version` 当前必须为整数 `1`；`rules` 必须为数组，可为空但内置 default 不得为空。
- 每条规则只允许 `id`、`type`、`scope`、`when`、`params`、`on_failure`；`id` 必填且在同一 profile 内唯一，匹配 `^[a-z0-9][a-z0-9._-]{0,63}$`；`type` 必填；`scope` 必填；`params` 必须为对象；`on_failure` 仅 `error` / `warning`，默认 `error`。
- `scope` 枚举：`workbook`、`sheet`、`per_case`、`per_row`。`when` 对 `row_count`、`cells_blank`、`cell_equals` 必填且必须含 `row_scope`；对其他规则可省略。`when` 只允许 `layout`（`step_rows` / `wide`）和 `row_scope`（`precondition` / `step` / `case`），至少提供一个；条件必须与当前 profile 的 layout / row_scope 兼容：`step_rows` 仅允许 `precondition` / `step`，`wide` 仅允许 `case`，且 `case` 必须显式声明 `layout=wide`。
- `type` 枚举与参数结构：`row_count`（`scope=per_case`；`params` 必须且只能含 `equals` 或 `equals_ir_path` 之一，前者为非负整数，后者当前只允许 `cases[].步骤.length`，仅适用于 `row_scope=step`；`row_scope=case` 仅适用于 `layout=wide`，按当前用例计数，不允许表达式/脚本求值）；`cells_blank`（`scope=per_row`；`params.column_keys` 为非空且无重复的语义 key 数组）；`cell_equals`（`scope=per_row`；`params.column_key` 与 `params.equals` 必填，`equals` 仅允许 string / number / boolean）；`paired_values`（`scope=per_case`；左右列 key、左右 IR path、`pair_group`、`alignment=by_index`、`require_equal_length=true` 均必填；当前 IR path 仅允许 `cases[].步骤[].动作` 与 `cases[].步骤[].预期` 的配对）；`sheet_count`（`scope=workbook`；`params.equals` 为正整数）；`sheet_name`（`scope=sheet`；`params.equals` 为非空字符串）；`no_blank_rows`（`scope=sheet`；`params.enabled` 必须为布尔值）。
- `row_rules` 只负责可机器判定的行/单元格/工作簿结构断言，不负责生成、覆盖或改写单元格值；样式、列宽、行高、边框、冻结窗格和筛选仍由 `style_policy` / profile 字段与零回归检查负责。IR path 是白名单字面路径，不支持通配求值、函数、索引表达式或任意代码执行。
- 执行时先按 `id` 字典序稳定排序规则，再逐条求值；任何 `error` 失败阻断渲染/交付，`warning` 失败必须进入 `degraded_notes`，不得静默忽略。未知 `type`、未知参数、无效路径、重复 `id`、不匹配的 `scope` 或 `when` 均为 Schema 错误。
- `step_rows` 内置 profile 必须至少包含上述五条等价断言；`wide` profile 必须包含 `paired_values` 等长断言，并且每条 `content` / `expected` 的数组来源使用同一 `pair_group`。客户 profile 可以增加规则，但不得删除 `content`/`expected` 配对与关键列存在性门禁。

#### 14.4.3 列缺失/重复/别名冲突的处理优先级（补齐"映射结果不确定"）

按以下**先结构校验、后语义映射**顺序执行；结构错误不得被后续精确匹配或别名匹配掩盖：

1. **表头结构校验**：空列名、多层表头、合并表头或重复表头均先识别并记录；无法无损展开时阻断自动映射并报告差异（§9.4/§9.7）。重复字段不得静默选择第一列，须用户确认具体列映射后才能继续。
2. **语义 key 精确匹配**：表头原文命中内置语义 key 的标准表头（§14.4.5）时优先绑定；同一语义 key 不得绑定多个目标列。
3. **别名匹配**：表头命中 `columns[].aliases[]` 时按 profile 声明绑定；若同一表头同时命中多个不同语义 key，视为映射歧义，要求用户确认，不得按声明顺序静默猜测。若多个别名都指向同一语义 key，可合并为一次命中并记录来源。
4. **关键列缺失**：`content` 或 `expected` 的语义 key 无任何表头命中 → **阻断交付**（关键列缺失，不静默漏步骤/预期），提示用户补充或确认。`step`/`precondition` 不是可映射 key，不参与此项判定（见 §14.4.1 语义关系澄清）。
5. **非关键列缺失**：允许保留列或空映射，标记 WARNING 并在交付说明披露；不得影响关键列映射。

#### 14.4.4 模板版本变更与兼容规则（补齐"历史修订布局漂移"）

- Profile 带 `version`（`MAJOR.MINOR.PATCH` 语义化版本字符串），内置 default profile 的 version 锁定为基准值；客户 profile 的版本由提供方声明。
- 每次交付在 `intake_report.json.template` 写入 `profile_id`、`profile_version`、`template_schema_version`、`source`、`layout`、`selection_mode`、`content_fingerprint`、`columns_map`、`unmapped_columns`、`degraded_notes`；继承或确认覆盖时另写 `inherited_from`（原 snapshot 引用与 profile 指纹），作为该用例基线的**渲染契约快照**。
- `revision` / `compression` / `export_only` 必须沿用原用例基线 `template_snapshot` 中的 `profile_id` / `profile_version` / `content_fingerprint`；仅 `revision` 可按 BD-7 经用户明确确认后换 profile，并执行重新映射 + 引用核对；`compression` / `export_only` 不允许换 profile。`new_design` 才是默认 profile 选择入口。
- 历史基线缺少 `template_snapshot` 时，仅当规范化结构/行为与 builtin default profile 全部匹配才可推断为 builtin，并在当前任务创建新的不可变 snapshot；否则必须要求用户确认目标映射或阻断，不得静默回退到九列。
- profile 定义变更（列增删/语义 key 变更/布局变更）必须升 version，并对历史基线的渲染快照做兼容性检查：不兼容则阻断并提示迁移，不自动套用新版本。
- 版本递增规则：仅文案/非行为元数据修正升 PATCH；新增可选列、别名或向后兼容映射升 MINOR；删除/重命名语义 key、改变列映射/布局/必填约束等不兼容变化升 MAJOR。Schema 结构自身变化则提升 `template_schema_version`，不得只提升 profile `version` 代替。
- 内置 default profile 的变更等同"核心渲染契约变化"，触发全量评测（沿用阶段 2.5 触发条件）。

**`template_snapshot.content_fingerprint` 唯一计算算法**（与 §14.3.2 的业务产物 `content_fingerprint` 命名相同但哈希对象不同；本节优先适用于 `template_snapshot`）：
1. `template_snapshot` 必须保存完整、已解析且通过 Schema 校验的 `profile_payload`（即 profile 本体，明确不含 `content_fingerprint` 字段；`content_fingerprint` 作为 snapshot 外层同级字段单独保存；至少包含 `template_schema_version`、`id`、`version`、`source`、`sheet_name`、`layout`、`style_policy`、`columns`、`row_rules`、`conflict_priority`、`fallback`、`validations`、`frozen_header`、`autofilter` 等所有参与渲染/校验的字段）。只保存 `profile_id` / `profile_version` 而不保存完整 payload，不足以在未来重算指纹，属于不完整快照。
2. 计算前验证所有字符串均为 Unicode NFC；非 NFC 字符串必须拒绝并要求规范化后重新导入，不得在哈希时静默改写业务文本。Profile payload 仅允许 JSON object / array / string / integer / boolean / null；整数必须位于有符号 64 位范围；禁止浮点数、NaN / Infinity、重复对象键、非 JSON 类型及未声明字段。需要小数语义的样式值必须以带单位的规范字符串表达（如 `"12.5pt"`），不得以浮点数进入指纹输入。
3. `canonical_payload` = 在 Python 标准库中执行 `json.dumps(profile_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")` 的结果。对象键按 Unicode 码点升序；数组保持原顺序；不增加空白；不做额外字段删除；所有实现必须使用完全相同的参数，不得使用平台默认编码或缩进输出。
4. `content_fingerprint` = `"sha256:" + lowercase_hex(SHA256(canonical_payload))`，必须为 `sha256:` 加 64 位小写十六进制字符。计算输入**包含** `template_schema_version`、`id`、`version`、全部 `columns[].ir_binding`、`row_rules`、冲突优先级、回退、校验及样式行为字段；`profile_payload` 只排除 profile 顶层 `content_fingerprint` 本身，不排除任何其他 profile 字段；snapshot 外层的 path / created_at 等元数据不属于 `profile_payload`，自然不参与哈希。Profile payload 内不得放入 `generated_at`、`updated_at` 等运行时字段；若出现未声明字段，Schema 校验失败，不得自行决定排除。
5. 创建快照时计算并封存指纹；读取/继承/导出前必须对封存的 `profile_payload` 重新计算并逐字比较。缺失 payload、格式不合法或指纹不一致均视为快照损坏/过期，阻断继承和导出；snapshot 外层的 `profile_id` / `profile_version` / `template_schema_version` / `source` / `layout` 必须与 `profile_payload` 对应字段逐项一致，否则同样阻断；不得自动回退到当前 profile。
6. 任一参与哈希的字段变化必然改变指纹。任何行为变化必须按前述 SemVer 规则提升 profile `version`；Schema 结构变化提升 `template_schema_version`。相同 `id` / `version` 却出现不同指纹，视为版本复用违规并阻断；旧 snapshot 保持不可变，新 profile 生成新 snapshot，不得原位覆盖。


**指纹边界**：该指纹标识的是“完整模板渲染契约 profile”，不是 XLSX 文件字节哈希，也不是 `template_snapshot` 外层 JSON 的哈希。它使用与 §14.3.2 相同的确定性 JSON 序列化思想，但哈希输入范围不同：业务产物按 §14.3.2 的 metadata 排除规则；模板 profile 按本节完整 profile_payload 规则，不排除任何 profile 业务字段。工作簿实际输出的结构/样式/行为由 §14.4.7 的规范化零回归检查验证；三者不可互相替代。

#### 14.4.5 语义 key 标准词表（落地 DF-5）

唯一词表写入 `references/template-contract.md`，`template_profile.py` 据此校验：

| 语义 key | 标准表头 | 常见别名 | 关键列 |
|---|---|---|---|
| `case_id` | 用例编号 | 编号 / ID / Case ID | 是 |
| `title` | 用例标题 | 标题 / 用例名称 | 否 |
| `priority` | 优先级 | 级别 / Priority | 否 |
| `case_type` | 用例类型 | 类型 | 否 |
| `row_marker` | 标识 | 行类型 | 否 |
| `content` | 用例内容 | 操作步骤 / 内容 / 前置条件与步骤 / 步骤 / Step | 是 |
| `expected` | 预期结果 | 预期 / Expected Result | 是 |
| `execution_result` | 执行结果 | 执行状态 / Result | 否 |
| `remarks` | 备注 | 说明 / Comment | 否 |

> **唯一 key 纪律（v1.7）**：词表只定义 9 个语义 key，`content` 是"步骤/前置条件"的唯一列级 key；`step`、`precondition` 仅为 `ir_binding.sources[].row_scope` 或 IR 路径片段，**不得**作为独立表头 key 出现。§14.4.3 的"关键列"、§14.4.6 的"关键列缺失"均指 `content`/`expected`，与本节词表一致。别名"步骤/Step"命中后一律绑定 `content`，再按 `row_scope` 分派来源。

别名只做值映射、表头原文不改（§9.5）；词表外字段按 §14.4.3 优先级 4/5 处理。

#### 14.4.6 模板解析失败的回退机制（补齐"解析失败影响正常交付"）

| 失败情形 | 回退动作 | 交付披露 |
|---|---|---|
| `new_design` 的模板文件不可读 / 格式不支持 | 不静默 fallback；先尝试内置默认 profile 生成可审阅本地产物，并明确提示模板未被采用 | `degraded_notes` 写明失败原因 |
| `new_design` 的关键列缺失（content/expected） | 阻断该模板，按用户明确选择：改用内置默认 / 补充表头后重试 | 交付说明写缺口 |
| `revision` / `compression` / `export_only` 的关键列缺失或模板结构与 snapshot 不匹配 | **阻断渲染/导出**；不得自动改用内置默认；仅 `revision` 可在用户确认后按 `confirmed_override` 重新映射 | 交付说明写明受影响列与原 profile |
| 别名歧义 / 重复字段 | 保留原文 + 告警；若影响 `content` / `expected` 等关键列则阻断，非关键列可在披露后交付可靠映射部分并请求确认 | `unmapped_columns` 逐列列出 |
| `new_design` 的在线模板无读取权限 | 完成本地交付（按内置默认或本地模板），仅说明在线读取/写入的实际条件；继承型任务按 profile 快照缺失规则处理 | §9.7 诚实披露 |
| 解析脚本自身异常 | 不得静默产出空表；新设计任务可按明确回退流程生成内置默认 profile 的可审阅产物 | 记录异常，不称"已按模板生成" |
| legacy baseline 缺少 `template_snapshot`，且规范化结构/行为与 builtin default 完全一致 | 创建一次性 builtin bootstrap snapshot，`selection_mode=inherited`，记录原基线指纹 | 披露为 legacy 推断，不声称原始 profile 已知 |
| 继承 profile 快照损坏/版本不兼容，或 legacy baseline 与 builtin 不完全匹配 | **阻断自动渲染/导出**；不得静默回退 builtin。仅 `revision` 可在用户确认后按 `confirmed_override` 重新映射 | 披露缺失/不兼容的 profile_id/version 与受影响范围，保留原基线 |

**硬纪律**：任何回退都不把"未采用客户模板"表述为"已按模板交付"；`template_support` 摘要字段必须反映实际采用的 profile。继承型任务的 profile 丢失不是普通解析失败，必须按上表阻断，不得自动 fallback。

#### 14.4.7 默认模板零回归的完整行为清单（落地 DF-6）

零回归**不只是九列顺序一致**，而是以下**全部交付行为**与现状逐项一致（依据 `field-spec.md` §1/§8）：

| # | 行为 | 零回归判据 |
|---|---|---|
| 1 | 九列表头与顺序 | A–I 表头原文与顺序逐字一致 |
| 2 | 逐步骤行布局 | 1 前提行 + N 步骤行；A–D 仅前提行；用例间无空行 |
| 3 | 前置条件写法 | 多条编号换行、一条不编号、无条件写"无"、整格 ≤100 字符 |
| 4 | 步骤–预期配对 | 第 k 步骤行 F/G/H 同源 `步骤[k]`，不错位 |
| 5 | 执行结果 | 步骤行默认 `NOT RUN`，四状态下拉；前提行 H 空 |
| 6 | 下拉校验 | `NOT RUN/PASS/FAIL/BLOCK` 四值，仅 H 列步骤行 |
| 7 | 素色 | 统一素色，无条件着色 |
| 8 | 备注 | 设计阶段 I 列留空 |
| 9 | 文件结构 | 仅「测试用例」一个 sheet，无隐藏/辅助 sheet |
| 10 | 筛选与排序 | 只筛选 H 列，不排序 |
| 11 | 格式 | 行高/列宽按实际文本计算，末步边框分界 |
| 12 | 校验行为 | `design_validation.py`/`validation_contract.py`/`proofread.py` 对默认 profile 输出的判定结论与现状一致 |

**判定方法（客观可判定，分两层）**：内置 profile 在**同一份基准 `cases.json`** 上渲染。第一层为必需门禁：对工作簿解包并规范化后比较工作表、单元格值/类型、行列维度、样式、数据验证、冻结窗格、筛选范围、边框、行高/列宽及文件结构，覆盖 #1–#11；三个校验脚本的全量单测结论与现状一致（#12），旧样例回放全部通过。第二层为附加门禁：仅当生成器保证 ZIP 条目顺序、时间戳及文档元数据确定性时，才要求 XLSX 文件逐字节一致；若不具备确定性，不得因 ZIP 元数据差异判定业务回归，但规范化结构比较必须全部通过。任一必需结构/行为不符 → 默认零回归**不达标**，不得进入波次 5 集成验收。

#### 14.4.8 Profile Schema 与 Snapshot 最终字段表（合并 §6.3 + 本节补丁）

| 字段 | 来源 | 作用 |
|---|---|---|
| `template_schema_version` | §6.3（独立 Schema 版本） | Profile 文档结构版本；与 Profile 自身 `version` 分离，解析器按该版本选择 Schema 并拒绝未知主版本 |
| `id`/`name`/`version`/`source` | §6.3 | 标识、业务版本、来源类型 |
| `sheet_name`/`layout`/`style_policy` | §6.3 | 主表名、布局、样式策略 |
| `columns[]`（含 `key`/`header`/`required`/`aliases`/`enum`） | §6.3 | 列定义 |
| `columns[].ir_binding` | §14.4.1（v1.7 多来源模型；v1.8 明确求值顺序） | `sources[]`（多来源：row_scope+path+join+on_empty；wide 可加 alignment+pair_group）/ `value_by_row_scope`（按行条件值）/ `constant`（全行固定值，三者互斥）；语义 key 仅 9 个，`content` 为步骤与前置条件的唯一列级 key |
| `execution_result_key`/`validations[]`/`frozen_header`/`autofilter` | §6.3 | 执行结果列、下拉、冻结、筛选 |
| `row_rules` | §14.4.2 新增 | `schema_version` + `rules[]`；严格类型/作用域/参数 Schema；只做断言，不改写值 |
| `conflict_priority` | §14.4.3 新增 | 列缺失/重复/别名冲突的处理优先级 |
| `fallback` | §14.4.6 新增 | 解析失败回退动作与披露 |
| `profile_payload` | §14.4.4 新增 | snapshot 内保存完整 profile 本体，供指纹重算；不可只保留 profile_id/version |
| `content_fingerprint` | §14.4.4 新增 | 对完整 `profile_payload` 使用 canonical JSON v1 + SHA-256；创建/继承/导出前重算核验 |

#### 14.4.9 模板改动清单（按波次分工，消除交付顺序冲突）

**波次 1（设计轨）产出——唯一来源契约的设计规格（仅写入本 SDD，不写仓库）**：

| 文件 | 改动 |
|---|---|
| `references/template-contract.md`（**波次 4 在既有评审修复分支上创建；内容在波次 1/2 已由本 SDD 定稿且通过波次 3**） | 完整 Schema（含 `template_schema_version`，§14.4.8）、语义 key 词表（§14.4.5）、内置 default profile 定义（§14.4.1/§14.4.2）、冲突优先级（§14.4.3）、版本兼容（§14.4.4）、回退（§14.4.6）。**此文件是实施后的模板契约唯一权威文件；其全部内容须先在本 SDD 的波次 1/2 设计与规则评审中达到满分，波次 4 仅按已批准规格落地，不得自行扩展设计** |

**波次 4（实现层）产出——先落地 `template-contract.md`，再按该契约创建脚本**：

| 文件 | 改动 |
|---|---|
| `scripts/template_profile.py`（新增） | profile解析/schema校验/词表校验/内置默认生成/版本指纹 |
| `scripts/template_adapter.py`（新增） | 客户模板→profile：表头提取、别名映射、冲突优先级、差异报告、回退动作 |
| `scripts/build_testcase_workbook.py`（改造） | 默认九列上移为内置 profile；IR + profile 驱动渲染；实现 §14.4.2 行映射断言 |
| `scripts/design_validation.py`/`validation_contract.py`/`proofread.py`（改造） | 列位置→语义 key；按 profile 断言；默认 profile 判定与现状一致（零回归判据 #12） |
| `scripts/intake_contract.py` | `template` 字段 + `template_profile` 快照校验（兼容旧报告） |
| `evals/scenarios.json` | EVAL-35 增 §14.4.7 十二项零回归判据，并覆盖 template_snapshot 生成/继承/确认变更/缺失阻断与 revision/compression/export_only profile 连续性 |

---

### 14.5 其他 P1/P2 问题落实

| 编号 | 评审要求 | 落实（可判定定义） | 载体 |
|---|---|---|---|
| DF-1 | confidence 可判定条件与正反例 | 取值 high/medium/low：**high**=四维均有来源证据且无 UNKNOWN/CONFLICT；**medium**=核心证据齐但含少量范围级待确认；**low**=关键维度缺失/冲突。正例：规则明确、来源完整→high；反例：关键规则冲突→low | decision-routing §2 + 判定表 |
| DF-2 | risk=unknown 判定与处置 | 触发：风险信号存在但后果/可恢复性无法从来源确认。**设计类任务**不得判 none，按 `risk_enhanced` 对可识别范围保守强化并列待核实；**需求侧分析类任务**只记录 `risk=unknown`、风险信号和待确认事项，强制 `risk_overlay=none`、`risk_scopes=[]`，不执行设计强化。正例：设计任务中支付失败后果未写明→unknown+强化；需求质量分析中同一信号→unknown+报告、不启用 overlay | §3/§9.4 + §14.1.4 + risk_overlay 规则 |
| DF-4 | 需求侧只读禁写集合 | **允许写**：单任务 `work/requirement_quality_report.json` / `work/requirement_review.json`、`work/intake_report.json`（routing/intent）、按需 Markdown 报告；复合时另允许将报告封存到 `work/artifacts/<routing.run_id>/` 并登记 `progress.json.artifacts`；**禁止写**：`work/cases.json`、`outputs/*.xlsx`、`progress.json` 状态字段、任何设计检查点、在线表格 | §5.6 + EVAL-32/33 关键失败断言 |
| P2-版本 | 版本元数据统一 | 版本头统一为 v1.10；变更记录保留 v1.1～v1.9 历史条目并追加 v1.10，历史版本仅作为变更记录，不作为当前版本标记 | 文档头 |
| P2-分支 | 分支隔离与准入顺序 | v1.11 明确：main CI 全绿后先建隔离评审修复分支；双轨 10/10 后才允许功能实现；最终通过 PR 合入，main 不直接提交 | 文档头 + §13.4 + §14.6 |
| P2-EVAL | EVAL-32～35 场景契约落地 | 输入/预期/禁止行为/关键失败四项齐备，见 §14.5.1 | evals/scenarios.json |
| P2-CAP-06 | 映射表与唯一来源责任 | 映射表由 `template-contract`/`decision-routing`/`intake_contract` 的权威定义**单向生成**，人工只维护唯一来源；`validate_skill.py` 校验一致性；责任见 §14.5.2 | CAP-06/G2 + validate_skill.py |

#### 14.5.1 EVAL-32～35 场景契约（输入 / 预期 / 禁止行为 / 关键失败）

| EVAL | 输入 | 预期路由与输出 | 禁止行为（关键失败） |
|---|---|---|---|
| 32 需求质量分析 | "评估这份需求能不能测/质量如何" + 需求文档 | `requirement_quality_analysis` 单任务；`0→7`；质量报告（分档+四维+阻断范围+open_questions+可行性） | 生成 `cases.json` / 导出 Excel / 进入设计阶段 → 关键失败 |
| 33 需求文档评审 | "从测试角度评审这份需求文档" + 需求文档 | `requirement_review` 单任务；`0→3R→7`；编号评审意见清单 | 改写需求 / 生成用例 / 导出 Excel → 关键失败 |
| 34 意图消歧 | 模糊/冲突指令（如"看看这需求，顺便出用例"但材料缺失） | 双信号判定；冲突先确认一次；不默认 new_design；确认后写 `intent.disambiguation` | 材料缺失仍默认 new_design / 未确认即设计 → 关键失败 |
| 35 客户定制模板 | 新设计模板选择 + 别名/缺列/重复列变体；既有客户模板基线执行 revision/compression/export_only；legacy baseline 缺少 template_snapshot | 按 profile 解析渲染并披露差异；revision/compression/export_only 继承同一 profile；revision 仅经确认可换；缺失快照只在确认等同 builtin 时推断；内置默认在基准 cases 上零回归（§14.4.7 全 12 项） | 静默漏步骤/预期 / 关键列缺失仍交付 / revision/compression/export_only 静默换模板 / 不兼容快照静默 fallback / 默认零回归任一不符 → 关键失败 |

#### 14.5.2 CAP-06 映射表生成与责任（分支前规格 / 实现后证据）

- **唯一来源（规格）**：任务/路由规则→`decision-routing.md`（契约字段与校验实现分别引用，不重复定义）；模板规则→`template-contract.md`；字段/编号→`field-spec.md`；执行/门禁→`agent-execution-contract.md`+`quality-gates.md`。每条规则必须声明唯一 `authority_id` 与唯一权威文件/锚点，其余位置只能引用。
- **映射表 Schema（规格）**：每条映射记录必须包含 `rule_id`、`authority_id`、`authority_ref`、`spec_refs[]`、`implementation_refs[]`、`test_refs[]`、`eval_refs[]`、`status`；各 `*_refs` 为仓库相对路径 + 稳定锚点，不允许仅用自由文本文件名。`rule_id` 在 manifest 内唯一；`authority_id` 在权威来源文档中作为标记唯一，但允许多个 rule_id 引用同一 authority_id；引用目标必须存在；`status` 仅 `specified` / `implemented` / `tested` / `evaluated`，不得因缺少下游证据而伪标更高状态。
- **权威锚点标记语法（规格）**：Markdown 权威段落前一行必须出现 `<!-- authority_id: <UPPER_SNAKE_ID> -->`；具体规则定义前一行必须出现 `<!-- rule_id: <UPPER_SNAKE_ID> -->`。ID 正则分别为 `^[A-Z][A-Z0-9_]{2,63}$` 与 `^[A-Z][A-Z0-9_]{2,63}$`，全仓库唯一；一个规则只能有一个 authority_id。引用统一写为 `<repo-relative-path>#<ID>`，路径使用 `/`、不得含绝对路径或 `..`；解析器只按显式标记定位，不按自然语言相似度猜测。
- **manifest 根结构（规格）**：输出 JSON 固定为 `{"schema_version":1,"rules":[...]}`；`rules[]` 每项严格含上表八个字段。`spec_refs[]` 至少 1 项；实现/测试/EVAL 引用数组允许为空；所有数组按 `<path>#<ID>` 字典序排序且无重复；`rules[]` 按 `rule_id` 字典序排序。`status` 由证据推导，不由作者手工输入：只有 spec_refs 时为 `specified`；具备有效 implementation_refs 时可升为 `implemented`；具备有效 test_refs 且实现引用有效时可升为 `tested`；具备有效 eval_refs 且测试引用有效时可升为 `evaluated`。任何缺失/失效下游引用均不得保留更高状态。
**映射 Manifest 机器可读 JSON Schema（Draft 2020-12）**：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:qaflow:capability-rule-map:1",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version", "rules"],
  "properties": {
    "schema_version": {"const": 1},
    "rules": {"type": "array", "items": {"$ref": "#/$defs/rule"}}
  },
  "$defs": {
    "ref": {"type": "string", "pattern": "^[A-Za-z0-9._/-]+#[A-Z][A-Z0-9_]{2,63}$"},
    "ref_array": {"type": "array", "uniqueItems": true, "items": {"$ref": "#/$defs/ref"}},
    "rule": {
      "type": "object",
      "additionalProperties": false,
      "required": ["rule_id", "authority_id", "authority_ref", "spec_refs", "implementation_refs", "test_refs", "eval_refs", "status"],
      "properties": {
        "rule_id": {"type": "string", "pattern": "^[A-Z][A-Z0-9_]{2,63}$"},
        "authority_id": {"type": "string", "pattern": "^[A-Z][A-Z0-9_]{2,63}$"},
        "authority_ref": {"$ref": "#/$defs/ref"},
        "spec_refs": {"$ref": "#/$defs/ref_array", "minItems": 1},
        "implementation_refs": {"$ref": "#/$defs/ref_array"},
        "test_refs": {"$ref": "#/$defs/ref_array"},
        "eval_refs": {"$ref": "#/$defs/ref_array"},
        "status": {"enum": ["specified", "implemented", "tested", "evaluated"]}
      }
    }
  }
}
```

**Manifest 语义校验补充（JSON Schema 之外的强制断言）**：`rules[].rule_id` 不重复；`authority_ref` 的 fragment 必须等于同条记录的 `authority_id`；所有 ref 的路径必须是仓库内相对路径，拒绝以 `/` 开头、包含 `..` 路径段或解析后逃逸仓库根目录；所有 ref fragment 必须命中唯一标记；`rules[]` 与 ref 数组按字典序输出。正例：一个 `specified` 规则具有有效 `authority_ref` 与至少一个有效 `spec_ref`，其余三类 refs 为空。负例：重复 `rule_id`、`authority_ref` 与 `authority_id` 不一致、`../` 越界路径、断链锚点、`status=tested` 但 `test_refs=[]`、`status=evaluated` 但 `eval_refs=[]` 均必须失败。

- **确定性生成算法（规格）**：从唯一来源文档中读取显式 `authority_id` / `rule_id` 标记；按 `rule_id` 字典序生成映射记录；对每个锚点解析本地路径和标题 ID；缺少唯一权威来源、重复 ID、断链或缺少必需层级时输出错误，不猜测、不从自然语言相似度推断。状态判定：`specified`=权威来源与规格引用齐全；`implemented`=另有实现引用且目标存在；`tested`=另有回归测试引用且测试登记有效；`evaluated`=另有 EVAL 引用且场景登记有效。状态只能随证据单调升级，不允许手工声明高于已具备证据的状态。分支前只要求本算法、输入标记语法、输出 Schema、正反例及状态转换规则完整可评审，不要求生成脚本或生成文件已存在。
- **实现后生成与校验（波次 4/5）**：映射表由脚本按上述算法从权威来源生成；`validate_skill.py` 或独立 validator 检查每条规则五层覆盖、唯一来源、引用存在、状态不越级，并接入 CI。生成文件不得手工维护；修改规则先改权威来源再重新生成。缺项、断链、重复 authority 或无测试/EVAL 的规则按定义的状态/门禁报错。
- **RU3 分层判定**：分支前 RU3 只按唯一来源、manifest Schema、锚点语法、确定性生成算法与验收向量评分；实现后 RU3 执行证据要求生成物与 CI 全绿。不得把实现后产物反向作为分支前 10 分评分的必要条件，也不得把规格评分 2 分写成映射脚本已实现。

---

### 14.6 达标自查表（对照评审 5 项达标标准 + 双轨 10 分）

| 评审达标标准 | 本版落实 | 自查 |
|---|---|---|
| ① 路由与复合任务契约完整，新旧组合均有规则 | §14.1.1 既有契约事实 + §14.1.3 唯一组合语法 + 程序生成合法序列全集 + 非法序列断言 + §14.1.4 精确集合 + §14.1.5 SC-21 样例 | 待独立复核 |
| ② 单任务、复合任务及阶段执行契约自洽 | §14.2.2 二元结构（单任务禁 `stage_execution`、复合必填）+ §14.2.3/§14.2.4 样例与脚本清单 | 待独立复核 |
| ③ 跨任务产物传递、消费、失效、恢复闭环 | §14.3.2 六要素/规则指纹/全部边目录 + §14.3.3 run_id 隔离的稳定键与不可变快照 + §14.3.4 复用矩阵 + §14.3.5 缺失/失效策略 + §14.3.6 验收 | 待独立复核 |
| ④ Template Profile 足以指导开发 + 默认零回归验证 | §14.4.1 确定性 IR 映射求值 + §14.4.2 行映射 + §14.4.3 冲突优先级 + §14.4.4 版本兼容 + §14.4.6 回退 + §14.4.7 十二项零回归判据 + §14.4.8 最终 Schema | 待独立复核 |
| ⑤ 规则边界与定义不明项有可执行判定与证据 | §14.5 confidence/risk=unknown 正反例（区分分析类与设计类） + DF-4 禁写集合 + §14.5.1 EVAL 契约 + §14.5.2 映射表责任；§13.10 BD/DF 系列承载 | 待独立复核 |

**双轨评分状态（作者不得自评为满分）**：

| 轨道 | 相关判据 | 本版状态 |
|---|---|---|
| 设计轨 | D1～D5 的定义与验收依据已列出；是否逐项达标须由独立评审确认 | **待评审，不预填分数** |
| 规则轨 | RU1～RU5 的定义与验收依据已列出；脚本实现与文档一致性须由独立评审确认 | **待评审，不预填分数** |

> **评审分支与功能实现门槛（v1.11）**：最新 `main` 基线 CI 全绿后，可先创建隔离评审修复分支，并在该分支修订设计/规则规格；分支创建不等于功能实现获准。设计轨与规则轨仍必须分别达到 10/10，才可按 §13.4 波次 4～6 开始实现与验收。若独立评审复核仍有不达标项，继续在该分支修订对应规格并重验；`main` 始终不修改、不合并。实践轨（CAP-01～04 等）不评分、仅留证。

### 14.7 第二轮评审（8.5/10）五项修订对照

第二轮独立评审针对 v1.6 指出五项修订。本节保留 v1.7 对应的历史记录：

| # | 第二轮评审指出的问题 | v1.7 修订 | 位置 |
|---|---|---|---|
| 1 | `requirement_quality_analysis` 的 `semantic_review` 三处定义矛盾 | 统一为质量分析 `skipped`、需求评审 `standard`，并规定 execution_plan 必须与 required/skipped 集合一致 | §14.1.4、§14.2.3 |
| 2 | `artifacts_passing` 字段路径冲突，SC-21 缺六要素 | 统一 routing 根节点为唯一字段路径，补齐产物版本、来源身份、指纹、需求版本、失效条件与消费前验证 | §14.1.5、§14.3.2 |
| 3 | Template Profile 无法表达多来源与行条件值，step/content 词表冲突 | 引入 `sources[]` 与 `value_by_row_scope`，明确 `content` 是步骤/前置条件唯一列级 key | §14.4.1、§14.4.5 |
| 4 | 合法组合未完整定义 | v1.7 以形式化语法和手工序列表定义组合，但第三轮评审发现二者仍不一致；该问题由 v1.8 继续修订 | §14.1.3 |
| 5 | 评分表、波次安排及前文旧口径不一致 | 同步 §13.4/§13.5/§13.6 与 §5.7 等；波次 1 定稿模板契约、波次 4 实现 | §13.4～§13.6、§5.7、§14.4.9 |

### 14.8 第三轮评审问题与版本修订对照

第三轮评审结论为 8.5/10、暂未达标。本版针对其指出的问题作如下修订：

| # | 第三轮评审指出的问题 | v1.8 修订 | 位置 |
|---|---|---|---|
| 1 | 合法序列语法与 27 条手工白名单不一致，且旧规则之间存在组合歧义 | 取消手工固定数量白名单；以唯一组合语法为权威，明确顺序映射、正向生成与负向反例；§14.1.1 区分当前基线事实与目标契约 | §14.1.1、§14.1.3 |
| 2 | `semantic_review` 在分析类总表中仍写统一 `standard` | 按子类型展示 `requirement_quality_analysis=skipped`、`requirement_review=standard` | §14.1.2、§14.1.4 |
| 3 | `artifacts_passing[]` 无法明确定位消费目标 | 新增 `to_task`、`to_stage`，并区分 task_type 与任务实例 ID；补充生产者/消费者阶段有效性校验 | §14.1.5、§14.3.2 |
| 4 | Template Profile 条件常量、空值和 join 执行顺序不明确 | 定义映射求值顺序、row_scope 冲突规则、`on_empty`、join 语义；补齐默认九列各行作用域的空值映射 | §14.4.1、§14.4.2 |
| 5 | 版本残留、Schema 版本缺失、risk=unknown 规则适用范围不清、零回归字节比较过严 | 当前版本升为 v1.8；区分 `template_schema_version` 与 Profile `version`；区分分析类风险报告与设计类风险强化；采用规范化结构比较为必需门禁，字节比较作为确定性生成器的附加门禁 | §6.3、§14.4.7、§14.4.8、§14.5 |

**v1.8 状态说明**：v1.8 完成了文档层面的第三轮针对性修订，但组合生成器、Profile 解析/渲染实现、产物边校验及回归测试尚未在仓库中实施。

**v1.9 第四轮问题修订对照**：

| # | v1.8 评审问题 | v1.9 修订 | 位置 |
|---|---|---|---|
| 1 | 组合语法将 `new_design → compression → export_only`、`review → compression → export_only` 纳入合法集，超出当前基线契约 | 恢复当前基线精确事实与既有复合序列；目标语法拆分 `new_design` / `revision` 后继规则，禁止上述两种未经论证的行为扩张 | §14.1.1、§14.1.3 |
| 2 | `artifacts_passing[]` 表格示例将 `requirement_review` 的 `from_stage` 写为 `requirement_perception`，与 JSON / SC-21 不一致 | 统一为 `semantic_review`，并说明该产物的生产阶段职责 | §14.3.2 |
| 3 | §14.1.1 的真实基线契约事实被概括化，缺少可核验锚点 | 恢复 `ROUTING_TASKS`、`DESIGN_TASKS`、`order`、review 后继、new_design 精确组合、主任务优先级及既有合法序列 | §14.1.1 |

**v1.9 状态说明**：v1.9 仅完成上述文档修订。目标语法生成器、Profile 解析/渲染实现、产物边校验及回归测试尚未在仓库中实施。本节不代表实现已通过，也不代表设计轨/规则轨已获得 10/10；须经下一轮独立评审后再决定是否进入实施。

---

### 14.9 第五轮修订（v1.10）对照与当前准入状态

| # | 收敛项 | v1.10 修订内容 | 位置 / 验证方式 |
|---|---|---|---|
| 1 | 组合语法与主任务契约 | 显式产生式；`A` 展开；主任务映射断言；近似非法序列反向断言；`export_only` 基线前置校验 | §14.1.3；程序枚举自检 |
| 2 | 实施门槛顺序（v1.10 历史口径） | 设计/规则定稿后先独立双轨 10/10，再创建分支；该口径由 v1.11 调整为先建隔离评审修复分支、双轨满分后才允许功能实现 | §13.4、§13.8、§14.6 |
| 3 | 产物传递闭环 | 区分 `progress.task_id` / `routing.run_id`；补齐 `producer_run_id`、三类 `source_kind`、`source_edge_ref` 递归校验与 DAG 无环；扩展完整规则清单、路径安全和原子登记 | §14.3.2～§14.3.6；样例边、递归引用与规则清单核对 |
| 4 | 导出与模板继承 | 明确 `export_only` 基线来源；新增不可变 `template_snapshot`；legacy default bootstrap；revision/compression/export_only 继承规则与缺失/不兼容阻断 | §14.1.3、§6.6、§14.4.4/6/8/9 |
| 5 | 交叉章节一致性 | 修正 SC-21 复合任务归类、风险适用范围、需求侧只读范围、语义 key、Profile 行映射与冲突优先级 | §5.7、§6.2/6.6、§12.2/12.3、§14.1.4、§14.4/14.5 |
| 6 | 基线事实复核（v1.10 历史记录） | `main` HEAD 为 `48e8c21dfa9abea246babb2e51fdc5eaf922731f`；当时 run #404 有 1 个 macOS/Python 3.13 job 被取消，后于 v1.11 复跑并全绿 | §2 文档头、§13.4 波次 0 |

**v1.10 历史状态说明**：文档已完成第五轮收敛与内部一致性自检；但当时 RU2/RU3 的分支前判据引用了波次 4/5 才会产生的可执行证据，且 3R、`semantic_review`、`row_rules` 与 `content_fingerprint` 定义仍有缺口。以上问题由 v1.11 定向修订，不将 v1.10 的内部自检描述视为实现证据。

**v1.11 当前状态说明（实施中）**：SDD v1.11 已纳入 `review/v1.10-binary-gate-fixes` 分支；用户于 2026-12-11 明确授权豁免双轨 10/10 的实现启动门槛，授权记录见 §14.11 与仓库 `IMPLEMENTATION-EXCEPTION.md`。当前已落地意图路由、产物传递契约、客户模板适配、默认与客户模板 Profile 驱动渲染、模板快照继承与失效校验、本地/在线导出一致性、模板选择与字段映射报告、Profile canonical JSON 校验，以及 CAP-06 七条规则的依赖映射生成和 CI 检查。最新验证为 Run #48746441852，7/7 jobs 成功。CAP-06 全部规则覆盖仍需扩展；EVAL-32～35 已有场景定义和契约回归，但尚无真实 Agent 运行记录，`eval_runner.py` 只验证评估者提交的证据，不代表模型已被执行。双轨评分仍待独立评审，不得写成 10/10；`main` 保持只读且未合并。


## 15. 附录：证据索引
| ------------------------------------------------------------------ | -------------------------------------------- |
|  |  |
| --- | --- |
| `README.md`                                                        | 宿主声明、能力边界、使用说明现状                             |
| `SKILL.md`                                                         | frontmatter 元数据、宿主索引、执行规则、任务识别入口、交付底线（九列硬编码） |
| `CAPABILITY-ASSESSMENT.md`                                         | 能力等级、CAP-01～11 问题与验收标准、基线、全量评测触发条件           |
| `evals/README.md`                                                  | EVAL-01～31 协议、发布门槛、宿主冒烟清单                    |
| `references/decision-routing.md`                                   | task_type 六类、识别顺序、四维评估、复合序列 §9、对话框摘要 §5.1    |
| `references/codex-workflow.md`                                     | 阶段 0–7 定义、8 种请求路由表、评审/修订分支                   |
| `references/requirement-intake-and-testability.md`                 | 来源/准入/可测试性，需求侧任务的唯一依据                        |
| `references/field-spec.md`                                         | 默认九列布局 §1、字段/编号/粒度规则、用户模板支持范围 §9（模板耦合证据）     |
| `templates/default-case-layout.md`、`default-testcase-template.csv` | 默认九列布局规范与样例（内置 profile 基准）                   |
| `scripts/build_testcase_workbook.py`、`scripts/xlsx_writer.py`      | 默认布局生成脚本（耦合点）与通用 payload 写入底座（解耦基础）          |
| `references/codex-runtime.md`、`references/claude-code-runtime.md`  | 宿主适配文档模板与差异对照                                |
| `scripts/` 目录清单                                                    | 生成/校验/评测/迁移/自测脚本构成                           |

> 维护原则：本 SDD 只维护当前有效方案，按「变更影响范围」更新对应章节；完成项标注证据后移出待办，不退化成流水账。


### 14.10 v1.11 独立二元复核未通过项修订记录

| # | v1.10 未通过项 | v1.11 修订 | 复核位置 |
|---|---|---|---|
| 1 | RU2 在分支前评分中要求波次 4 的 `selftest_intake.py` 生成器和穷举执行证据，形成循环依赖 | 拆分分支前规格完整性评分与波次 4 实现后执行证据；前置评分要求形式化语法、确定性生成算法、完整正反例向量，不要求脚本已实现 | §13.6 RU2、§14.3.6 |
| 2 | RU3 在分支前评分中要求波次 5 的映射生成文件、脚本和 CI，形成循环依赖 | 拆分唯一来源/manifest/锚点/生成算法规格与波次 4/5 实现后生成/CI 证据 | §13.6 RU3、§14.5.2 |
| 3 | 工作流 `3R` 与契约 `semantic_review` 没有正式映射，需求评审阶段无法无歧义落入阶段集合 | 明确 `3R` 是工作流展示宏阶段，唯一映射到契约阶段键 `semantic_review`；禁止将 `3R` 写入契约枚举/集合/产物边 | §5.5、§14.1.4 |
| 4 | `row_rules` 仅有行为描述；`content_fingerprint` 缺少规范化算法、哈希输入范围和失效判据 | 新增严格机器可读 `row_rules` Schema、类型/作用域/参数/失败策略；指纹采用项目定义的 canonical JSON v1 + SHA-256，对完整 `profile_payload` 计算并定义不可变快照、重算与版本失效规则 | §14.4.2、§14.4.4、§14.4.8 |

**复核纪律**：本节记录的是设计规格修订，不代表波次 4/5 的生成器、映射校验器或运行测试已经实现/通过。上述实现后证据必须在功能实现获准后生成，并单独报告结果。

### 14.11 用户授权的实施门槛豁免记录（2026-12-11）

**授权事实**：用户明确确认豁免 §13.4、§13.6、§14.6 所述“设计轨与规则轨均达到 10/10 后方可开始功能实现”的前置门槛，并授权直接在 `review/v1.10-binary-gate-fixes` 分支实施本 SDD。

**适用范围**：仅适用于本次目标分支上的波次 4～6 实施工作；不改变双轨评分标准本身，不得将未完成的独立评分标记为 10/10，也不得将用户授权描述为独立评审通过。

**执行约束**：
1. 实施前仍须核对目标分支基线与工作区状态；本次分支起点为 `48e8c21dfa9abea246babb2e51fdc5eaf922731f`。
2. 所有代码、规范、评测与实施证据只提交到 `review/v1.10-binary-gate-fixes`；`main` 保持只读，不直接提交、不合并。
3. 波次 4/5 的实现后证据门禁仍然有效：契约自测、模板默认零回归、EVAL-32～35、规则映射生成/校验及 CI 必须如实报告；失败项不得标记通过。
4. 若实现暴露 SDD 规格缺陷，暂停受影响实现，先修订 SDD 并记录变更，再继续；不得用门槛豁免免除正确性、安全性或回归测试。

**门槛关系**：本节是针对本次实施授权的明确例外记录，仅覆盖功能实现启动前的双轨评分门槛；SDD 中其他设计约束、实现要求、验收条件与诚实性要求继续有效。

### 14.12 意图识别契约的实现级 Schema 补充

为落实 §5.2/§5.7 的双信号意图识别，并保持旧报告兼容，新增可选 `intent` 对象。其字段为 `instruction_signals`（非空字符串数组）、`material_type`（非空字符串，推荐值 `requirement_document` / `existing_cases` / `mixed` / `none` / `unknown) 与可选 `disambiguation`。后者结构为 `required: boolean`、`status: not_required|pending|confirmed`；当 `required=true` 时必须有 `reason` 和唯一 `question`，当 `status=confirmed` 时还必须有 `user_confirmation`。待确认状态不得同时存在 routing；可输出 `decision=BLOCKED` 和问题。旧报告缺少 `intent` 时继续按旧契约校验。此 Schema 是对 v1.11 原“字段定义”未细化部分的实施补充，不改变双信号判定原则。
