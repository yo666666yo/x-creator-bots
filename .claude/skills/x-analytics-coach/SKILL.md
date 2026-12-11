---
name: x-analytics-coach
description: BOT 05 Analytics Coach —— 每晚读自己最近 7 天的帖子数据，按收藏和回复排名，跟自己的平均水平比，写一份夜报并给出"明天发什么"。每晚跑；用户问"我最近数据怎么样""明天发什么"时也用。
---

# BOT 05 · Analytics Coach：替你看数据

**产出**：`out/<今天>/analytics.md`；更新 `data/metrics.csv`；1–2 条明天的草稿放进 `drafts/queue.md`。
**读请求预算**：≤ 6 次。只读。

## 步骤

1. 读 `config/account.md`、`reference/hook-types.md`、`data/metrics.csv`。
2. 用 `x_get_profile` 取自己的粉丝数；用 `x_get_tweets`（`limit` 60）取自己最近的帖子。还没覆盖到 7 天前，就用 `limit` 120 再取一次（这个工具不能翻页）。
3. **写快照**：最近 7 天的每条原创帖，往 `data/metrics.csv` 追加一行，snapshot_date 填今天：
   - `hook_type`：按 hook-types.md 的标签给第一句打标；
   - `pillar`：填对应的内容支柱；
   - `text`：正文前 80 个字符；
   - 字段对应：views←`views`，likes←`likes`，replies←`replies`，reposts←`retweets`，bookmarks←`bookmarkCount`，quotes 留空（XActions 不返回）；
   - 工具没返回的字段留空，不要估。
   另外追加一行 `tweet_id=_followers`，`views` 列写当前粉丝数，用来看涨粉趋势。
4. **算数**（每条帖子用它最新的快照）：
   - 最近 7 天内按收藏、按回复各排一次名；
   - 跟最近 30 天的平均比：每条帖子的曝光、收藏、回复比平均高或低多少；
   - 本周 7 天对比上一个 7 天：总曝光、总收藏、平均互动率、粉丝变化。
5. **找原因**：表现好的帖子和表现差的帖子各有什么共同点（开头类型、形式、内容支柱、发布时间、长度）。只写数据撑得住的；帖子少于 5 条就直说样本太少。
6. **明天发什么**：给 2–3 个具体计划，包括话题、开头类型、形式、建议发布时间。发布时间优先参考自己数据里表现最好的时段；数据不够时可以调用 `x_best_time_to_post`（算进预算）。把最有把握的 1–2 个写成草稿放进 `drafts/queue.md`。
7. 写报告。

## 报告模板

    # Analytics · <日期>
    生成于 <时间> · 读请求 <n> 次 · 限流：无
    粉丝 <n>（7 天 +<n>）· 7 天曝光 <n>（比上周 +x%）· 7 天收藏 <n>（+x%）

    ## 最近 7 天排名
    | 帖子 | 发布时间 | 曝光 | 收藏 | 回复 | 比平均 | 开头类型 |
    |---|---|---|---|---|---|---|
    …

    ## 什么在起效
    ## 什么没起效
    ## 明天发什么
    1. …（草稿 D-xxxx-xx）
