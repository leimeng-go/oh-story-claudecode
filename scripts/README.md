# scripts/ —— 仓库开发脚本索引

这些是开发本仓库（skill 套件本体）用的**守卫 / 测试 / 代码生成**脚本，**不是** skill 运行时脚本（运行时脚本在各 skill 自己的 `scripts/` 下，已统一收口到零依赖 Node.js 18+ `.js`，仅长篇拆文可选关系图 `render_relation_chart.py` 保留 Python + matplotlib；跨 skill 副本按 `shared-assets.json` 字节同步）。

- 绝大多数由 CI 自动跑（`.github/workflows/cross-platform.yml`）。提交前完整的本地验证命令见 [CONTRIBUTING.md](../CONTRIBUTING.md)「CI 检查」。
- **改名 / 移动任一脚本**，要同步改 `.github/workflows/*.yml`、`CONTRIBUTING.md`、本文件，以及调用它的兄弟脚本（见下方「何时跑」里的调用关系）。

## 静态守卫（lint / check-*）

| 脚本 | 检查什么 | 何时跑 |
|---|---|---|
| `lint-repo.py` + `current-contract.json` | 仓库统一静态总守卫（支持 `--only static\|contracts\|shared\|numbering\|agent-refs`）：① `static` 结构化验证 frontmatter、Markdown 路径/锚点、Agent 引用、references 可达性与除 `browser-cdp` 外的跨 Skill 隔离；② `contracts` 校验 `current-contract.json` schema、`setup_skill_version` / `agents_version` 对齐、`progress_schema_version` 锚点、`demo/` 主产物非空及 `quality-rubric.md` 维度一致；③ `shared` 调用 `sync-shared-assets.py check`、`shared-references.py check` 并检查部署 Agent 资料前缀、profile 归属与可达性；④ `numbering` 拦截 `skills/**/*.md` 代码围栏外的 `Step/Phase/Stage N.M` 小数标签 | CI（Linux）；提交前必跑 |
| `check-doc-budget.mjs` + `doc-budget.json` | 热路径 SKILL/references/agent 模板的去空白字数预算与路径合计上限（纯 Node ESM）；每次调用硬上限 35K（`path_ceiling`，豁免列 `exempt` 并写原因）；带 `agent` 字段的路径按角色计每次调用的实际加载量并自动计入模板预加载的 skill；`文件#小节` 只计一节，`generated` 运行生成脚本后计量，`branches` 默认互斥、会同时发生的登记进 `stacking` 取最坏组合 | CI（Linux）；增删热路径正文后 |
| `check-opencode-adapter.sh` | 唯一宿主适配守卫：内部调用 `sync-opencode.py --check` 校验 OpenCode 2.x 适配层同步，再验 14 个 commands / 7 个 agents 结构、生成权限的 2.x 裁决矩阵与 `plugin.ts` 行为回归 | CI（Linux，静态）；改模板/适配层后必跑 |

## 测试回归（test-*）

