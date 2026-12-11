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