# AI 短视频全风格创作工作台（AI 协作总规范）

本仓库为 **AI 短视频全风格一站式创作工作台**，优先适配 **反重力（Antigravity）** 本机端到端一条龙工作流，同时向下兼容 **Claude Code** 与 **Codex**。

## 1. 风格与技能总路由

- **统一总入口（用户未指定具体风格，只说「带我做条视频 / 我要做短视频 / 打开视频工作台」时）**：
  `skills/video-studio-launcher/SKILL.md`（自动弹窗让用户点选下方 8 大风格之一）

| # | 视频风格 | 对应技能路径 | 画幅与核心路线 |
| :-: | :--- | :--- | :--- |
| 1 | **外星人星际短剧风** | `skills/alien-scifi-short/SKILL.md` | 9:16 逆袭科普 / 16:9 都市悬念带货 · Wan 3.0 / 即梦 + 1080p AI 超分 |
| 2 | **Vibe 知识大赏** | `skills/vibe-knowledge/SKILL.md` | 4:3 (`1440×1080`) · Remotion + 5 大动画素材库 · 纯字幕/微音效数据科普 |
| 3 | **黑金科技 HUD 动态视频** | `skills/hud-motion-video/SKILL.md` | 16:9 (`1920×1080`) · Remotion · 4 秒分段式无音乐动作/体态/拉伸演示 |
| 4 | **墨线漫画健身科普** | `skills/moxian-fitness-studio/SKILL.md` | 16:9 (`1920×1080`) · 黑白硬墨线静图代码合成（免视频模型） |
| 5 | **3D 干货科普** | `skills/3d-explainer-studio/SKILL.md` | 9:16 (`1080×1920`) · 3D 摄影棚角色 · MiniMax H3 + 豆包配音 |
| 6 | **3D 写实剧情带货** | `skills/3d-story-daihuo-studio/SKILL.md` | 9:16 (`1080×1920`) · 连贯小故事带货 · MiniMax H3 + 豆包配音 |
| 7 | **横屏动漫带货** | `skills/anime-daihuo-studio/SKILL.md` | 16:9 (`1280×720`) · 日系精绘动漫 + 黑底网格拼贴 + 四轨混音 + 3:4 封面 |
| 8 | **全栈爆款视频导演 v4.0** | `skills/viral-video-director-v4/SKILL.md` | 16:9 / 9:16 · 不限题材与 IP · 即梦 Seedance 2.5 + LibTV Wan 3.0 双引擎 |

- **配套子技能**：
  - `skills/h3-prompt-writing/SKILL.md`、`skills/h3-quanneng-cankao-zhongtu-chuxian/SKILL.md`、`skills/minimax-h3-video-reverse/SKILL.md`
  - `skills/codex-image-bridge/SKILL.md`

## 2. 本机执行与交互铁律
- **原生交互**：需要用户选择风格或方案时优先用 `ask_question`；多步执行用 `update_steps` 同步进度；凡标有 **【停】** 的节点必须等待用户明确确认。
- **Windows CLI 规范**：本机 PowerShell 禁用 `.ps1` 执行策略时，`npm` / `npx` 统一用 `npm.cmd` / `npx.cmd`，运行 `.ps1` 脚本用 `powershell -ExecutionPolicy Bypass -File <脚本>`。
- **统一环境自检**：开工前可运行 `powershell -ExecutionPolicy Bypass -File scripts/check-env.ps1`。
- **安全红线**：严禁打开、读取、打印或向 Git 提交 `豆包配音配置.txt` 里的任何 API Key / Token 明文，严禁提交第三方版权音乐或未授权素材。
