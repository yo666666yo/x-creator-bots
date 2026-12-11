---
name: x-morning
description: 早报：依次运行 Post-Mortem（1 个改进点）、Researcher（5 条爆款 + 3 个点子）、News Radar（隔夜新闻），汇总成一份一屏能读完的早报。每天早上跑；用户说"早报""今天怎么安排"时使用。
---

# 早报

依次执行下面三个 bot，每个都按它自己的 SKILL.md 完整做完（各写各的报告，各守各的读请求预算）：

1. `.claude/skills/x-post-mortem/SKILL.md`
2. `.claude/skills/x-researcher/SKILL.md`
3. `.claude/skills/x-news-radar/SKILL.md`（这次把时间窗放宽到 12 小时，覆盖整个晚上）

任何一步遇到限流就停在那一步，后面的不再跑，并在早报里写明。

然后写 `out/<今天>/morning.md`：

    # 早报 · <日期>
    生成于 <时间> · 三个 bot 共用读请求 <n> 次 · 限流：无

    ## 今天只改一件事
    （Post-Mortem 的改进点，一句话）

    ## 赛道里在火的
    （5 条爆款，每条一行：@作者 · 基线的几倍 · 一句话为什么爆）

    ## 隔夜新闻
    （每条一行；标出最值得抢发的那条）

    ## 今天可以发的
    （Researcher 的 3 个点子；草稿箱里所有"待定"草稿的编号和第一句）

    ## 等你决定
    草稿箱里有 <n> 条待定。要发哪条，输入 `/x-publish <编号>`。

最后在对话里把早报全文贴出来。
