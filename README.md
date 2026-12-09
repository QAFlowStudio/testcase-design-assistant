<div align="center">
  <img src="https://raw.githubusercontent.com/QAFlowStudio/testcase-design-assistant/feat/adaptive-design-decision-layer/assets/testcase-design-assistant-logo.svg" alt="Testcase Design Assistant" width="80" height="80">

  <h1>Testcase Design Assistant</h1>
  <h3>From Requirements to Quality Test Cases</h3>
  <p><strong>面向 AI Agent 的智能测试设计 Skill</strong></p>
  <p>把软件需求转化为可追溯、可审核的功能与 E2E 测试用例，并交付 Excel。</p>

  <p>
    <a href="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml"><img src="https://github.com/QAFlowStudio/testcase-design-assistant/actions/workflows/validate.yml/badge.svg?branch=feat%2Fadaptive-design-decision-layer" alt="CI"></a>
    <img src="https://img.shields.io/badge/Skill-v3.7.0-2563EB" alt="Skill version 3.7.0">
    <img src="https://img.shields.io/badge/Agent-Codex%20%7C%20Claude%20Code-475569" alt="Codex and Claude Code">
    <img src="https://img.shields.io/badge/Output-Excel-217346" alt="Excel output">
    <img src="https://img.shields.io/badge/License-Custom%20Terms-64748B" alt="Custom license terms">
  </p>
</div>

<p align="center">
  不只是生成用例：从<strong>需求理解 → 测试分析 → 用例设计 → 质量校验 → Excel 交付</strong>，形成完整的测试设计流程。
</p>

---

## 能做什么

<table>
  <tr>
    <td width="50%">🔎 <strong>需求准入与分析</strong><br><sub>核对来源、版本、范围，识别业务对象、规则与依赖</sub></td>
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

## 核心特点

| 能力 | 带来的价值 |
|---|---|
| **自适应设计深度** | 根据规模、复杂度、输入质量和判断置信度选择 fast / standard / deep；高风险范围再独立叠加风险强化。 |
| **局部阻断，持续推进** | 缺失或冲突只冻结直接受影响范围；仍有独立范围时继续设计，不让局部问题拖停整体。 |
| **步骤级覆盖追溯** | 不只检查需求是否关联用例，还核对 TMP、实际步骤与预期结果是否形成有效承接。 |
| **多层质量门禁** | 脚本校验结构、字段和追溯；Agent 结合原文核对业务语义、E2E 分类及覆盖有效性。 |
| **动态升级，减少重复分析** | 发现新风险或依赖时，重新评估并局部升级，只重算受影响范围，复用已验证结果。 |

## 工作流程

从需求输入到用例交付，按任务类型和需求风险动态选择执行路径，不要求每次都完整执行所有阶段。

```mermaid
flowchart TD
    A["需求输入<br/>需求文档 / 变更材料 / 现有用例"] --> B["需求准入与感知<br/>来源、版本、范围、业务规则、依赖"]
    B --> C{"准入结果"}
    C -->|BLOCKED| D["输出阻断原因与待确认项"]
    C -->|PASS / PARTIAL_PASS| E["分析与决策<br/>识别任务类型、规模、复杂度与风险"]
    D --> E
    E --> F["选择执行路径<br/>FAST / STANDARD / DEEP<br/>按需叠加风险强化"]
    F --> G["需求分析与测试要点<br/>REQ → TMP"]
    G --> H["测试用例设计<br/>功能场景 → E2E 场景 → 去重归并"]
    H --> I["质量校验<br/>需求覆盖、步骤追溯、语义与结构"]
    I --> J["生成并核验 Excel"]
    J --> K["交付结果与未决事项"]
    I -. "发现风险、冲突或覆盖缺口" .-> E
```

- **按任务路由：** 新建、需求变更、用例评审、补漏压量、仅梳理 TMP 或仅导出，按需进入对应阶段，避免无关步骤重复执行。
- **局部阻断：** 仅暂停缺少依据或存在冲突的受影响范围；其他独立且可推进的范围继续处理，并明确标记待确认事项。
- **动态反馈：** 执行中发现新风险、依赖或覆盖缺口时重新评估决策，只升级和重算受影响范围，复用已验证结果。

各阶段的执行规则与判断标准见[自适应决策规则](references/decision-routing.md)、[需求准入与可测试性](references/requirement-intake-and-testability.md)及[工作流与自动交付](references/codex-workflow.md)。

## 输出是什么

默认交付 **一个 Excel 文件、一个「测试用例」Sheet**。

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

## 了解更多

- [自适应决策规则](references/decision-routing.md)：fast / standard / deep 的选择与动态升级。
- [需求准入与可测试性](references/requirement-intake-and-testability.md)：需求来源、范围级阻断和业务可测试性判断。
- [设计规范](references/design-standard.md)：TMP 优先、用例粒度、功能 / E2E 分类与表达要求。
- [覆盖核对](references/coverage-checks.md)：原文范围、对象枚举及逐格覆盖证据。
- [执行可靠性](references/agent-execution-contract.md)：检查点、任务恢复、幂等和文件安全。
- [工作流与自动交付](references/codex-workflow.md) · [自动交付规则](references/autonomous-delivery.md)：任务阶段路由、修复边界与交付门禁。
- [输出格式](references/output-formats.md)：JSON、Excel、模板及在线表格输出契约。
- [Agent 行为评测](evals/README.md)：固定场景与独立判分协议；评测汇总器不自动调用模型或宿主。
- [贡献指南](CONTRIBUTING.md) · [许可说明](LICENSE.txt)

## 许可

本仓库按 [LICENSE.txt](LICENSE.txt) 授权。公开可见不代表可不受限制地商业使用或再分发。
