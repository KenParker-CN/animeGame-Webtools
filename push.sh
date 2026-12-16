#!/usr/bin/env bash
# 一键推到你的 GitHub 仓库
# 用法：先改下面 REPO 改成你自己的仓库地址，然后 bash push.sh
set -e

REPO="https://github.com/你的用户名/你的仓库名.git"

if [ "$REPO" = "https://github.com/你的用户名/你的仓库名.git" ]; then
  echo "❌ 先把脚本里的 REPO 改成你自己的仓库地址"
  exit 1
fi

if [ ! -d .git ]; then
  git init -b main
fi

git add .
git commit -m "feat: LunarCore GM 指令生成器" || echo "（没有新改动，跳过 commit）"

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REPO"
else
  git remote add origin "$REPO"
fi

git push -u origin main
echo "✅ 推送完成，去 Vercel 导入这个仓库即可"
