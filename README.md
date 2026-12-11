<div align="center">

  <h1>Testcase Design Assistant</h1>
  <h3>From Requirements to Quality Test Cases</h3>
  <p><strong>面向 AI Agent 的智能测试设计 Skill</strong></p>
  <p>把软件需求转化为可追溯、可审核的功能与 E2E 测试用例，并交付 Excel。</p>

  <p>
    <a href="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml"><img src="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml/badge.svg?branch=main" alt="Main branch CI"></a>
    <img src="https://img.shields.io/badge/Skill-v3.10.0-2563EB" alt="Skill version 3.10.0">
    <img src="https://img.shields.io/badge/Agent-Codex%20%7C%20Claude%20Code-475569" alt="Codex and Claude Code">
    <img src="https://img.shields.io/badge/Output-Excel-217346" alt="Excel output">
    <img src="https://img.shields.io/badge/License-Custom%20Terms-64748B" alt="Custom license terms">
  </p>
</div>

<p align="center">
  不只是生成用例：从<strong>需求理解 → 测试分析 → 用例设计 → 质量校验 → Excel 交付</strong>，形成完整的测试设计流程。
</p>

---

## 目录

- [能做什么](#能做什么)
- [能力全景](#能力全景)
- [核心特点](#核心特点)
- [工作流程](#工作流程)
- [输出是什么](#输出是什么)
- [怎么使用](#怎么使用)
- [能力边界](#能力边界)
- [商业使用与授权](#商业使用与授权)
- [了解更多](#了解更多)
- [许可](#许可)

## 能做什么

<table>
  <tr>
    <td width="50%">🔎 <strong>需求准入与分析</strong><br><sub>核对来源、版本、范围，识别业务对象、规则与依赖；支持独立需求质量分析和需求文档评审</sub></td>
    <td width="50%">☷ <strong>测试要点</strong><br><sub>先梳理 REQ / TMP，明确可判定的验证目标</sub></td>
  </tr>
  <tr>
    <td>🧪 <strong>用例设计</strong><br><sub>按适用范围设计功能、异常边界及跨模块 E2E 场景</sub></td>
    <td>⑂ <strong>覆盖追溯</strong><br><sub>核对 REQ → TMP → 用例及步骤证据，定位遗漏与待确认项</sub></td>
  </tr>
  <tr>
    <td>☑ <strong>用例维护</strong><br><sub>评审、修订、补漏、去重与压量</sub></td>
    <td>📊 <strong>Excel 交付</strong><br><sub>生成单 Sheet 测试用例，便于审核</sub></td>
  </tr>
</table>

## 能力全景

> 下列能力均已工程级落地（对应 [能力自测与成熟度评估](CAPABILITY-ASSESSMENT.md) 的 L3 工程侧）；真实 Agent 行为以评测记录为准，不宣称 L4/L5，也不以 CI 通过代替业务行为验证。

分组图例：🧭 路由与分析 · 🧩 设计与决策 · ✅ 覆盖与质量 · 🔁 增量与可靠性 · 📦 交付与扩展

| 能力 | 能力说明 | 参考文档（深入阅读） |
|---|---|---|
| 🧭 **八类任务路由** | 新建、需求变更、用例评审、补漏压量、仅梳理 TMP、仅导出、需求质量分析、需求文档评审，按任务类型进入对应路径 | [自适应决策规则](references/decision-routing.md) · [工作流](references/codex-workflow.md) |
| 🧭 **需求准入与来源判断** | 核对需求来源、版本、范围，判断业务可测试性与阻断范围 | [需求准入与可测试性](references/requirement-intake-and-testability.md) |
| 🧭 **需求感知与 REQ/TMP 建模** | 识别业务对象、规则与依赖，建立可判定的 REQ/TMP 验证目标 | [设计规范](references/design-standard.md) |
| 🧩 **复杂度与风险决策** | 按规模、复杂度、输入质量与风险选择 fast/standard/deep，高风险范围叠加风险强化 | [自适应决策规则](references/decision-routing.md) · [设计深度](references/design-depth.md) |
| 🧩 **局部阻断与独立范围继续** | 只冻结直接受影响范围，仍有独立范围时继续设计与交付 | [需求准入与可测试性](references/requirement-intake-and-testability.md) |
| 🧩 **功能与 E2E 用例设计** | 设计功能、异常边界及跨模块端到端场景 | [设计规范](references/design-standard.md) |
| ✅ **覆盖与追溯** | 核对 REQ→TMP→用例→步骤证据的承接，定位遗漏与待确认项 | [覆盖核对](references/coverage-checks.md) |
| ✅ **统一质量门禁** | ERROR / WARNING / ADVISORY / 范围阻断（SCOPE_BLOCKED）的统一处置规则 | [统一质量门禁](references/quality-gates.md) |
| 🔁 **稳定用例身份与增量修订** | 以不可变 case_uid 追踪用例，只修订受影响范围，保留无关用例编号 | [执行可靠性](references/agent-execution-contract.md) |
| 🔁 **进度恢复与幂等** | 检查点、故障恢复、重复执行幂等与文件保护 | [执行可靠性](references/agent-execution-contract.md) · [自动交付规则](references/autonomous-delivery.md) |
| 📦 **Excel 单 Sheet 交付** | 默认输出单 Sheet「测试用例」，字段与结构固定，便于审核 | [输出格式](references/output-formats.md) |
| 📦 **模板解耦与客户定制** | 内置默认模板与客户定制模板；默认零配置即等同现状，关键列缺失阻断并披露差异 | [模板契约](references/template-contract.md) |
| 📦 **跨任务产物传递** | 复合任务间产物版本、指纹、失效条件与消费前校验的闭包约束 | [执行可靠性](references/agent-execution-contract.md) · [成熟度评估](CAPABILITY-ASSESSMENT.md) |

## 核心特点

- 🎯 **自适应设计深度**：根据规模、复杂度、经业务边界校准的输入质量和风险选择 fast / standard / deep；高风险范围叠加风险强化，并在对话框固定展示任务路由与需求评估摘要。
- 🛡️ **局部阻断，持续推进**：缺失或冲突只冻结直接受影响范围；仍有独立范围时继续设计，不让局部问题拖停整体。
- 🔗 **步骤级覆盖追溯**：不只检查需求是否关联用例，还核对 TMP、实际步骤与预期结果是否形成有效承接。
- 🆔 **稳定身份与局部门禁**：增量修订以不可变 case_uid 追踪用例；ERROR、WARNING、ADVISORY 和范围阻断采用统一处置规则。
- 🚦 **多层质量门禁**：脚本校验结构、字段和追溯；Agent 结合原文核对业务语义、E2E 分类及覆盖有效性。
- ♻️ **动态升级，减少重复分析**：发现新风险或依赖时，重新评估并局部升级，只重算受影响范围，复用已验证结果。
- 🧩 **模板解耦与客户定制**：支持内置默认模板与客户定制模板，默认零配置即等同现状；关键列缺失会阻断交付并披露差异。

## 工作流程

从需求输入到用例交付，按任务类型和需求风险动态选择执行路径，不要求每次都完整执行所有阶段。

### 主流程

<table>
  <tbody>
    <tr><td align="center">📥 <strong>需求输入</strong><br><sub>需求文档 / 变更材料 / 现有用例</sub></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">🧭 <strong>需求准入与智能决策</strong><br><sub>来源核验 · 需求感知 · 可测试性 · 风险评估 → PASS / PARTIAL_PASS / BLOCKED</sub></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">🧩 <strong>自适应路由</strong>：FAST / STANDARD / DEEP<br><sub>按需叠加风险强化</sub></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">🔎 <strong>REQ / TMP 分析</strong></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">🧪 <strong>功能 / E2E 用例设计</strong></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">✅ <strong>质量校验</strong>（覆盖 · 追溯 · 语义 · 结构）</td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">📊 <strong>Excel 生成与交付</strong></td></tr>
    <tr><td align="center">⬇️</td></tr>
    <tr><td align="center">🔁 <strong>动态反馈与局部升级</strong><br><sub>仅重算受影响范围，复用已验证结果</sub></td></tr>
  </tbody>
</table>

### 任务路由（八类）

<table>
  <thead>
    <tr><th>任务类型</th><th>路径特征</th><th>是否产出 Excel</th></tr>
  </thead>
  <tbody>
    <tr><td>新建用例</td><td>准入 → 路由 → REQ/TMP → 设计 → 校验 → Excel</td><td>✅ 是</td></tr>
    <tr><td>需求变更</td><td>增量修订受影响范围</td><td>✅ 是</td></tr>
    <tr><td>用例评审</td><td>评审 → 修订/建议</td><td>✅ 视任务</td></tr>
    <tr><td>补漏压量</td><td>覆盖核对 → 去重/补漏</td><td>✅ 视任务</td></tr>
    <tr><td>仅梳理 TMP</td><td>REQ → TMP，不生成用例</td><td>⛔ 否</td></tr>
    <tr><td>仅导出</td><td>校验现有设计后重新导出</td><td>✅ 是</td></tr>
    <tr><td>需求质量分析<br><sub>requirement_quality_analysis</sub></td><td><strong>只读分支</strong>：只读需求材料，不进入用例设计</td><td>⛔ 否（只读、不生成用例）</td></tr>
    <tr><td>需求文档评审<br><sub>requirement_review</sub></td><td><strong>只读分支</strong>：只读评审，不改需求、不生成用例</td><td>⛔ 否（只读、不生成用例）</td></tr>
  </tbody>
</table>

### 执行要点

- **按任务路由：** 新建、需求变更、用例评审、补漏压量、仅梳理 TMP 或仅导出，按需进入对应阶段，避免无关步骤重复执行。
- **局部阻断：** 首次设计不等待局部疑点答复；明确部分正常设计并交付 Excel，只有依赖未决规则的测试目标暂缓，并明确标记待确认事项。
- **澄清后增量更新：** 收到答复后以原始设计基线为依据，通过稳定用例身份（case_uid）识别变更范围，同步更新受影响用例及其追溯引用，完成影响分析与质量校验后再更新原 Excel 文件，不另建一套交付物。
- **动态反馈：** 执行中发现新风险、依赖或覆盖缺口时重新评估决策，只升级和重算受影响范围，复用已验证结果。

<details>
<summary>查看旧版流程图（简版，仅主干）</summary>

<p align="center">
  <img src="assets/workflow-overview.svg" width="85%" alt="智能测试设计工作流程（简版）">
</p>

<sub>此图为早期简版，仅展示主干线性流程，未包含八类任务路由（含需求质量分析 / 需求文档评审两条只读分支）、模板解耦与跨任务产物传递；主干流程与上方「主流程」一致。</sub>

</details>

各阶段的执行规则与判断标准见[自适应决策规则](references/decision-routing.md)、[需求准入与可测试性](references/requirement-intake-and-testability.md)、[执行可靠性](references/agent-execution-contract.md)及[工作流与自动交付](references/codex-workflow.md)，门禁与错误级别见[统一质量门禁](references/quality-gates.md)。

## 输出是什么

**一句话：** 默认交付 **一个 Excel 文件、一个「测试用例」Sheet**，字段与结构固定，便于审核。

<table>
  <thead>
    <tr>
      <th>用例编号</th>
      <th>用例标题</th>
      <th>优先级</th>
      <th>用例类型</th>
      <th>标识</th>
      <th>用例内容</th>
      <th>预期结果</th>
      <th>执行结果</th>
      <th>备注</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>TC-001</td>
      <td>示例：正常提交</td>
      <td>P1</td>
      <td>功能</td>
      <td><strong>前置条件</strong></td>
      <td>用户已登录，且具备提交权限</td>
      <td>—</td>
      <td></td>
      <td>—</td>
    </tr>
    <tr>
      <td></td>
      <td></td>
      <td></td>
      <td></td>
      <td><strong>操作步骤</strong></td>
      <td>进入提交页面，填写必填信息并点击「提交」</td>
      <td>系统提示提交成功，记录状态更新为已提交</td>
      <td>NOT RUN</td>
      <td></td>
    </tr>
  </tbody>
</table>

<sub>以上仅展示交付字段结构。需求分析、TMP、追溯、疑点和执行检查点保留在任务工作区，不额外塞进 Excel。</sub>

## 怎么使用

**不需要记命令或手动走流程。** 安装 Skill 后，把需求文档交给 AI Agent，直接描述任务即可。

| 任务 | 示例指令 |
|---|---|
| 新建用例 | 「根据这份需求设计功能测试用例，并输出 Excel。」 |
| 仅梳理测试要点 | 「分析这份需求，输出 REQ / TMP，不生成用例。」 |
| 评审用例 | 「评审现有测试用例，找出遗漏和不合理的用例。」 |
| 需求变更 | 「根据本次需求变更，只修订受影响的测试用例。」 |
| 用例压量 | 「检查重复和可合并场景，在不损失覆盖的前提下精简用例。」 |
| 检查覆盖 / 导出 | 「检查需求覆盖并补齐遗漏。」 / 「校验现有设计后重新导出 Excel。」 |
| 需求质量分析 | 「评估这份需求的质量和可测试性，输出分析报告，不生成用例。」 |
| 需求文档评审 | 「从测试角度评审这份需求文档，找出问题并给出修改建议。」 |
| 自定义模板交付 | 「按我提供的模板表头/模板文件生成 Excel。」 |

提供 **Codex** 和 **Claude Code** 的运行说明，共用同一套设计规则；实际文件读取、命令执行和外部工具能力取决于宿主版本、会话权限及环境。Claude Code 的安装发现与端到端行为需在目标环境验收。详见：[Codex](references/codex-runtime.md) · [Claude Code](references/claude-code-runtime.md)。

## 能力边界

<table>
  <tr>
    <th width="50%">✅ 可以完成</th>
    <th width="50%">⛔ 不负责 / 不会擅自做</th>
  </tr>
  <tr>
    <td>需求分析、测试要点梳理、功能与 E2E 用例设计</td>
    <td>不执行真实产品测试</td>
  </tr>
  <tr>
    <td>用例评审、修订、补漏、覆盖检查和 Excel 交付</td>
    <td>不生成或执行自动化测试脚本</td>
  </tr>
  <tr>
    <td>标记需求冲突、规则缺失和待确认范围</td>
    <td>不编造业务规则、预期结果或缺失信息</td>
  </tr>
  <tr>
    <td>根据真实输入调整分析深度并执行结构、追溯及语义核对</td>
    <td>不把仓库自测通过等同于真实业务质量已验证</td>
  </tr>
  <tr>
    <td>按用户要求生成 TMP 清单、评审记录或修订结果</td>
    <td>不默认安排人工评审，也不把评审意见视为已自动采纳</td>
  </tr>
  <tr>
    <td>默认生成本地 Excel；在具备授权和连接器时可准备在线表格写入</td>
    <td>不绕过授权写入在线文档；仅生成 JSON / TSV 不代表已写入在线表格</td>
  </tr>
</table>

## 商业使用与授权

<blockquote>
<strong>注意：本仓库不是标准开源许可证项目。</strong> GitHub 公开可见仅授权查看、评审及为提交 PR 所必要的 Fork/修改，不代表获得免费商业使用、转售、出租或再分发权。商业或企业内部使用本 Skill，须先取得权利人的有效授权。Skill 生成的测试用例和 Excel 交付物归使用方所有。请在使用前阅读完整的 <a href="LICENSE.txt">商业使用许可</a>。
</blockquote>

## 了解更多

- [自适应决策规则](references/decision-routing.md)：fast / standard / deep 的选择与动态升级。
- [需求准入与可测试性](references/requirement-intake-and-testability.md)：需求来源、范围级阻断和业务可测试性判断。
- [设计规范](references/design-standard.md)：TMP 优先、用例粒度、功能 / E2E 分类与表达要求。
- [覆盖核对](references/coverage-checks.md)：原文范围、对象枚举及逐格覆盖证据。
- [执行可靠性](references/agent-execution-contract.md)：检查点、任务恢复、稳定用例身份、幂等和文件安全。
- [统一质量门禁](references/quality-gates.md)：ERROR / WARNING / ADVISORY / SCOPE_BLOCKED 与任务级阻断规则。
- [工作流与自动交付](references/codex-workflow.md) · [自动交付规则](references/autonomous-delivery.md)：任务阶段路由、修复边界与交付门禁。
- [输出格式](references/output-formats.md)：JSON、Excel、模板及在线表格输出契约。
- [模板契约](references/template-contract.md)：模板 Profile 契约与客户定制模板接入。
- [能力自测与成熟度评估](CAPABILITY-ASSESSMENT.md)：当前流程、逻辑依赖、路由路径、能力等级、改进优先级与定向自测策略。
- [Agent 行为评测](evals/README.md)：固定场景与独立判分协议；评测汇总器不自动调用模型或宿主。
- [贡献指南](CONTRIBUTING.md) · [许可说明](LICENSE.txt)

## 许可

本仓库按 [LICENSE.txt](LICENSE.txt) 授权。公开可见不代表可不受限制地商业使用或再分发。
