---
name: codex-image-bridge
description: 通过本机 Codex 内置 image_gen 工具生成或编辑图片（免 OPENAI_API_KEY，直接复用 Codex 账号订阅额度）。当用户要求“用 Codex 画图/出图/生图/改图”，或需要调用 Codex 图片生成能力时激活本技能。
---

# Codex Image Bridge（本机 Codex 生图桥接技能）

本技能通过本机 Codex Desktop 自带的 `codex.exe`（非交互 `codex exec` 模式）调用 Codex 内置 `image_gen` 工具，无需 `OPENAI_API_KEY`，直接复用用户已登录的 Codex 订阅额度，并自动将新生成的图片从 `%USERPROFILE%\.codex\generated_images` 复制到指定的目标路径。

## 何时使用
- 用户明确要求“用 Codex 生成图片 / 用 Codex 改图 / 调用 Codex 出图能力”。
- 需要利用 Codex / GPT Image 风格（如中文海报文字排版、参考图编辑、透明底抠图）且复用 Codex 订阅额度。

## 调用方式

使用 `run_command` 调用封装脚本（PowerShell 5.1 需加 `-ExecutionPolicy Bypass`）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\skills\codex-image-bridge\scripts\codex_image.ps1" `
  -Prompt "<详细的中文或英文生图/改图提示词>" `
  -OutPath "<目标输出图片绝对路径，如 D:\project\hero.png>"
```

### 可选参数
- `-ReferenceImages @("C:\path\ref1.png", "C:\path\ref2.png")`：传入一张或多张参考图/待编辑原图（通过 `codex exec -i` 原生附加）。
- `-AspectNote "9:16 竖屏"` 或 `"16:9 横屏"`：补充画幅/构图要求。
- `-TransparentBackground`：要求生成真正透明背景（保留 Alpha 通道的 PNG）。

## 执行规范
1. **单图超时设置**：`codex exec` 生图通常需要 20–90 秒，调用 `run_command` 时建议设 `WaitMsBeforeAsync: 10000` 并配 `NotificationTimeoutSeconds: 150`。
2. **安全与零污染**：脚本内置 `--ephemeral`（不污染 Codex 桌面端会话列表）与 `-s read-only`（只读沙箱，禁止修改工作区文件），由脚本在执行后自动搬运新图到 `-OutPath`。
3. **交付前验图**：图片落盘后，使用 `read_file` 查看 `-OutPath` 确认画面、文字、构图符合要求，再向用户交付并附上可点击的文件链接。
4. **异常处理**：
   - 若提示未登录或认证过期，请用户先打开 Codex 桌面端重新登录账号。
   - 若本机同时未安装 Codex 桌面端与全局 CLI，请提示安装 Codex 桌面端或运行 `npm.cmd install -g @openai/codex`。
