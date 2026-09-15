#!/bin/bash
# Restart opencode for 长夜余火 Stage 2 continuation from chapter 814
# This script launches opencode with a clear continuation prompt

cd /home/Ramon/myspace/oh-story-claudecode

# Read boundary lines for chapters 814-820 from _progress.md to include in prompt
grep -A 7 '^| 814' demo/拆文库/长夜余火/_progress.md

echo "--- boundaries fetched ---"

# Start opencode with the continuation prompt
opencode << 'OPROMPT'
你正在继续《长夜余火》Stage 2 逐章摘要任务。

## 当前进度
已完成 813/943 章，最新落盘的是 第813章 第三十九章 雪城。下一批从第814章开始。

## 环境
- 工作目录: /home/Ramon/myspace/oh-story-claudecode
- 原文文件: demo/拆文库/长夜余火/原文/原文.txt
- 输出目录: demo/拆文库/长夜余火/章节/
- 进度追踪: demo/拆文库/长夜余火/_progress.md（断点已更新为813/943）
- 输出契约: demo/拆文库/长夜余火/_chapter-extractor-spec.md
- 样例输出: demo/拆文库/长夜余火/章节/第800章_摘要.md（看最后一章风格）

## 操作说明
1. 每次读 7 章原文行区间（从第814章开始），并发 delegate_task 给 subagent 生成摘要
2. 发起前必须从 _progress.md 的章节边界表 grep 核对原文行区间+标题，禁止凭记忆
3. 每章输出到 demo/拆文库/长夜余火/章节/第N章_摘要.md
4. 检查输出是否符合 _chapter-extractor-spec.md 的契约（硬格式约束、情节点数10-40）
5. 每2-3批更新一次 _progress.md 的分块进度表
6. 空输出/JSON截断等失败章，重试并入下批
7. 注意章节边界表里第775章起为又一新卷，卷内章号重置为"第一章 雪地"开始

## 当前边界
第814章 第四十章 新朋友 | 行区间 87845 | 字数 3165
第815章 第四十一章 来处 | 行区间 87962 | 字数 2758
第816章 第四十二章 柯宁米斯 | 行区间 88053 | 字数 3068
第817章 第四十三章 信念 | 行区间 88133 | 字数 2771
第818章 第四十四章 咖啡馆 | 行区间 88237 | 字数 3093
第819章 第四十五章 幻影？ | 行区间 88339 | 字数 3020
第820章 第四十六章 声音 | 行区间 88454 | 字数 3088

请从第814章开始，每次7章并发处理。先核对边界、发起第一批后汇报进展。
OPROMPT