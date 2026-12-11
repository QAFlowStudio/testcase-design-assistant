<div align="center">

# Testcase Design Assistant

### Turn product requirements into reviewable, traceable test cases.

**面向 Codex 与 Claude Code 的智能测试设计 Skill**

从需求理解、测试分析到功能 / E2E 用例设计与质量校验，最终交付可审核的 Excel 测试用例。

<p>
  <a href="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml"><img src="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml/badge.svg?branch=main" alt="Main branch CI"></a>
  <img src="https://img.shields.io/badge/Skill-v3.10.0-2563EB" alt="Skill version 3.10.0">
  <img src="https://img.shields.io/badge/Agent-Codex%20%7C%20Claude%20Code-475569" alt="Codex and Claude Code">
  <img src="https://img.shields.io/badge/Output-Excel-217346" alt="Excel output">
  <img src="https://img.shields.io/badge/License-Custom%20Terms-64748B" alt="Custom license terms">
</p>

[核心能力](#核心能力) · [工作流程](#工作流程) · [快速开始](#快速开始) · [示例任务](#示例任务) · [文档导航](#文档导航)

</div>

---

## 这是什么

**Testcase Design Assistant** 是一个由 AI Agent 调用的测试设计 Skill。它把需求材料转化为结构化的需求与测试要点（REQ / TMP），进一步设计功能测试和跨模块 E2E 场景，并通过覆盖、追溯、语义及结构检查后交付 Excel。

它不只是“根据需求写几条用例”，而是围绕一条可检查的设计链路工作：

**需求依据 → REQ → TMP → 测试用例 → 步骤与预期结果 → 质量校验 → Excel**

适用于测试工程师、测试负责人，以及希望将需求分析和测试设计流程交给 AI Agent 协作完成的研发团队。

## 核心能力

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🧭 需求理解与准入</h3>
      检查来源、版本和范围，识别业务对象、角色、流程、规则、状态及依赖；判断可测试性，区分明确内容与待确认事项。
    </td>
    <td width="50%" valign="top">
      <h3>⚙️ 自适应分析深度</h3>
      根据任务类型、规模、复杂度、输入质量和风险选择 FAST / STANDARD / DEEP；必要时只对高风险范围强化分析。
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🧪 功能与 E2E 用例设计</h3>
      从 REQ / TMP 推导验证场景，覆盖正常、异常、边界及跨模块业务链路，保持步骤与预期结果可执行、可判定。
    </td>
    <td valign="top">
      <h3>🔗 覆盖与追溯</h3>
      检查 REQ → TMP → 用例 → 步骤证据的承接关系，定位遗漏、弱覆盖和无依据的预期结果。
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🛡️ 局部阻断与增量修订</h3>
      疑点只冻结直接受影响范围；独立范围继续推进。通过稳定用例身份识别变更影响，避免无关用例重复设计。
    </td>
    <td valign="top">
      <h3>📊 质量校验与 Excel 交付</h3>
      结合脚本结构校验与 Agent 语义核对，默认交付单 Sheet「测试用例」工作簿，并说明未决事项和实际校验结果。
    </td>
  </tr>
</table>

### 支持的任务

- **新建用例**：从需求开始完成分析、设计、校验与 Excel 交付。
- **需求变更**：识别受影响范围，增量修订已有用例。
- **用例评审**：检查遗漏、不合理设计和质量问题。
- **补漏与压量**：补齐覆盖缺口、识别重复场景，在不损失有效覆盖的前提下精简。
- **测试要点梳理**：只输出 REQ / TMP，不生成用例。
- **覆盖检查与重新导出**：检查现有设计，或校验后重新生成 Excel。
- **需求质量分析 / 需求文档评审**：只读分析需求质量、可测试性与文档问题，不进入用例设计。

## 工作流程

流程按任务类型选择执行阶段，不要求每次都完整运行所有步骤。遇到局部疑点时，保留可独立推进的工作；发现新风险或依赖时，再对受影响范围动态升级。

<p align="center">
  <img src="assets/workflow-overview.svg" width="85%" alt="需求准入、自适应测试设计、质量校验与 Excel 交付流程">
</p>

**关键机制**

- **先准入，再设计**：识别需求来源、版本、范围和可测试性，形成明确的准入结论。
- **按任务路由**：新建、修订、评审、补漏、TMP 梳理和只读需求分析进入各自路径。
- **局部阻断，持续推进**：未知或冲突内容不猜测，只暂缓直接依赖该信息的测试目标。
- **变更有基线**：增量修订基于原始设计基线和稳定 `case_uid`，同步更新受影响用例及追溯引用。
- **校验结果可信**：设计内容变化后，旧校验结果失效；受影响范围必须重新验证。

## 快速开始

本项目以 Agent Skill 形式运行。安装整个仓库目录，保持 `SKILL.md` 与 `references/`、`scripts/`、`templates/`、`examples/` 的相对结构。

### Claude Code

**个人安装（macOS / Linux）**

```bash
git clone https://github.com/QAFlowStudio/testcase-design-assistant.git \
  ~/.claude/skills/testcase-design-assistant
```

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force "$HOME/.claude/skills" | Out-Null
git clone https://github.com/QAFlowStudio/testcase-design-assistant.git `
  "$HOME/.claude/skills/testcase-design-assistant"
```

安装后可在 Claude Code 中输入 `/testcase-design-assistant` 显式调用，也可以直接描述测试设计任务。项目级安装方式及运行要求见 [Claude Code 运行说明](references/claude-code-runtime.md)。

### Codex

将仓库克隆到 Codex Skill 目录：

```bash
git clone https://github.com/QAFlowStudio/testcase-design-assistant.git \
  ~/.codex/skills/testcase-design-assistant
```

Windows 可将仓库放入 `%USERPROFILE%\.codex\skills\testcase-design-assistant`；如设置了 `CODEX_HOME`，则使用该目录下的 `skills/`。安装后在 Codex 中描述任务，或按宿主支持的 Skill 调用方式调用。

> **运行要求：** Python 3.10+。工作簿生成与自测脚本使用 Python 标准库。文件读取、终端执行和外部工具访问仍受 Agent 宿主版本、会话权限及运行环境限制。详见 [Codex 运行说明](references/codex-runtime.md)。

## 示例任务

安装后，把需求文档或现有用例提供给 Agent，直接描述目标即可。

| 目标 | 可以这样说 |
|---|---|
| 新建测试用例 | 根据这份需求设计功能和 E2E 测试用例，并输出 Excel。 |
| 先梳理测试要点 | 分析需求，输出 REQ / TMP，不生成测试用例。 |
| 评审现有用例 | 评审这份用例，找出遗漏、不合理场景和需要修改的内容。 |
| 处理需求变更 | 根据本次变更，只修订受影响的测试用例，保留无关用例。 |
| 补漏与压量 | 检查需求覆盖，补齐遗漏，并在不损失覆盖的前提下精简重复用例。 |
| 评估需求质量 | 评估需求的完整性、清晰度和可测试性，输出问题与影响，不生成用例。 |
| 评审需求文档 | 从测试角度评审需求文档，列出问题、风险和修改建议。 |
| 使用客户模板 | 按我提供的模板表头或模板文件生成 Excel，并说明无法映射的字段。 |

## 交付结果

默认交付 **一个 Excel 文件、一个「测试用例」Sheet**。需求分析、TMP、疑点、覆盖矩阵和执行检查点保留在任务工作区，不额外塞进交付工作簿。

| 字段 | 用途 |
|---|---|
| 用例编号 / 用例标题 | 识别和描述测试场景 |
| 优先级 / 用例类型 | 标记执行优先级及功能、E2E 等分类 |
| 用例内容 | 前置条件与操作步骤 |
| 预期结果 | 与操作步骤对应、可判定的验证结果 |
| 执行结果 / 备注 | 留给后续测试执行与记录 |

支持内置默认模板和客户定制模板。模板映射受当前模板契约约束；复杂表头或无法映射的列会披露差异，不承诺无条件复刻任意 Excel 的样式和结构。

## 设计原则与能力边界

- **不编造需求**：缺失、冲突或未知的业务规则不会被擅自补全；待确认内容单独标记。
- **不因局部问题全局停工**：只冻结直接受影响的范围，其他独立范围继续推进。
- **不把关联当覆盖**：追溯关系需要有实际步骤和预期结果作为验证证据。
- **不把脚本通过当业务正确**：机器校验负责结构、字段和部分追溯；业务语义仍需结合原始需求核对。
- **不执行真实产品测试**：本项目负责测试分析与用例设计，不负责运行被测系统，也不生成或执行自动化测试脚本。
- **不擅自写入外部系统**：在线表格写入需要用户提供目标并具备相应连接器与授权；仅生成 JSON / TSV 不代表已经写入在线表格。

能力成熟度、当前评估范围及改进项见 [能力自测与成熟度评估](CAPABILITY-ASSESSMENT.md)。仓库 CI 通过不等同于所有 Agent 宿主中的真实行为均已完成验证；Claude Code 的安装发现与端到端行为仍需在目标环境验收。

## 文档导航

| 想了解 | 文档 |
|---|---|
| 自适应路由与设计深度 | [决策路由](references/decision-routing.md) · [设计深度](references/design-depth.md) |
| 需求准入、可测试性与局部阻断 | [需求准入与可测试性](references/requirement-intake-and-testability.md) |
| 用例设计方法、粒度与表达 | [设计规范](references/design-standard.md) · [写作规则](references/writing-rules.md) |
| 覆盖证据与追溯 | [覆盖核对](references/coverage-checks.md) · [字段规范](references/field-spec.md) |
| 增量修订、恢复与执行可靠性 | [执行可靠性契约](references/agent-execution-contract.md) · [自动交付规则](references/autonomous-delivery.md) |
| 质量门禁与阻断级别 | [统一质量门禁](references/quality-gates.md) |
| Excel、JSON 与模板 | [输出格式](references/output-formats.md) · [模板契约](references/template-contract.md) |
| Codex / Claude Code 配置 | [Codex](references/codex-runtime.md) · [Claude Code](references/claude-code-runtime.md) |
| 能力评估与 Agent 行为评测 | [能力自测](CAPABILITY-ASSESSMENT.md) · [评测协议](evals/README.md) |
| 版本变更与贡献 | [CHANGELOG](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) |

## 商业使用与许可

> **重要：本仓库不是采用标准开源许可证的项目。** GitHub 公开可见不代表获得免费商业使用、企业内部使用、转售或再分发权。商业或企业内部使用本 Skill 前，须先取得权利人的有效授权。Skill 生成的测试用例和 Excel 交付物归使用方所有。请阅读完整的 [LICENSE.txt](LICENSE.txt)。

---

<div align="center">

**QAFlowStudio · Testcase Design Assistant**

从需求出发，让测试设计过程更清晰、可追溯、可验证。

</div>
