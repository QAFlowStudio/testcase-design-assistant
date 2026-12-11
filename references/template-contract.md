<!-- authority_id: TEMPLATE_AUTHORITY -->
<!-- rule_id: TEMPLATE_PROFILE_SCHEMA -->
# Template Profile 契约

本文件定义模板与测试设计流程解耦后的唯一机器可读模板契约。脚本和文档不得各自维护九列映射；内置默认配置见 [default-template-profile.json](../templates/default-template-profile.json)，校验与行解析实现见 [template_profile.py](../scripts/template_profile.py)。

## 版本与身份

- `template_schema_version` 当前为整数 `1`，表示 Profile 总 Schema 版本。
- `id` / `name` / `version` / `source` 是规范身份字段（source=`builtin` / `user` / `customer`）；`profile_id` / `profile_version` 仅作为兼容旧进度与内部调用的别名，必须与 `id` / `version` 一致。
- `content_fingerprint` 使用 UTF-8 canonical JSON（按 UTF-16 码元排序对象键、数组顺序保留、无空白、拒绝浮点数与无效 Unicode）计算 SHA-256；指纹字段本身不参与哈希。
- `row_rules.schema_version` 独立为整数 `1`，不得与 Profile Schema 版本混用。

## Profile Schema 与冲突优先级

Profile 必须声明 `template_schema_version`、`id`、`name`、`version`、`source`、`sheet_name`、`layout`、`columns`、`execution_result_key`、`validations`、`frozen_header`、`autofilter`、`style_policy`、`row_rules`、`conflict_priority` 与 `fallback`。列必须声明 `key`（与兼容字段 `semantic_key` 一致）、`header`、`required`、`aliases`、可选 `enum` 与 `ir_binding`。默认样式策略为素色且不条件着色；默认执行结果为 `NOT RUN/PASS/FAIL/BLOCK`。

冲突优先级固定为：表头结构校验 → 语义 key 精确匹配 → 别名匹配 → 关键列缺失校验 → 非关键列披露。重复表头不得静默选第一列；关键列缺失阻断交付；非关键列缺失可告警并披露。

## 布局与语义键

允许布局：`step_rows`（一个前提行 + N 个步骤行）和 `wide`（一行一用例）。语义 key 只允许：`case_id`、`title`、`priority`、`case_type`、`row_marker`、`content`、`expected`、`execution_result`、`remarks`。

`content` 是唯一的内容列语义 key；`precondition` 和 `step` 是行作用域，不是语义 key。

## IR 绑定

每列使用 `ir_binding`，可由以下三种方式之一提供值：

- `sources[]`：每项声明 `row_scope`、`path`、`join`、`on_empty`，可选 `empty_value`、`alignment`、`pair_group`。同一列允许不同 row_scope 使用不同来源。
- `value_by_row_scope`：按 `precondition` / `step` / `case` 输出常量值，显式空字符串合法。
- `constant`：所有行共用常量，与其他绑定方式互斥。

`join` 仅允许 `none`、`nonewline`、`numbered_newline`；空值策略仅允许 `blank`、`literal`、`error`。数组含空元素属于数据错误，不得静默过滤。step_rows 的步骤数组必须按 case_index/step_index 取当前单个步骤；wide 才可读取完整步骤数组。wide 中动作与预期须通过相同 pair_group 和 by_index 对齐，长度不等即阻断。

## 默认布局

内置九列为：用例编号、用例标题、优先级、用例类型、标识、用例内容、预期结果、执行结果、备注。

- 每个用例一个前提条件行和 N 个步骤行，不插入空行。
- A-D 只在前提行填写；E 列分别为“前提条件”和“步骤”。
- F 列前提行写前置条件（多条编号换行；无条件写“无”），步骤行写单个动作。
- G 列前提行留空，步骤行写同一步的预期。
- H 列前提行留空，步骤行默认 NOT RUN。
- I 列留空。仅一个“测试用例”工作表。

## 客户模板 Profile 解析

客户模板解析由 `scripts/template_adapter.py` 提供，并已接入 `build_testcase_workbook.py` 的实际导出入口。CSV、TSV、XLSX 首行表头先经别名归一与 Profile 校验；重复原始表头、重复语义 key 或缺少 `content` / `expected` 均阻断客户模板导出。未知列保留为 `custom_NNN`，不自动编造值；最终列顺序仍按客户原始表头输出。Markdown 等历史读取格式不代表已纳入该适配器的端到端保证。

