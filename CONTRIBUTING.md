# 贡献指南

感谢你对网文写作 skill 包的关注，欢迎贡献。

## 仓库结构

```
skills/
├── story/                   # 工具箱路由
├── story-setup/             # 环境部署
├── story-import/            # 逆向导入
├── story-long-write/        # 长篇写作
├── story-long-analyze/      # 长篇拆文
├── story-long-scan/         # 长篇扫榜
├── story-short-write/       # 短篇写作
├── story-short-analyze/     # 短篇拆文
├── story-short-scan/        # 短篇扫榜
├── story-deslop/            # 去AI味
├── story-review/            # 多视角审查
├── story-publish/           # 发布资料准备
├── story-cover/             # 封面生成
└── browser-cdp/             # 浏览器操控
scripts/                       # 开发守卫 / 测试 / 代码生成（完整索引见 scripts/README.md）
```

每个 skill 由一个 `SKILL.md`（入口）和 `references/` 目录（知识库）组成。

## 反馈与需求

- 可稳定复现的命令、文件、状态或 Runtime 异常：提交 **Bug 报告**。
- 文风、人物、节奏、逻辑或 AI 味不符合预期：提交 **输出质量 Case**，提供最小必要上下文、连续输出片段、具体问题位置和期望方向。
- 新能力或 Runtime / IDE 适配：提交 **功能请求**，说明真实使用问题、可验收结果；适配请求同时提供官方扩展或 Skills 文档。
- 使用方法、流程选择和一般交流：前往 [GitHub Discussions](https://github.com/zenstory-ai/oh-story-claudecode/discussions)。

Issue 是可采取行动的工作输入。缺少复现步骤、实际输出、具体问题位置或验收结果时，维护者会要求补充；长期无法补全的信息不会进入研发排期。不要提交 API Key、Token、个人信息、无权公开或不愿公开的书稿。

## Skill 格式

`SKILL.md` 开头必须有 frontmatter：

```yaml
---
name: skill-name
description: "一句话描述。触发方式：/skill-name、触发词1、触发词2"
---
```

frontmatter 必须保持单行键值：`description` 不使用 `|`/`>` 块，必须在一行内写完。更长的触发说明放到正文中。

`references/` 中的文件由 skill 按需加载，不会全部塞进上下文。

## 维护者指引与决策笔记

- 仓库根的 [AGENTS.md](AGENTS.md) 是给维护本仓库的 coding agent 读的开发指引（改动前必知的硬规矩、验证入口、笔记规则）。它与 story-setup 部署到用户写作项目的 `AGENTS.md` 无关。
- 非平凡改动要在 `docs/notes/{proposed,implemented,rejected}/yyyy-mm-dd-topic.md` 留一篇决策笔记（Problem / Decision 或 Proposal / Alternatives considered / Consequences），规则全文见 AGENTS.md「重要改动必须留笔记」，由评审把关。检索：`rg --hidden <关键词> docs/notes/`。

## 如何贡献

### 改进现有 skill

1. Fork 仓库
2. 从 `main` 创建分支：`git checkout -b feat/your-feature main`
3. 修改对应的 `SKILL.md` 或 `references/` 文件
4. 提交 PR，说明改了什么、为什么改

### 新增 skill

1. 在 `skills/` 下创建目录，包含 `SKILL.md` 和 `references/`
2. 确保 `python3 scripts/lint-repo.py` 无报错
3. 提交 PR

## CI 检查

PR 自动运行 `.github/workflows/cross-platform.yml`，拆为两个 job：`static-check`（Linux）与跨平台运行时（Linux / Windows / macOS 矩阵，Node 20/22 + Python 3）。代表性检查包括：

- `python3 scripts/lint-repo.py` — 仓库统一静态守卫（支持 `--only static|contracts|shared|numbering|agent-refs`）：
  - `static`：结构化解析 frontmatter、精确 Markdown 路径/锚点、Agent 引用与 references 可达性；除基础组件 `browser-cdp` 外禁止跨 Skill 文件引用
  - `contracts`：按 `scripts/current-contract.json` 校验版本锚点（`setup_skill_version` / `agents_version`）、`progress_schema_version`、`demo/` 主产物非空与 `quality-rubric.md` 维度一致性
  - `shared`：共享 runtime 资产清单（`sync-shared-assets.py check`）+ 跨 skill reference 副本一致性（`shared-references.py check`）+ 部署 Agent 资料前缀、profile 与可达性（可单独用 `--only agent-refs` 跑后者）
  - `numbering`：禁止 `skills/**/*.md` 中出现 `Step 1.5` / `Phase 2.1` / `Stage 0.5` 等小数工作流标签
- `node scripts/check-doc-budget.mjs` — 热路径 SKILL/references/agent 模板的字数预算（按 `scripts/doc-budget.json`），防每次会话都要付的规则文本无声膨胀
- `python3 scripts/test-static-check.py` / `python3 scripts/test-current-skill-contracts.py` / `python3 scripts/test-doc-budget.py` / `python3 scripts/test-shared-assets.py` / `python3 scripts/test-shared-references.py` — 仓库守卫行为回归
- `python3 scripts/test-handoff-contracts.py` — 跨 skill 交接契约回归（拆文、扫榜、导入产物到写作端，写作端平台到审稿，派助手与派写手去味的字段和标签）
- `node --test scripts/test-ai-patterns.mjs scripts/test-degeneration.mjs scripts/test-outline-copy.mjs` — AI 句式、模型退化、细纲照搬检测器原生 Node 回归
- `python3 scripts/test-scan-aggregate.py` — 扫榜聚合脚本的解析、去重、分布与抽样行为回归
- `bash scripts/check-opencode-adapter.sh` — OpenCode 2.x 唯一适配守卫（内部调用 `python3 scripts/sync-opencode.py --check`，校验 commands/agents 结构、权限裁决矩阵与 plugin 行为）
- `node --experimental-strip-types --test scripts/test-opencode-plugin.mjs` — OpenCode TypeScript plugin 原生 Node 回归
- Hook 共享核回归：`node --test scripts/test-story-hook-core.mjs`（Node.js 18+ 的 `story_hook_core.js`）
- 核心运行时回归：`test-storyctl.py`、`test-writer-pipeline.py`、`test-chapter-completion-lifecycle.py`、`test-tracking-commit.py`、`test-author-memory-commit.py`、`test-long-analyze-runtime.py`、`test-publish-format.py`、`test-style-precedence.py`
- 采集脚本 `node --check` 语法校验

以上为代表性列举；**强制清单按 `.github/workflows/cross-platform.yml` 为准**，每个脚本的用途与触发时机见 [scripts/README.md](scripts/README.md)。另有 `.github/workflows/cli-compat.yml` 在每周定时和手动触发时安装 `@opencode/cli@latest`，运行 `bash scripts/test-opencode-cli-e2e.sh` 与 `python3 scripts/test-agent-permissions.py --opencode` 的真实 OpenCode CLI smoke（本地 mock 模型，不需模型账号）。

提交前建议在本地跑一遍与改动相关的守卫与回归：

```bash
# 三个必跑
python3 scripts/lint-repo.py
python3 scripts/sync-opencode.py --check
bash scripts/check-opencode-adapter.sh

# 其余回归（与改动相关者）
node scripts/check-doc-budget.mjs
python3 scripts/test-static-check.py
python3 scripts/test-current-skill-contracts.py
python3 scripts/test-handoff-contracts.py
python3 scripts/test-doc-budget.py
python3 scripts/test-shared-assets.py
python3 scripts/test-shared-references.py
python3 scripts/test-agent-permissions.py
node --test scripts/test-ai-patterns.mjs scripts/test-degeneration.mjs scripts/test-outline-copy.mjs
node scripts/test-normalize-punctuation.js
node scripts/test-scan-runtime.js
node scripts/test-phase2-contract.js
node scripts/test-delivery-contract.js
node scripts/test-outline-contract.js
python3 scripts/test-publish-format.py
python3 scripts/test-writer-pipeline.py
python3 scripts/test-style-precedence.py
python3 scripts/test-tracking-commit.py
python3 scripts/test-storyctl.py
python3 scripts/test-chapter-completion-lifecycle.py
python3 scripts/test-author-memory-commit.py
python3 scripts/test-long-analyze-runtime.py
python3 scripts/test-scan-aggregate.py
node --test scripts/test-story-hook-core.mjs
node --experimental-strip-types --test scripts/test-opencode-plugin.mjs

# 可选：真实 OpenCode 2.x CLI smoke（需本机 npm i -g @opencode/cli）
bash scripts/test-opencode-cli-e2e.sh
python3 scripts/test-agent-permissions.py --opencode
```

## 工作流编号规范

新增或调整流程步骤时，显式标题使用 `Step 1`、`Step 2` 这类连续整数；不要为了插入步骤创建 `Step 1.5` / `Phase 2.1` / `Stage 0.5`。由 `python3 scripts/lint-repo.py --only numbering` 在 CI 中守卫。

涉及 agent/skill/plugin/hook 协议的断言必须先核对对应项目官方文档，再以真实 CLI 输出复核；不要从其他 agent 的相似字段推断。

## 共享文件规范

部分文件跨 skill 共享（如 banned-words.md、deslop-guide.md），修改时必须同步所有副本。

- runtime 脚本的唯一源/目标定义在 `scripts/shared-assets.json`；先改 `source`，再运行 `python3 scripts/sync-shared-assets.py sync`。
- 同名 runtime 脚本只能属于一个 canonical group，且每个 target 必须保留 source basename；禁止用改名 target 绕过单一 owner。
- reference 文档的 canonical source、部署副本与目录镜像显式定义在 `scripts/shared-references.json`；先改 source，再运行 `python3 scripts/shared-references.py sync`。reference target 可用语义别名，但必须在 manifest 逐路径登记。
- `python3 scripts/lint-repo.py --only shared` 同时验证两个 manifest 的管理路径不重叠、runtime/reference 副本一致以及部署 Agent 的引用前缀与可达性；reference 文档只登记在 `shared-references.json`。
- `shared-references.py check` 还会按内容哈希扫描未登记的跨 Skill 精确副本；目录镜像的 `files` 必须完整覆盖 source tree，新增文件不能绕过 manifest。
- 提交前统一运行 `python3 scripts/lint-repo.py`；未在 manifest 登记的重名 runtime 脚本会直接失败。

### 知识库贡献

最有价值的贡献类型：

- **实战数据**：各平台最新榜单分析、题材趋势变化
- **新题材框架**：新的题材写作公式、结构模板
- **去AI味规则**：新的 AI 痕迹模式、改写范例
- **平台规则更新**：投稿要求、推荐机制的变化

## 质量要求

- **操作性**：内容必须能让 AI agent 直接执行，不要写教程
- **简洁**：用表格和模板，不要长篇叙述
- **自包含**：运行时 Skill 禁止跨 Skill 路径引用。确需共享的 reference 以 canonical source + manifest 管理的本地部署副本发布，保证每个 Skill 可独立安装
- **中文**：所有内容用中文
- **补丁置换**：修事故往热路径（`scripts/doc-budget.json` 登记的文件）加规则时，同一提交删除或合并等量旧规则；删不动才调高预算，并在对应 `why` 里写明事故来源与为什么这条值得每个用户每章都付。这类补丁规则每个大版本发布前复审一次，已被脚本或 hook 确定性覆盖的删掉
- **按角色计加载量**：agent 实际每次调用要读的文件登记为带 `agent` 字段的预算路径；模板 frontmatter 的 `skills:` 预加载由守卫自动计入，带预加载却没登记路径的模板直接红。每次调用（含每条分支与每组叠加）不超过 `path_ceiling.limit`（35K 去空白字符），豁免只列进 `path_ceiling.exempt` 并写明原因。登记语义：`files` 里写 `文件#小节标题` 只计那一节；`generated` 由拼包脚本运行后计量；`branches` 默认互斥，会在同一次调用里同时发生的写进 `stacking.slots`（每槽至多一条，槽间叠加，守卫枚举取最坏）
- **报告写给作者**：给作者看的报告/消息模板只讲做了什么、发现了什么（附原文）、要作者决定什么、下一步；不写脚本名、字段名、flag、严重度代号和内部编号，由评审把关。

## 提交流程

```
fork → branch → commit → PR → review → merge
```

- 一个 PR 聚焦一个改动
- commit message 用中文，格式：`类型: 简短描述`
- 类型：`feat`（新增）/ `fix`（修复）/ `docs`（文档）/ `refactor`（重构）

## 版本锚点

`agents_version` 在 release 时取上一个发布 tag 的值加 1；开发分支已提前使用该目标值时保持不变，不随 PR 合并次数累加。发布前核对 `scripts/current-contract.json`、部署提示与生成模板的一致性（`setup_skill_version` / `agents_version` 由 `lint-repo.py --only contracts` 守卫）。

## OpenCode 模板同步

本项目只支持 OpenCode 2.x（npm 包 `@opencode/cli`；停在 1.x 的 `opencode-ai` 不支持，story-setup 部署前按版本拦截）。OpenCode 的 agent 模板和项目指令模板由 `scripts/sync-opencode.py` 从真源模板生成。

### 何时需要同步

当你修改了以下文件后，需要运行同步脚本：

- `skills/story-setup/references/templates/agents/*.md`（agent 定义）
- `skills/story-setup/references/templates/CLAUDE.md.tmpl`（项目指令模板）

### 同步步骤

```bash
python3 scripts/sync-opencode.py
python3 scripts/sync-opencode.py --check  # 可选：只校验，不改文件
bash scripts/check-opencode-adapter.sh
bash scripts/test-opencode-cli-e2e.sh  # 可选：需要本机已安装 OpenCode 2.x（npm i -g @opencode/cli）
```

权限从真源模板的 `tools` / `disallowedTools` 推导，禁止项先从声明工具中移除，不按 agent 名字特判。映射边界：

- 生成器支持行内数组（如 `[Read, Glob, Grep]`，项可加成对引号），不支持逗号分隔字符串。未知或不支持的工具在发布生成文件前报错。
- OpenCode 2.x 支持 Read、Glob、Grep、Write、Edit、Bash，生成原生 `permissions:` 规则列表（`action`/`resource`/`effect`，Bash 对应 action `shell`）。显式 `tools` 先写 `*` 的 deny 规则，再开放声明的能力，未声明的 shell、委派、MCP 等保持禁止；缺省 `tools` 才继承。OpenCode 取最后一条命中的规则，列表顺序即优先级。Read/Glob/Grep 独立映射，空列表生成全禁用配置。Write 或 Edit 任一有效都会开放聚合 `edit` 权限（write/edit/patch），无法保留这几个编辑工具之间的限制；Write 本身也可覆盖文件，并非“只能创建”。

回归命令：`python3 scripts/test-agent-permissions.py`（必须带 `--opencode`，默认即真实 OpenCode 2.x CLI 运行时测试）；用本地 mock 模型（`scripts/opencode-mock-llm.mjs`）验证：每个 agent 实际拿到的工具清单，以及允许/拒绝工具的真实执行，不需要模型账号。

脚本会：
1. 将 `templates/agents/` 下的 agent 模板转换为 opencode 格式，写入 `opencode/agents/`
2. 将 `CLAUDE.md.tmpl` 复制为 `opencode/AGENTS.md.tmpl`，替换其中的路径引用
3. 生成 `opencode/commands/`、`plugin.ts` 等部署资产
4. 输出同步结果摘要；`--check` 只校验不改文件
5. 可选真实 CLI e2e 在临时项目里验证 14 个 skills / slash commands、7 个 agents、`story-hooks.ts` 插件状态为 active，并用 mock 模型在真实运行时验证写正文守卫、写后兜底与压缩前注入

### CI 检测

PR 中如果修改了真源模板文件，CI 会自动检测 opencode 模板是否同步，并额外检查 14 个 command、7 个 agent 的结构以及 `plugin.ts` 的实际守卫/收尾行为。`cli-compat.yml` 安装 `@opencode/cli@latest` 跑真实 CLI e2e 与运行时权限测试。如果 CI 报错，请在本地运行同步脚本和 `bash scripts/check-opencode-adapter.sh`，再提交结果。

### 手动维护的部分

以下文件无法自动生成，需要手动维护：

- `skills/story-setup/references/opencode/plugin.ts` — hooks 逻辑
- `skills/story-setup/references/opencode/commands/` — slash commands

### sync-opencode.py 已知局限

运行同步脚本后需进行以下手动检查：

- **路径解析段**：已由 `fix_path_rules_section()` 自动处理，无需手动修复
- **agent 数量**：确认 `opencode/agents/` 下始终为 7 个文件

### OpenCode 关键兼容性问题

**Glob 不搜索隐藏目录**：opencode 的 Glob 工具不搜索 `.opencode/` 目录，这导致了以下设计决策：

- **agent-references** 部署到 `skills/story-setup/references/agent-references/`（非隐藏），而非 `.opencode/skills/`
- **agent 文件** 仅部署到 `.opencode/agents/`（不复制冗余副本）
- **subagent 检测**：所有 spawn agent 的 skill（story、story-review、story-long-write、story-deslop、story-import、story-long-analyze、story-short-write）只检查 OpenCode 运行时的 canonical 目录 `.opencode/agents/`。

**插件在后台服务里运行**：2.x 由一个后台服务进程服务多个项目，插件里的 `process.cwd()` 不是用户项目；项目根与相对路径起点一律取 `ctx.location.directory`（其 git toplevel）。通过共享 `story_hook_core.js` 完成 `agents_version` 过期提醒与书目发现（自动跳过 `拆文库/` 与 `对标/`）：会话首轮请求前用 `ctx.session.hook("context")` 往主会话 `system` 注入部署状态、当前书目上下文位置、`continuityFindings`（连续性缺口提醒，子代理跳过）及写前暂存的非阻断软提醒（`pendingPreWriteWarnings`，如上一章未提交、上章毒句式或手改状态修订）；压缩前注入用 `ctx.session.hook("compaction")` 往摘要请求的 `system` 追加写作上下文位置。

**其它 hook 差异**：`execute.after` 覆盖 `write`、`edit`、`patch` 与 `shell` 重定向写正文的落盘兜底检测，并在 `shell` 执行 `git commit` 时补齐暂存区 Markdown 角色属性硬编码提醒（与 git 原生 `pre-commit` hook 自动去重）；`session-end` 因 OpenCode 无等价事件暂不支持。

### OpenCode 使用注意事项

- **部署后的 slash command**：2.x 会自动重载 `.opencode/commands/`、agents、插件与配置；若没有出现，运行 `opencode reload`，或退出后执行 `opencode -c` 重新进入。
- **首次部署使用自然语言触发**：新项目中没有 slash command，需要用自然语言触发 story-setup（如「请使用 story-setup skill，帮我部署网文写作环境」）。
- **browser-cdp 长耗时操作可能卡死**：opencode 无后台任务机制，长耗时浏览器操作需用户按 `ESC` 打断（SKILL.md 已内置超时包装指引）。


