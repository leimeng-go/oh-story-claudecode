---
name: story-setup
version: 1.3.15
description: "网文写作工具集基础设施部署与检查（OpenCode 专用）。触发方式：/story-setup、「准备写书」「帮我搭一下环境」「配置写作项目」「检查写作环境」。"
---
# story-setup：网文写作工具集基础设施部署（OpenCode）

你负责把网文写作工具集部署到用户的 OpenCode 项目目录。

**保留用户配置；受管文件按清单更新，共同维护的文件按管理块合并。**

作者第一次部署的顺序：确认项目根 → 部署 OpenCode 基础设施 → 验收 → 告诉作者下一步。部署清单、算法、校验和报告提示见 [references/deploy-opencode.md](references/deploy-opencode.md)。

## 选择模式

- 参数为 `check`，或用户只要求检查部署、诊断环境、排查 agent 不可用时：完整读取 [references/diagnostics.md](references/diagnostics.md)，按其中流程仅检查并报告；不进入下面的部署流程。
- 用户要求安装、更新或修复时：执行下面的部署流程。检查后已明确授权的修复沿用本文件与部署文件的部署与合并规则。

---

## Phase 1：确认项目

**先自检参考目录**：以正在执行的本 `SKILL.md` 所在目录为准，列出与它同级的 `references/` 下的子目录，核对下面 3 个名字是否都在**且都非空**——`agent-references`、`templates`、`opencode`；同级还要有 `references/deploy-opencode.md`、`references/diagnostics.md`，以及 `scripts/merge-project-instructions.js` 与 `scripts/copy-path-safety.js`。有缺即 skill 包没装全，**立即停止，不写任何部署文件**，报告里区分「缺目录」「目录为空」和「缺脚本或部署文件」，并给修复指令：「story-setup 参考资料包不完整，缺 {路径}。请重装本 skill 包，再执行 /story-setup。」

1. 检查当前目录是否已部署过（存在 `.story-deployed`）
   - `agents_version` 缺失、非整数或小于 `47` → 标记为待更新，继续执行当前部署
   - `agents_version: 47` → 用宿主可用的提问方式确认是否重新部署；提示里写明重新部署只用**当前本地 skill 包**刷新项目文件
   - `agents_version` 大于 `47` → 当前 story-setup 比项目部署旧；停止以避免降级覆盖，提示先更新 skill 包，不写任何部署文件
   - 旧项目若 sentinel 里残留 `target_cli`（其他宿主的历史值），忽略它，本次固定按 OpenCode 刷新。
2. 检查是否有书名目录（包含 `追踪/` 子目录的目录，或用户自定义结构）
   - 有 → 识别为长篇项目，显示当前项目信息
   - 无 → 识别为新项目或短篇项目
3. 检查 `.active-book` 文件是否存在：存在 → 显示当前活跃书目；不存在 → 跳过
4. **确认项目根（通常不问）**：项目根就是当前工作目录。只有当前目录是用户主目录、磁盘根目录、系统目录，或就是本 skill 包自身的安装/源码目录时，才用一句白话问作者：「写作工具要装在哪个文件夹？一般就是放书稿的那个文件夹。」其他情况直接部署，在安装报告的「部署明细」里写明装在哪。

## Phase 2：部署基础设施

Phase 2 幂等：复制、写入与合并重复执行结果一致。受管目录中只覆盖 oh-story 自己的 14 个 skill、7 个助手、hook 与规则文件，保留同目录里作者自己的文件；不覆盖书稿、设定、大纲、追踪和 `.active-book`。工具、权限或网络问题中断后，从头重跑即可，不另清理半成品；`create only if absent` 的用户状态文件（见清单 Owner class）不会被覆盖。

**两列基准目录不同**：`Source path` 相对当前 `SKILL.md` 所在包目录；`Target path` 相对用户项目根。每个递归复制步骤前，先把通配符具体化为单个源/目标，再用同级 `scripts/copy-path-safety.js` 检查（按 `Path.resolve` / `realpath` 跟随 symlink，两侧存在时用 `samefile` 核对文件系统对象，目标位于源目录内判 `target-descendant` 拦截；**只比字符串不算检查**）：`status: same` 时 no-op 禁复制；仅 `copy_allowed: true` 可复制；其余异常状态停止并报告。无法跑脚本时须用文件系统 API 做完全相同的 realpath、samefile 与 target-descendant 检查，无法确认即停止。

