---
name: x-setup
description: 第一次使用时的设置向导：问清账号定位，读自己的历史帖子学语气，自动找候选的赛道账号、爆料源和 30 个回复目标，填好 config/account.md 和 config/watchlists.md。用户说"初始化""帮我设置"，或者配置还是空模板时使用。
---

# 设置向导

**读请求预算**：≤ 40 次。只读。

## 0. 准备工作区文件

`config/`、`data/`、`deals/`、`drafts/` 里缺文件时，从 `templates/` 补齐：只补缺的，不覆盖已有的。

    cp -Rn templates/. .

## 1. 确认 XActions 能用

用 `x_get_profile` 查一个公开账号（例如 @X）。
- 工具不存在：XActions MCP 没装或没加载。告诉用户先运行仓库里的 `./install.sh`，再新开一个 Claude Code 会话，然后停下。
- 能查到：继续。后面查自己的账号时如果报错说没有登录或者 session 失效，就停下，告诉用户先在浏览器里登录 X，再在终端运行下面这条命令（它会从本机浏览器读取 X 的登录 cookie；由用户自己运行，Claude 不碰 cookie），登录后新开一个会话：

      xactions login --from-browser chrome

  - 不用 Chrome 就把 `chrome` 换成 `edge`、`brave`、`arc` 或 `firefox`；不写浏览器时默认读 Firefox。
  - 提示找不到 `xactions` 命令：说明 Node 的全局 bin 目录不在 PATH 里，可以改用 `"$(npm prefix -g)/bin/xactions" login --from-browser chrome`。

## 2. 问用户（一次问完，每项都可以跳过）

1. X 账号 @handle
2. 赛道（一句话）和目标读者
3. 发帖语言；报告想用什么语言看；有没有 X Premium；时区
4. 3–5 个内容支柱
5. 想要的语气（也可以举一个你喜欢的账号）
6. 本季度目标；每天能花多少时间在 X 上
7. 商务报价（没有就空着）
8. 新闻提醒要不要发到飞书（需要已经配好 feishu-notify）

## 3. 从历史帖子学

- `x_get_profile` 取自己的粉丝数；`x_get_tweets`（`limit` 50）取自己最近 50 条。
- 按互动分挑最好的 3 条，填进 account.md 的"我写得好的 3 条帖子"；再总结语气特点（句子长短、用词、emoji、排版）写进"语气"。
- 把这些帖子按 Analytics Coach 的格式写进 `data/metrics.csv`，作为第一批历史数据。

## 4. 找候选账号（最多 30 次）

- 用赛道关键词 `x_search_tweets` 搜，查询加 `min_faves:200 -filter:replies`，收集高互动帖子的作者。
- 对候选作者 `x_get_profile`，拿粉丝数和简介。
- 分三组列给用户挑：
  - **赛道账号**（10–15 个）：持续产出、互动高的同行；
  - **爆料源**（5–10 个）：官方号、记者、一手消息源；
  - **回复目标**（30 个）：粉丝数是你的 2–10 倍。你的粉丝少于 1000 时改用 2 千到 2 万这个区间，不然挑出来的全是小号。
- 再从这些帖子里提炼 5–10 个**赛道关键词**和 3–5 个**商务关键词**。

## 5. 写配置

把用户确认过的内容写进 `config/account.md` 和 `config/watchlists.md`，保留文件原有的标题结构。最后告诉用户配置好了，可以先试 `/x-morning`。
