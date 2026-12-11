---
name: x-sponsorship-hunter
description: BOT 07 Sponsorship Hunter —— 每周找出赛道里在给创作者付费的品牌：追踪赞助和带货帖、新品发布，以及背后的代理机构，给出品牌清单、该联系谁和私信草稿。每周一跑；用户问"有哪些品牌在投放""找商单"时也用。
---

# BOT 07 · Sponsorship Hunter：找愿意付钱的品牌

**产出**：`out/weekly/<YYYY>-W<周数>-sponsors.md`；更新 `data/sponsors.csv`；私信草稿放进 `drafts/queue.md`（**只起草，不发送**）。
**读请求预算**：≤ 20 次。只读。

## 步骤

1. 读 `config/account.md`（赛道、报价、发帖语言）、`config/watchlists.md`（赛道关键词、商务关键词）、`data/sponsors.csv`、`data/metrics.csv`。
2. **搜付费合作帖**（`x_search_tweets` 最多 6 次，`filter` 用 `top`，`limit` 30，查询加 `since:<7 天前的日期>`），和赛道关键词组合着搜：
   - 英文：`#ad`、`#sponsored`、`"paid partnership"`、`"sponsored by"`、`"in partnership with"`、`"thanks to @"`、`"use code"`
   - 中文：`合作`、`赞助`、`广告`、`恰饭`、`优惠码`
3. **搜新品发布**（最多 3 次）：`"just launched"`、`"launching today"`、`"now live"`、`"正式发布"`、`"上线了"` 加赛道关键词，再加 `min_faves:50`。刚发布的产品最需要创作者帮忙推。
4. 从结果里认出：**品牌**（被 @ 的官方号，或帖子里的产品）、**被付费的创作者**、**代理机构**（帖子里被 @ 的 agency，或创作者简介里写的 "managed by"、"合作请联系"）。
5. 对最有希望的品牌（最多 10 个）用 `x_get_profile` 看简介：有没有写合作邮箱、"DM for partnerships"，或者负责市场的人。**只记录公开写出来的联系方式，不猜邮箱。**
6. 给每个品牌打匹配分（1–5）：跟我的读者重合多少；它付费的创作者跟我体量是否接近；最近是否还在持续投放。
7. 匹配分 ≥ 4 的品牌，各写一条私信或邮件草稿放进 `drafts/queue.md`（类型：私信 或 邮件）。内容：一句话说我是谁、读者是谁，一个具体的合作想法，一个来自 `data/metrics.csv` 的真实数据。不超过 600 字符。
8. 更新 `data/sponsors.csv`：同一品牌只保留一行，更新 last_seen，追加证据链接。
9. 写周报。

## 报告模板

    # Sponsorship Hunter · <YYYY>-W<nn>
    生成于 <时间> · 读请求 <n> 次 · 限流：无

    | 品牌 | 证据 | 付费给了谁 | 代理机构 | 匹配 | 联系谁 / 渠道 |
    |---|---|---|---|---|---|
    …

    ## 本周建议联系（草稿已放进草稿箱）
    1. 品牌 · 为什么现在联系 · 草稿 D-xxxx-xx
