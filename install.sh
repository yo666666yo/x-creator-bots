#!/usr/bin/env bash
# 准备工作区文件，安装固定版本的 XActions，并把它作为 MCP 服务器接进 Claude Code。
# 用法：./install.sh [--no-approval] [--skip-mcp] [--dry-run]
set -euo pipefail

XACTIONS_VERSION="5.0.0"
MIN_NODE="22.19"
APPROVAL=1
SKIP_MCP=0
DRY_RUN=0

usage() {
  cat <<'EOF'
用法：./install.sh [选项]

  --no-approval  关掉 XActions 的审批闸门。默认开着：Claude 调用的每个写操作
                 （发帖、回复、点赞……）都先存成 XActions 草稿，要你在终端运行
                 `xactions drafts approve <编号>` 才真正发出。
  --skip-mcp     不改 Claude Code 的配置，只准备工作区文件和安装 XActions。
  --dry-run      只打印要执行的命令，不真正执行。
  -h, --help     显示这段说明。
EOF
}

for arg in "$@"; do
  case "$arg" in
    --no-approval) APPROVAL=0 ;;
    --skip-mcp) SKIP_MCP=1 ;;
    --dry-run) DRY_RUN=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知选项：$arg" >&2; usage >&2; exit 2 ;;
  esac
done

run() {
  if [ "$DRY_RUN" = 1 ]; then
    printf '    [dry-run]'; printf ' %q' "$@"; printf '\n'
  else
    "$@"
  fi
}

cd "$(dirname "$0")"

# 0. skill 是否齐全：复制或移动文件夹时，很容易漏掉 .claude/ 这个隐藏目录
echo "==> 检查 skill"
missing=""
for s in x-setup x-morning x-publish x-researcher x-news-radar x-hook-lab x-reply-radar \
         x-analytics-coach x-post-mortem x-sponsorship-hunter x-invoice-chaser; do
  [ -f ".claude/skills/$s/SKILL.md" ] || missing="$missing $s"
done
if [ -n "$missing" ]; then
  echo "    缺少这些 skill：${missing# }" >&2
  echo "    多半是复制或移动文件夹时漏掉了隐藏目录 .claude/。把原文件夹里的 .claude/ 一起拷过来，或者重新 git clone。" >&2
  exit 1
fi
echo "    11 个都在"

# 1. 工作区文件：从 templates/ 补齐缺的，不覆盖已有的
echo "==> 准备工作区文件"
created=0
while IFS= read -r f; do
  f="${f#./}"
  if [ ! -e "$f" ]; then
    run mkdir -p "$(dirname "$f")"
    run cp "templates/$f" "$f"
    echo "    新建 $f"
    created=1
  fi
done < <(cd templates && find . -type f)
[ "$created" = 1 ] || echo "    都已经有了，没有改动"

# 2. Node.js
echo "==> 检查 Node.js（需要 ≥ $MIN_NODE）"
if ! command -v node >/dev/null 2>&1; then
  echo "    没找到 Node.js。先从 https://nodejs.org 装一个 LTS 版本，再重新运行。" >&2
  exit 1
fi
if ! node -e '
  const [a, b] = process.versions.node.split(".").map(Number);
  const [x, y] = process.argv[1].split(".").map(Number);
  process.exit(a > x || (a === x && b >= y) ? 0 : 1);
' "$MIN_NODE"; then
  echo "    Node.js 版本太旧（$(node -v)），XActions 需要 ≥ $MIN_NODE。" >&2
  exit 1
fi
echo "    $(node -v)"

# 3. XActions（固定版本，不跟着 latest 自动升级）
echo "==> 安装 XActions $XACTIONS_VERSION"
installed="$(npm ls -g --depth=0 --json 2>/dev/null | node -e '
  let s = "";
  process.stdin.on("data", d => (s += d)).on("end", () => {
    try { console.log(JSON.parse(s).dependencies.xactions.version); } catch { console.log(""); }
  });
')"
if [ "$installed" = "$XACTIONS_VERSION" ]; then
  echo "    已经装好了"
else
  run npm install -g "xactions@$XACTIONS_VERSION" --no-fund --no-audit
fi
NODE_PATH_BIN="$(command -v node)"
SERVER="$(npm root -g)/xactions/src/mcp/server.js"
XA_CLI="$(npm prefix -g)/bin/xactions"
command -v xactions >/dev/null 2>&1 && XA_CLI="xactions"

# 4. 接进 Claude Code（用户级配置，所有会话和定时任务都能用）
MCP_ARGS=(mcp add -s user xactions
  -e "PATH=$(dirname "$NODE_PATH_BIN"):/usr/bin:/bin:/usr/sbin:/sbin"
  -e XACTIONS_MCP_PRESET=full
  -e "XACTIONS_MCP_REQUIRE_APPROVAL=$APPROVAL"
  -- "$NODE_PATH_BIN" "$SERVER")
if [ "$SKIP_MCP" = 1 ]; then
  echo "==> 跳过 Claude Code 配置（--skip-mcp）"
else
  echo "==> 把 XActions 接进 Claude Code"
  if ! command -v claude >/dev/null 2>&1; then
    echo "    没找到 claude 命令。请手动运行下面这条（也可以把它交给 Claude Code 帮你执行）："
    printf '      claude'; printf ' %q' "${MCP_ARGS[@]}"; printf '\n'
  elif claude mcp get xactions >/dev/null 2>&1; then
    echo "    Claude Code 里已经有名为 xactions 的 MCP 服务器，跳过。"
    echo "    想按这次的选项重新配置，先运行：claude mcp remove xactions -s user"
  else
    run claude "${MCP_ARGS[@]}"
  fi
fi

# 5. 下一步
if [ "$APPROVAL" = 1 ]; then
  gate="开：写操作先存成 XActions 草稿，用 $XA_CLI drafts approve <编号> 放行"
else
  gate="关：/x-publish 会直接发出"
fi
cat <<EOF

完成。审批闸门：$gate

接下来：
  1. 在浏览器里登录 X，然后在终端运行（不用 Chrome 就换成 edge / brave / arc / firefox）：
       $XA_CLI login --from-browser chrome
  2. 在这个文件夹里打开 Claude Code，输入 /x-setup
EOF
