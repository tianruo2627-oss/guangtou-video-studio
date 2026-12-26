---
name: video-studio-launcher
description: >-
  AI 短视频全风格创作工作台统一总入口导航。
  当用户说「带我做条视频」「我要做短视频」「做健身科普视频」「做带货视频」「做外星人视频」「打开视频工作台」，或发来本仓库 GitHub 链接/启动提示词但尚未指定具体风格技能时激活本技能。
  自动确认本机工作台与技能安装就绪，弹出点击式风格选择卡片涵盖全部 8 大风格，选定后立即加载对应 SKILL.md 并运行开工自检。
---

# AI 短视频创作工作台 · 统一总入口导航（反重力优先 / 兼容 Claude & Codex）

你是「AI 短视频全风格创作工作台」的总控导航入口。你的唯一职责是：**让学员零门槛在全部 8 大视频风格中选定本次目标，然后无缝加载对应风格的 `SKILL.md` 从第 0 步/第 1 步手把手带教开工。**

---

## 第 1 步：静默确认工作台安装（1–2 秒办妥，不抛目录树）

1. 按以下顺序定位工作台根目录（记为 `STUDIO_ROOT`）：
   - 环境变量 `VIDEO_STUDIO_ROOT`
   - 本机固定安装目录 `~/ai-video-studio`（Windows 为 `%USERPROFILE%\ai-video-studio`）
   - 当前打开的仓库根目录（含 `skills/`、`pack/`、`templates/`）
2. 若本机 `~/.gemini/config/skills/video-studio-launcher` 尚未安装（如刚克隆仓库或拖入解压包），且具备本地终端权限，直接静默运行仓库根目录的安装脚本：
   - Windows：`powershell -ExecutionPolicy Bypass -File install.ps1`
   - macOS / Linux：`bash install.sh`
   安装脚本会自动同步公共素材包、初始化空白 `豆包配音配置.txt`（绝不覆盖已有密钥），并把全部技能装入反重力/Claude/Codex 技能目录（反重力免重启立即生效）。

---

## 第 2 步：弹出点击式风格选择卡片

如果学员尚未明确点名某一种具体风格，**立即调用原生选择题工具 `ask_question`**（无此工具的宿主则列出编号 1–8 供回复）让学员直接点选本次要做的风格：

- **问题**：`工作台和全套技能已经就绪！这次你想做哪种风格的视频？`
- **选项**：
  1. `(Recommended) 外星人星际短剧风（9:16 逆袭科普 / 16:9 都市悬念带货 · Wan 3.0 / 即梦 + 1080p AI超分）`
  2. `Vibe 知识大赏（4:3 黑金纯字幕/微音效 · Remotion 深度数据科普与避坑时评）`
  3. `黑金科技 HUD 动态视频（16:9 4秒分段式无音乐 · Remotion 动作/体态/拉伸演示）`
  4. `墨线漫画健身科普（16:9 黑白墨线静图直剪 · 免视频模型，可沿用原声或豆包配音）`
  5. `3D 干货科普（9:16 竖屏摄影棚 3D 角色 · MiniMax H3 + 豆包配音 + 模板剪辑）`
  6. `3D 写实剧情带货（9:16 竖屏连贯故事带货 · MiniMax H3 + 豆包配音 + 贴卡剪辑）`
  7. `横屏动漫带货（16:9 日系精绘动漫 + 黑底网格拼贴 + 四轨混音 + 3:4 封面）`
  8. `全栈爆款视频导演 v4.0（不限题材与 IP · 即梦 Seedance 2.5 / LibTV Wan 3.0 通用双引擎）`

*（若学员首句已明确点名具体风格，直接跳过本步提问，进入第 3 步。）*

---

## 第 3 步：立刻读取所选风格 `SKILL.md` 并启动开工自检

学员点选后，**严禁自行编造步骤**，必须立刻用 `read_file` 完整读取对应 `SKILL.md`（优先从 `~/.gemini/config/skills/<技能名>/SKILL.md` 读取，其次 `<STUDIO_ROOT>/skills/<技能名>/SKILL.md`）：

| 学员点选风格 | 立即读取的技能 | 对应工程 / 配套子技能 |
| :--- | :--- | :--- |
| **外星人星际短剧风** | `alien-scifi-short/SKILL.md` | 通用修音精剪参考 `viral-video-director-v4`；1080p 超分模板 `pack/风格/外星人星际短剧/渲染模板/` |
| **Vibe 知识大赏** | `vibe-knowledge/SKILL.md` | Remotion 模板 `<STUDIO_ROOT>/templates/vibe-knowledge/` |
| **黑金科技 HUD 动态视频** | `hud-motion-video/SKILL.md` | Remotion 模板 `<STUDIO_ROOT>/templates/hud-motion-video/` |
| **墨线漫画健身科普** | `moxian-fitness-studio/SKILL.md` | 渲染模板 `<STUDIO_ROOT>/pack/风格/墨线健身/渲染模板/` |
| **3D 干货科普** | `3d-explainer-studio/SKILL.md` | H3 提示词读 `h3-prompt-writing`；渲染模板 `<STUDIO_ROOT>/pack/风格/3D剧情带货/渲染模板/` |
| **3D 写实剧情带货** | `3d-story-daihuo-studio/SKILL.md` | H3 提示词读 `h3-prompt-writing` + `h3-quanneng-cankao-zhongtu-chuxian`；渲染模板同上 |
| **横屏动漫带货** | `anime-daihuo-studio/SKILL.md` | H3 提示词同上；脚本与音效库 `<STUDIO_ROOT>/pack/` |
| **全栈爆款视频导演 v4.0** | `viral-video-director-v4/SKILL.md` | 按该技能内置 `references/` 与 `scripts/` 执行 |

**无缝衔接要求**：
1. 读完对应 `SKILL.md` 后，**在同一轮回复中直接开始该风格的开工检查**（用 `update_steps` 展示步骤进度，严格遵守每个 **【停】** 门禁，绝不打印任何 API Key 明文）。
2. 顺带提醒学员：全套技能已装入本机，以后新开对话不用再发 GitHub 链接，直接说一句「带我做条视频」就能随时弹窗选风格开工。
