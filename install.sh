#!/usr/bin/env bash
# AI 短视频全风格创作工作台 · macOS / Linux 一键安装脚本
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"
STUDIO_HOME="$HOME/ai-video-studio"

if [ ! -d "$SKILLS_SRC" ]; then
  echo "未找到 skills 目录：$SKILLS_SRC" >&2
  exit 1
fi

echo "=== 1/3 安装全套 AI 技能 ==="
install_to_dir() {
  local label="$1"
  local target="$2"
  mkdir -p "$target"
  local count=0
  for d in "$SKILLS_SRC"/*/; do
    [ -d "$d" ] || continue
    local name
    name="$(basename "$d")"
    rm -rf "$target/$name"
    cp -R "$d" "$target/$name"
    count=$((count + 1))
  done
  echo "[OK] 已安装 $count 个技能到 $label：$target"
}

install_to_dir "反重力 (Antigravity)" "$HOME/.gemini/config/skills"
install_to_dir "Claude Code" "$HOME/.claude/skills"
CODEX_ROOT="${CODEX_HOME:-$HOME/.codex}"
if [ -d "$CODEX_ROOT" ]; then
  install_to_dir "Codex" "$CODEX_ROOT/skills"
fi

echo ""
echo "=== 2/3 同步工作台公共素材包与模板到 $STUDIO_HOME ==="
mkdir -p "$STUDIO_HOME"
if [ "$(cd "$REPO_ROOT" && pwd -P)" != "$(cd "$STUDIO_HOME" && pwd -P)" ]; then
  for sub in pack scripts; do
    if [ -d "$REPO_ROOT/$sub" ]; then
      rm -rf "$STUDIO_HOME/$sub"
      cp -R "$REPO_ROOT/$sub" "$STUDIO_HOME/$sub"
    fi
  done
  mkdir -p "$STUDIO_HOME/templates"
  for proj in "$REPO_ROOT"/templates/*/; do
    [ -d "$proj" ] || continue
    pname="$(basename "$proj")"
    mkdir -p "$STUDIO_HOME/templates/$pname"
    for item in "$proj"*; do
      iname="$(basename "$item")"
      if [ "$iname" = "node_modules" ] || [ "$iname" = "out" ]; then
        continue
      fi
      rm -rf "$STUDIO_HOME/templates/$pname/$iname"
      cp -R "$item" "$STUDIO_HOME/templates/$pname/$iname"
    done
  done
  echo "[OK] 公共素材包与 Remotion 模板已同步至：$STUDIO_HOME"
else
  echo "[SKIP] 当前已在 $STUDIO_HOME 运行，无需重复拷贝。"
fi

echo ""
echo "=== 3/3 初始化豆包配音配置模板（不覆盖已有配置） ==="
TTS_TPL="$STUDIO_HOME/pack/脚本/豆包配音配置.模板.txt"
TTS_DST="$STUDIO_HOME/豆包配音配置.txt"
if [ -f "$TTS_TPL" ] && [ ! -f "$TTS_DST" ]; then
  cp "$TTS_TPL" "$TTS_DST"
  echo "[NEW] 已生成空白豆包配音配置：$TTS_DST"
elif [ -f "$TTS_DST" ]; then
  echo "[KEEP] 检测到已有豆包配音配置，已保留：$TTS_DST"
fi

FIX_TPL="$STUDIO_HOME/pack/脚本/发音修正.模板.txt"
FIX_DST="$STUDIO_HOME/发音修正.txt"
if [ -f "$FIX_TPL" ] && [ ! -f "$FIX_DST" ]; then
  cp "$FIX_TPL" "$FIX_DST"
fi

echo ""
echo "安装全部完成！反重力（Antigravity）免重启立即生效。"
echo "下次新开对话直接发送「带我做条视频」，即可弹窗选择全部 8 大风格开工。"