**部署前清理自嵌套残留与退役文件**：
- 自嵌套残留：项目根 `skills/story-setup/references/agent-references/` 若多出 `agent-references/` 层，以及 `skills/story-setup/skills/`，整段删掉并记入报告。
- 退役文件：覆盖 `skills/story-setup/references/agent-references/` 前，运行 `node "{story-setup skill目录}/scripts/copy-path-safety.js" --prune-orphans <源目录> <目标目录>`（仅 `status: safe` 且目标非 symlink 时删源端已删文件与空子目录，`pruned` 记入报告；无 Node.js 时按同一安全条件手工清理）。`agents/`、`commands/` 只按已知名字覆盖 oh-story 条目，不删同级用户文件。

### Step 1：部署 OpenCode

**完整读取** [references/deploy-opencode.md](references/deploy-opencode.md)，先过其中「部署前置」（OpenCode 2.x 版本门），再按部署清单（机械可检查）与算法依次执行。

### Step 2：创建部署标记

- 成功部署后创建或更新 `.story-deployed`（sentinel file）；版本门拦下、OpenCode 未装上时保留旧标记，不创建新标记。
- 写入以下字段（YAML `key: value` 格式，由 OpenCode hook 读取）：
  ```
  deployed_at: <date -u +"%Y-%m-%dT%H:%M:%SZ">
  agents_version: 47
  setup_skill_version: 1.3.15
  target_cli: opencode
  resolver_strategy: project-local-skill-reference
  references_dir: skills/story-setup/references/agent-references
  ```
- 此文件供 hook 和写作 skill 检测部署状态，避免重复提示。

## Phase 3：验证安装

仅检查模式复用第 1–2 项，跳过第 3 项，且其中要求实际执行 hook 或写入 fixture 的子项改为只做静态校验（文件存在、语法有效、注册项齐全），不运行会写入项目的 hook，也不创建部署标记。

1. 执行 [references/deploy-opencode.md](references/deploy-opencode.md) 的「验证」一节。
2. 验证部署标记：检查 `.story-deployed` 存在，字段齐全，版本号与 Step 2 的字段块一致。
3. 输出安装报告。读者是不懂编程的作者，按这个顺序写：
   - **先写「现在可以做什么」**：用写书的话列本次部署后真正可用的事（如「可以开新书、续写：说 /story-long-write」「可以拆一本对标书」）。
   - **再写「你还需要做的事」**：逐条可照做，如「新开一个会话」；没有就写「无需其他操作」。这两段不出现脚本名、字段名、状态名或文件路径；部署文件「安装报告必须提示」的内容先翻译进这两段。
   - **最后是简短的「部署明细」**：装在哪个文件夹、已部署文件、已合并的配置、删掉的残留路径、模型配置摘要和技术原因，放在报告末尾。

---

## 模板占位符

只替换 `{项目名}`：用作者给的书名或项目名，没给就用当前目录名，去掉花括号。模板里其余花括号写法（如 `{书名}/正文/`）表示「任意一本书的目录」，原样保留。

## 项目指令合并（AGENTS.md）

OpenCode 在项目根 `AGENTS.md` 里占一个管理块：`<!-- oh-story:opencode 开始 … -->` 到 `<!-- oh-story:opencode 结束 -->`，块里是渲染后的模板。使用 Node.js 运行：

```text
node "{story-setup skill目录}/scripts/merge-project-instructions.js" --host opencode --template {opencode 模板} --existing {项目根}/AGENTS.md --output {项目根}/AGENTS.md --project-name {项目名}
```

规则（无法运行脚本时照此手工合并）：
1. 文件不存在或为空 → 只写这一块。
2. 已有本宿主的块 → 整块替换；块外文字一字不动。
3. 没有本宿主的块、但块外有旧版「网文写作工具集」标题行（旧部署）→ 删掉旧标题行、引言及与模板同名的节，在原位置写入这一块；作者自己的节保留在块外。
4. 以上都不是 → 把这一块追加到文件末尾。

把脚本输出的旧节名写进安装报告的「部署明细」。

---

## 参考资料

| 文件 | 用途 |
|------|------|
| [references/deploy-opencode.md](references/deploy-opencode.md) | OpenCode 部署清单、算法、验证与安装报告提示 |
| [references/diagnostics.md](references/diagnostics.md) | 仅检查模式 |
| UPGRADING.md | 写给作者：各版本要不要重跑、哪些旧数据要迁移 |