外部模板读取单行表头后，先按别名归一到语义 key，再构建 `layout=wide` Profile；用户原始表头与列顺序仍用于实际导出。已识别字段绑定到 IR；未知自定义字段保留为 `custom_NNN` 且不擅自填造数据。重复语义字段、空表头或缺少步骤/预期结果关键列时，Profile 校验失败并阻断该模板导出，不得静默漏掉内容。客户 Profile 的 `id`、版本、字段映射和行规则均进入快照指纹。`build_testcase_workbook.py` 与 `export_feishu_rows.py` 共用 Profile 驱动渲染路径；客户 wide 布局按步骤索引对齐动作、预期和执行结果，且执行 `row_rules` 断言。

`build_testcase_workbook.py --template-snapshot-output <path>` 可将完整快照写入 JSON；Agent 应将该文件登记为 `progress.json.artifacts.template_snapshot`。启用 `template_profile_contract=1` 的进度必须引用可读、指纹有效的快照文件。

## row_rules

`row_rules` 必须为对象，结构为 `{ "schema_version": 1, "rules": [...] }`，根对象和每条规则均严格拒绝未声明字段。每条规则必须含唯一 ID（匹配 `^[a-z0-9][a-z0-9._-]{0,63}<!-- authority_id: TEMPLATE_AUTHORITY -->
<!-- rule_id: TEMPLATE_PROFILE_SCHEMA -->
# Template Profile 契约

本文件定义模板与测试设计流程解耦后的唯一机器可读模板契约。脚本和文档不得各自维护九列映射；内置默认配置见 [default-template-profile.json](../templates/default-template-profile.json)，校验与行解析实现见 [template_profile.py](../scripts/template_profile.py)。

## 版本与身份

- `template_schema_version` 当前为整数 `1`，表示 Profile 总 Schema 版本。
- `id` / `name` / `version` / `source` 是规范身份字段（source=`builtin` / `user` / `customer`）；`profile_id` / `profile_version` 仅作为兼容旧进度与内部调用的别名，必须与 `id` / `version` 一致。
- `content_fingerprint` 使用 UTF-8 canonical JSON（按 UTF-16 码元排序对象键、数组顺序保留、无空白、拒绝浮点数与无效 Unicode）计算 SHA-256；指纹字段本身不参与哈希。
- `row_rules.schema_version` 独立为整数 `1`，不得与 Profile Schema 版本混用。

## Profile Schema 与冲突优先级

Profile 必须声明 `template_schema_version`、`id`、`name`、`version`、`source`、`sheet_name`、`layout`、`columns`、`execution_result_key`、`validations`、`frozen_header`、`autofilter`、`style_policy`、`row_rules`、`conflict_priority` 与 `fallback`。列必须声明 `key`（与兼容字段 `semantic_key` 一致）、`header`、`required`、`aliases`、可选 `enum` 与 `ir_binding`。默认样式策略为素色且不条件着色；默认执行结果为 `NOT RUN/PASS/FAIL/BLOCK`。

冲突优先级固定为：表头结构校验 → 语义 key 精确匹配 → 别名匹配 → 关键列缺失校验 → 非关键列披露。重复表头不得静默选第一列；关键列缺失阻断交付；非关键列缺失可告警并披露。

## 布局与语义键

允许布局：`step_rows`（一个前提行 + N 个步骤行）和 `wide`（一行一用例）。语义 key 只允许：`case_id`、`title`、`priority`、`case_type`、`row_marker`、`content`、`expected`、`execution_result`、`remarks`。

`content` 是唯一的内容列语义 key；`precondition` 和 `step` 是行作用域，不是语义 key。

## IR 绑定

每列使用 `ir_binding`，可由以下三种方式之一提供值：

- `sources[]`：每项声明 `row_scope`、`path`、`join`、`on_empty`，可选 `empty_value`、`alignment`、`pair_group`。同一列允许不同 row_scope 使用不同来源。
- `value_by_row_scope`：按 `precondition` / `step` / `case` 输出常量值，显式空字符串合法。
- `constant`：所有行共用常量，与其他绑定方式互斥。

`join` 仅允许 `none`、`nonewline`、`numbered_newline`；空值策略仅允许 `blank`、`literal`、`error`。数组含空元素属于数据错误，不得静默过滤。step_rows 的步骤数组必须按 case_index/step_index 取当前单个步骤；wide 才可读取完整步骤数组。wide 中动作与预期须通过相同 pair_group 和 by_index 对齐，长度不等即阻断。

## 默认布局

内置九列为：用例编号、用例标题、优先级、用例类型、标识、用例内容、预期结果、执行结果、备注。

- 每个用例一个前提条件行和 N 个步骤行，不插入空行。
- A-D 只在前提行填写；E 列分别为“前提条件”和“步骤”。
- F 列前提行写前置条件（多条编号换行；无条件写“无”），步骤行写单个动作。
- G 列前提行留空，步骤行写同一步的预期。
- H 列前提行留空，步骤行默认 NOT RUN。
- I 列留空。仅一个“测试用例”工作表。

## 客户模板 Profile 解析

客户模板解析由 `scripts/template_adapter.py` 提供，并已接入 `build_testcase_workbook.py` 的实际导出入口。CSV、TSV、XLSX 首行表头先经别名归一与 Profile 校验；重复原始表头、重复语义 key 或缺少 `content` / `expected` 均阻断客户模板导出。未知列保留为 `custom_NNN`，不自动编造值；最终列顺序仍按客户原始表头输出。Markdown 等历史读取格式不代表已纳入该适配器的端到端保证。

外部模板读取单行表头后，先按别名归一到语义 key，再构建 `layout=wide` Profile；用户原始表头与列顺序仍用于实际导出。已识别字段绑定到 IR；未知自定义字段保留为 `custom_NNN` 且不擅自填造数据。重复语义字段、空表头或缺少步骤/预期结果关键列时，Profile 校验失败并阻断该模板导出，不得静默漏掉内容。客户 Profile 的 `id`、版本、字段映射和行规则均进入快照指纹。`build_testcase_workbook.py` 与 `export_feishu_rows.py` 共用 Profile 驱动渲染路径；客户 wide 布局按步骤索引对齐动作、预期和执行结果，且执行 `row_rules` 断言。

`build_testcase_workbook.py --template-snapshot-output <path>` 可将完整快照写入 JSON；Agent 应将该文件登记为 `progress.json.artifacts.template_snapshot`。启用 `template_profile_contract=1` 的进度必须引用可读、指纹有效的快照文件。

## row_rules

）、`type`、`scope`、`params`，可选 `when` 与 `on_failure`（`error` / `warning`）。支持七类规则：`row_count`、`cells_blank`、`cell_equals`、`paired_values`、`sheet_count`、`sheet_name`、`no_blank_rows`。其中 `row_count` 仅允许非负整数 `equals` 或白名单路径 `cases[].步骤.length`；`paired_values` 必须声明动作/预期 IR 路径及 `by_index` 配对；其他规则按 SDD §14.4.2 的类型、作用域与参数约束校验。规则按 ID 字典序执行，只做断言，不得覆盖已解析单元格值；`error` 失败阻断交付，`warning` 失败写入 `degraded_notes`。

## 快照与失效

快照必须包含 snapshot_schema_version、profile_id、profile_version、template_schema_version、source、layout、完整 profile_payload 与 content_fingerprint；每次交付同时在 `template` 报告中记录 `profile_id`、`profile_version`、`template_schema_version`、`source`、`layout`、`selection_mode`、`content_fingerprint`、`columns_map`、`unmapped_columns`、`degraded_notes`，继承/覆盖时记录 `inherited_from`；外层身份、来源、布局必须与 payload 一致。指纹对 profile_payload 按 canonical JSON v1 计算；校验时重新计算并比较。生成器可用 `--template-snapshot-output` 写出快照，`progress.json.artifacts.template_snapshot` 以任务根目录内相对路径引用该文件。模板映射、布局、列定义或行规则发生变化时必须生成新指纹；旧基线继续引用原 snapshot，不得静默套用新模板。revision / compression / export_only 必须继承原快照；`compression` / `export_only` 禁止更换模板，即使带有确认标记也阻断；仅 `revision` 可在用户明确确认 `template_change_confirmed=true` 后切换。缺失或不兼容快照不得回退为空模板；历史基线仅可在用户明确确认等同内置模板、并在 `meta.template_snapshot_migration` 写入 `confirmed_builtin_equivalent=true` 与非空 reason 后，按 `builtin.default` bootstrap。
