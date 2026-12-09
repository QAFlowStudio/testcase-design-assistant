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
    <td width="50%">🔎 <strong>需求分析</strong><br><sub>识别业务规则、角色、流程与依赖</sub></td>
    <td width="50%">☷ <strong>测试要点</strong><br><sub>REQ / TMP 梳理，明确验证目标</sub></td>
  </tr>
  <tr>
    <td>🧪 <strong>用例设计</strong><br><sub>功能测试、异常边界及 E2E 场景</sub></td>
    <td>⑂ <strong>覆盖追溯</strong><br><sub>定位需求遗漏、未覆盖项和待确认项</sub></td>
  </tr>
  <tr>
    <td>☑ <strong>用例维护</strong><br><sub>评审、修订、补漏、去重与压量</sub></td>
    <td>📊 <strong>Excel 交付</strong><br><sub>生成单 Sheet 测试用例，便于审核</sub></td>
  </tr>
</table>

## 核心特点

| 能力 | 带来的价值 |
|---|---|
| **自适应设计深度** | 按需求规模、复杂度、输入质量和风险选择 fast / standard / deep，简单需求不复杂化，复杂需求不浅层化。 |
| **局部阻断，持续推进** | 规则缺失或来源冲突时，只冻结受影响范围，不让局部问题拖停整体。 |
| **步骤级覆盖追溯** | 不只检查需求是否关联用例，还检查实际步骤和预期结果是否承接需求。 |
| **多层质量门禁** | 检查来源、可测试性、覆盖、语义和交付质量，避免只满足格式要求。 |
| **动态升级，减少重复分析** | 发现新风险或依赖时，只深化受影响部分，复用已验证结果。 |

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
| 评审用例 | 「评审现有测试用例，找出遗漏和不合理的用例。」 |
| 需求变更 | 「根据本次需求变更，只修订受影响的测试用例。」 |
| 检查覆盖 | 「检查需求覆盖情况，补齐遗漏并输出 Excel。」 |

支持 **Codex** 和 **Claude Code**。安装与宿主配置由 AI Agent 按对应运行说明处理：[Codex](references/codex-runtime.md) · [Claude Code](references/claude-code-runtime.md)。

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
    <td>根据真实输入调整分析深度并执行质量校验</td>
    <td>不把仓库自测通过等同于真实业务质量已验证</td>
  </tr>
</table>

## 了解更多

- [自适应决策规则](references/decision-routing.md)：fast / standard / deep 的选择与动态升级。
- [需求准入与可测试性](references/requirement-intake-and-testability.md)：需求来源、阻断和可测试性判断。
- [设计规范](references/design-standard.md)：用例内容、组织和质量要求。
- [输出格式](references/output-formats.md)：JSON 与 Excel 输出契约。
- [Agent 行为评测](evals/README.md)：评测协议、评分维度和关键失败门禁。
- [贡献指南](CONTRIBUTING.md) · [许可说明](LICENSE.txt)

## 许可

本仓库按 [LICENSE.txt](LICENSE.txt) 授权。公开可见不代表可不受限制地商业使用或再分发。