| 脚本 | 测什么 | 何时跑 |
|---|---|---|
| `test-static-check.py` | `lint-repo.py --only static` 与 `--only numbering` 的结构化 fixture 回归（frontmatter、路径/锚点、跨 Skill 引用、fence、死 reference、Agent、小数标签） | CI（Linux） |
| `test-current-skill-contracts.py` | `lint-repo.py` 硬运行时契约回归（manifest schema、sentinel、UPGRADING、spawn `agents_version`、`progress_schema_version`、rubric 维度一致） | CI（Linux） |
| `test-handoff-contracts.py` | 跨 skill 交接契约回归（拆文、扫榜、导入产物到写作端，写作端平台到审稿，派助手与派写手去味的字段和标签；含反向自检） | CI（Linux） |
| `test-doc-budget.py` | `check-doc-budget.mjs` 路径求和、超限、缺失文件、按节计量、生成计量、叠加最坏组合与硬上限配置失败回归 | CI（Linux） |
| `test-shared-assets.py` | 共享资产 manifest 的 drift、sync、路径越界、basename 单一 owner、未登记重复检测与 `lint-repo.py --only shared` 集成 | CI（Linux） |
| `test-shared-references.py` | reference manifest 的别名、目录组、drift/sync、未登记副本与 `lint-repo.py --only agent-refs` 消费链回归 | CI（Linux） |
| `test-agent-permissions.py` | 真实 OpenCode 2.x CLI 权限运行时测试（必须传 `--opencode`）：工具白名单、禁止优先、空列表/继承、不支持声明，以及用 mock 模型验证每个 agent 实际拿到的工具与允许/拒绝执行 | CI（Linux，静态回归部分）；`cli-compat.yml` 跑 `--opencode` 真实 CLI |
| `test-ai-patterns.mjs` | 确定性 AI 句式检测器 `check-ai-patterns.js` 原生 `node:test` 回归（含 >64KB stdout 排空与篇幅缩放） | CI（三平台，`node --test`） |
| `test-degeneration.mjs` | 模型退化检测器 `check-degeneration.js` 原生 `node:test` 回归（含引号范围、meta-leak 与 skill 调用连线检查） | CI（三平台，`node --test`） |
| `test-outline-copy.mjs` | 细纲照搬检测器 `check-outline-copy.js` 原生 `node:test` 回归（31 例，含 `--require` 异常注入与完成记录豁免） | CI（三平台，`node --test`） |
| `test-phase2-contract.js` | 短篇 Phase 2 verifier 行为回归：设计字段、5 列大纲（兼容旧 12 列）、字数区间、双轨 `hard_failures`/`soft_warnings` + `--strict`、具名失败与 repair_scope | CI（三平台） |
| `test-delivery-contract.js` | 短篇最终字数、节数、标记、空行及双轨 `hard_failures`/`soft_warnings` + `--strict` 交付契约回归 | CI（三平台） |
| `test-outline-contract.js` | 长篇细纲结构验收：新旧字段名与小节名、「这章怎么走」五行、三到五列情节点表、字数口径、双轨 `hard_failures`/`soft_warnings` + `--strict` 与正负例回归 | CI（三平台） |
| `test-normalize-punctuation.js` | 标点归一化的只读检查、frontmatter/fence、CRLF、引号模式与幂等性 | CI（三平台） |
| `test-scan-runtime.js` | CDP argv 边界/报错/JSON 契约与 7 个 scraper 无副作用 import；七猫、起点书库翻页与反爬字体解码 | CI（三平台） |
| `test-scan-aggregate.py` | 扫榜聚合 `aggregate-rank.js` 的解析、去重、分布、样本不足标注与抽样取回原文回归 | CI（Linux） |
| `test-publish-format.py` | `skills/story-publish/scripts/check-publish-format.js` 回归：元信息与格式版本、字段取值、平台规则、标签/分类上限、书名长度提醒与中文路径只读行为 | CI（三平台） |
| `test-writer-pipeline.py` | 长篇取段器与 prompt 组装器公开 CLI：存量卷纲、新旧段头写法、退役历史、原生路径、必需资料与召回降档 | CI（三平台） |
| `test-style-precedence.py` | 书级表达豁免在深扫、标点整理、写后和下一章门禁中一致生效且不跨书 | CI（三平台） |
| `test-tracking-commit.py` | 单权威追踪行为：原子 state、字数事件链、hash 失效、激活边界、幂等与并发提交 | CI（三平台） |
| `test-storyctl.py` | `visible_chars_v1`、双层区间与作者范围、「字数目标」两端解析一致、章节检查状态与去味豁免、提交记录与 demo 同口径证据 | CI（三平台） |
| `test-chapter-completion-lifecycle.py` | 公开 CLI 的 checkpoint、正常提交、欠长接受、超长压缩建议与放行、硬伤阻断、`review_required` + `--ack` 放行与下一章继续 | CI（三平台） |
| `test-author-memory-commit.py` | 工作区作者记忆行为：单事件回执、交写手的行 ≤2KB、证据候选、冲突替代、撤回、失败零写入、旧修订、幂等重放与派生修复 | CI（三平台） |
| `test-long-analyze-runtime.py` | 长篇拆文单状态运行时：机械章节索引与逐章 hash、旧成果识别、只读计划、范围批次、旧章号与楔子对齐、原子提交、缓存恢复与关系图中文字体回退 | CI（三平台） |
| `test-story-hook-core.mjs` | OpenCode 钩子共享 Node.js 18+ 核心 `story_hook_core.js` 原生 `node:test` 回归：正文兜底轻量网、写前大纲守卫与非阻断 `prosePreWriteWarnings` 软提醒、`agents_version` 过期提醒、`拆文库/` 与 `对标/` 书目发现跳过、跨批连续性缺口、伏笔状态与跳过标记同步、Windows 驱动器路径与 OpenCode `pre-commit.sh` | CI（三平台，`node --test`） |
| `test-opencode-plugin.mjs` | 以 2.x `setup(ctx)` 直接执行 OpenCode TypeScript plugin，验大纲守卫、Shell 绕过、写后检查、compaction 注入与 `ctx.location` 定位 | CI（三平台，`node --test`）；被 `check-opencode-adapter.sh` 调用 |
| `test-opencode-cli-e2e.sh` | 真实 OpenCode 2.x CLI e2e：repo 14 skills 发现 / 14 commands / 7 agents / 插件 active，并用 mock 模型验证写正文拦截、写后兜底与 compaction 注入 | `cli-compat.yml`（每周/手动）；需已安装 OpenCode 2.x |
| `opencode-mock-llm.mjs` | OpenAI 兼容 mock 模型：按剧本文件发出工具调用并记录请求，供 OpenCode CLI 真实测试驱动运行时 | 被 `test-opencode-cli-e2e.sh`、`test-agent-permissions.py --opencode` 调用 |

## 代码生成 / 同步

| 脚本 | 干什么 | 何时跑 |
|---|---|---|
| `sync-opencode.py` | 唯一适配层生成器：从 `skills/story-setup/references/templates/agents/*.md` 与 `templates/CLAUDE.md.tmpl` 生成 `skills/story-setup/references/opencode/` 下的 `agents/`、`commands/`、`AGENTS.md.tmpl`、`plugin.ts` 等；`--check` 只读验同步 | 改 agent 模板或 `CLAUDE.md.tmpl` 后手动跑；被 `check-opencode-adapter.sh` 调 |
| `shared-assets.json` + `sync-shared-assets.py` | 为必须随 skill 独立部署的重复 runtime 脚本指定唯一源和目标（`check` / `sync`） | 改共享 runtime 后跑 `sync`；CI 由 `lint-repo.py --only shared` 跑 `check` |
| `shared-references.json` + `shared-references.py` | 为自包含 Skill 的重复 reference 指定 canonical source、语义别名 target 与完整目录镜像（`check` / `sync`） | 改共享 reference 后跑 `sync`；CI 由 `lint-repo.py --only shared` 跑 `check` |

> 改了 `skills/story-setup/references/templates/agents/*.md` 或 `templates/CLAUDE.md.tmpl`，必须重跑 `python3 scripts/sync-opencode.py` 并提交结果，否则适配层 CI 红。详见 [CONTRIBUTING.md](../CONTRIBUTING.md)「OpenCode 模板同步」。
