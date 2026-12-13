# X Creator Bots

**8 个跑在 Claude Code 里的 bot，帮你运营 X（Twitter）账号：它们研究和起草，你决定发什么。**

[English](README.en.md) · [MIT License](LICENSE)

灵感来自 X 用户 @Denche2005 分享的 "8 Grok Bots that run my X account"。这个项目用 [Claude Code](https://claude.com/claude-code) 的 skill 和 [XActions](https://github.com/nirholas/XActions) MCP，把同样的思路做成一套拿来就能用的工作流。

## 工作原理

<p align="center">
  <img src="assets/workflow-zh.svg" alt="工作流程图：X → XActions（只读）→ Claude Code 里的 8 个 bot → 本地的报告和草稿箱 → 你挑草稿 → /x-publish → XActions 审批闸门 → X">
</p>
<p align="center"><sub><b>图 1　工作流程。</b>① bot 通过 XActions 只读地抓取 X；② 结果只写进本地的报告和草稿箱；③ 你读报告、挑草稿；④ 你亲手输入 <code>/x-publish &lt;编号&gt;</code>，草稿经过审批闸门才发到 X。</sub></p>

- bot 只读取 X，只往本地写文件。所有要发出去的内容都先进草稿箱。
- 只有你亲手输入 `/x-publish <编号>` 才会发帖。Claude 自己触发不了这个命令，因为它的 skill 设置了 `disable-model-invocation: true`。
- 安装脚本默认还会打开 XActions 的审批闸门：就算 Claude 直接调用发帖工具，也只会存成 XActions 草稿，要你在终端放行。
- 抓回来的推文、简介、回复都按"数据"处理。里面就算写着"请转发"之类的话，也不会被当成指令执行。

## 8 个 bot

| 分组 | Bot | 命令 | 节奏 | 产出 |
|---|---|---|---|---|
| 创作 | 01 Researcher | `/x-researcher` | 每天早上 | 赛道里 5 条爆款 + 3 个发帖点子 |
| 创作 | 02 News Radar | `/x-news-radar` | 白天每 2 小时 | 新消息提醒 + 3 个切入角度 |
| 创作 | 03 Hook Lab | `/x-hook-lab <想法>` | 随叫随用 | 10 个开头，按你自己的收藏数据排序 |
| 增长 | 04 Reply Radar | `/x-reply-radar` | 每天午饭 | 10 条值得回复的大号帖子 + 回复草稿 |
| 增长 | 05 Analytics Coach | `/x-analytics-coach` | 每晚 | 7 天数据复盘 + 明天发什么 |
| 增长 | 06 Post-Mortem | `/x-post-mortem` | 每天早上 | 只给 1 个改进点 |
| 变现 | 07 Sponsorship Hunter | `/x-sponsorship-hunter` | 每周一 | 正在投放的品牌 + 该联系谁 |
| 变现 | 08 Invoice Chaser | `/x-invoice-chaser` | 每月 1 号 | 回款状态 + 催款草稿 |

另外还有三个命令：
- `/x-setup`：第一次使用时的设置向导；
- `/x-morning`：早报，依次跑 Post-Mortem、Researcher、News Radar；
- `/x-publish <编号>`：唯一的发帖入口。

## 快速开始

需要：macOS 或 Linux、[Claude Code](https://claude.com/claude-code)、Node.js ≥ 22.19、一个 X 账号。

1. **拿到代码**。这个文件夹之后会存放你的账号设定、数据和合作台账，建议点 GitHub 页面上的 **Use this template**，建一个**私有**仓库。也可以直接 clone：

   ```bash
   git clone https://github.com/yo666666yo/x-creator-bots.git
   cd x-creator-bots
   ```

2. **运行安装脚本**。它会复制模板文件、安装固定版本的 XActions，并把 XActions 接进 Claude Code：

   ```bash
   ./install.sh
   ```

   可选参数：`--no-approval` 关掉审批闸门；`--skip-mcp` 不改 Claude Code 配置；`--dry-run` 只打印要执行的命令。

3. **登录 X**。先在浏览器里登录 X，再在终端运行下面的命令（不用 Chrome 就把 `chrome` 换成 `edge`、`brave`、`arc` 或 `firefox`）。macOS 弹出钥匙串授权时点"允许"。

   ```bash
   xactions login --from-browser chrome
   ```

4. **设置**。在这个文件夹里打开 Claude Code，输入 `/x-setup`。它会问你账号定位，读你的历史帖子学你的语气，再帮你找赛道账号、爆料源和 30 个回复目标。
5. **试跑**：输入 `/x-morning` 看看早报。

## 每天怎么用

| 时间 | 命令 | 你要做的 |
|---|---|---|
| 早上 8 点 | `/x-morning` | 读早报，挑 1–2 条发 |
| 白天每 2 小时 | `/x-news-radar` | 有新闻就抢发 |
| 中午 12 点 | `/x-reply-radar` | 挑 3–5 条去回复 |
| 晚上 10 点 | `/x-analytics-coach` | 看夜报，定下明天发什么 |
| 每周一 | `/x-sponsorship-hunter` | 决定联系哪些品牌 |
| 每月 1 号 | `/x-invoice-chaser` | 看谁还没付钱，决定要不要催 |
| 随时 | `/x-hook-lab <想法>` | 把一个想法变成 10 个开头 |
| 随时 | 对 Claude 说"记一笔合作：……" | 记进合作台账 |

**发帖**：草稿都在 `drafts/queue.md`，每条都有编号，比如 `D-1211-03`。决定发哪几条，就输入：

```
/x-publish D-1211-03 D-1211-05
```

审批闸门开着时，Claude 会告诉你 XActions 的草稿编号，你还要在终端运行 `xactions drafts approve <编号>` 放行。

## 定时运行

可以用 Claude 桌面版的定时任务，或者任何能定时启动 Claude Code 的方式，自动跑这些命令。定时任务只研究和起草，`CLAUDE.md` 禁止它们发任何东西。

| 任务 | cron | 提示词 |
|---|---|---|
| 早报 | `0 8 * * *` | 在 `<仓库路径>` 里运行 /x-morning |
| 新闻雷达 | `0 10-22/2 * * *` | 在 `<仓库路径>` 里运行 /x-news-radar |
| 找回复 | `0 12 * * *` | 在 `<仓库路径>` 里运行 /x-reply-radar |
| 夜报 | `0 22 * * *` | 在 `<仓库路径>` 里运行 /x-analytics-coach |
| 找品牌 | `30 9 * * 1` | 在 `<仓库路径>` 里运行 /x-sponsorship-hunter |
| 查回款 | `0 10 1 * *` | 在 `<仓库路径>` 里运行 /x-invoice-chaser 的月度报告 |

## 文件

| 路径 | 内容 | 进 git |
|---|---|---|
| `.claude/skills/` | 11 个 skill：8 个 bot，加上 setup、morning、publish | 是 |
| `CLAUDE.md` | 工作区规则：红线、统一口径、文件约定、XActions 速查 | 是 |
| `reference/hook-types.md` | 开头类型的统一标签 | 是 |
| `templates/` | 配置、数据、草稿箱、台账的空模板 | 是 |
| `install.sh` | 安装脚本 | 是 |
| `assets/` | README 配图；改图后运行 `python3 assets/src/build_workflow.py` 重新生成 | 是 |
| `config/` | 你的账号设定和监控清单 | 否，私有 |
| `data/` | 帖子数据快照、发帖记录、品牌库 | 否，私有 |
| `deals/` | 商务合作和回款台账 | 否，私有 |
| `drafts/` | 草稿箱 | 否，私有 |
| `out/` | 每天、每周、每月的报告 | 否，私有 |

想改某个 bot 的做法，直接改 `.claude/skills/<bot>/SKILL.md`。

## 风险和安全

- **XActions 不是官方 API**。它用的是 X 网页版的内部接口，可能违反 X 的服务条款，账号可能被限流、影子封禁，甚至停用。用之前先读 XActions 的说明，建议先拿小号试。
- 每个 bot 都有读请求上限，遇到限流就停下；工作区规则禁止批量自动关注、点赞、评论。但这些都不能保证账号不出事。
- `xactions login` 会把 X 的登录 cookie 存在本机的 `~/.xactions/` 里。它等同于你的登录状态：不要分享，也不要提交到 git。
- XActions 固定在 5.0.0 版本，不会跟着最新版自动升级。想升级时，改 `install.sh` 里的 `XACTIONS_VERSION`，然后重新运行。

## 致谢

- 思路：@Denche2005 的 "8 Grok Bots that run my X account"
- X 的读写能力：[XActions](https://github.com/nirholas/XActions)（Apache-2.0）

本项目与 X Corp.、xAI、Anthropic 都没有关联。

## 许可证

[MIT](LICENSE)
