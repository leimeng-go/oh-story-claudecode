# 升级指南（OpenCode）

## 当前版本

助手版本 47（v0.13.0）。已有项目更新技能包后，在项目根重跑 `/story-setup`，再新开会话。

- `setup_skill_version: 1.3.15`
- `agents_version: 47`

`.story-deployed` 字段不全，或 `agents_version` 不是整数、低于 47，都算待更新，重跑 story-setup 即可。项目里的 `agents_version` 大于 47，说明本机技能包比项目旧：先更新技能包，不要用旧包覆盖。各版本改了什么见仓库根目录 `CHANGELOG.md`。

## 升级步骤

1. 更新技能包。
2. 在写作项目根重跑 `/story-setup`。
3. 新开 OpenCode 会话，让新的助手、命令与插件生效。
4. 正在写的长篇：确认每本书有 `追踪/_tracking-state.json`。没有就按下方「追踪模型迁移」重建，否则写下一章会被拦。
5. 拆文成果或细纲不满足当前格式时，按检查提示定点补齐，不因单项缺口整本重拆。

> 旧项目若 sentinel 里残留其他宿主的 `target_cli` 历史值，重跑时会被忽略，本次固定按 OpenCode 刷新。

## 追踪模型迁移

如果一本书缺 `追踪/_tracking-state.json`：

| 缺 `_tracking-state.json` 但已有正文 | 日更停止；OpenCode 写正文会被插件拦下 |
| --- | --- |
| 重建办法 | 用 `/story-import` 或按 story-long-write 的追踪初始化流程重建单权威状态后再续写 |

5. 重新运行 `/story-setup` 并新开会话，让当前助手模板生效。
