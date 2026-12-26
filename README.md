# AI 短视频全风格创作工作台（All-in-One Studio）

一套面向学员与创作者的 **AI 短视频全风格可复用工程与 Agent Skills 总仓**，优先适配 **反重力（Antigravity）** 本机端到端一条龙工作流，同时向下兼容 **Claude Code** 与 **Codex**。

下载后只需执行一次安装脚本，以后每次新开对话直接说一句 **「带我做条视频」**，AI 就会弹出点击式风格选单，覆盖从选题查证、IP 设计、分镜出图、视频生成提示词、豆包直连配音，到本地代码渲染、无损修音、1080p AI 超分与双色字幕压制的完整交付闭环。

---

## 一、内置 8 大短视频制作风格总览

| # | 风格名称（Skill） | 适合题材 | 画幅与帧率 | 核心生产路线 | 音频方案 |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | **外星人星际短剧风**<br>`alien-scifi-short` | 自律/健身逆袭科普、营养/都市痛点悬念带货 | **9:16 竖屏** / **16:9 横屏**<br>480P 出片 → 本地升 **1080p** | 从 0 造专属「星际导师 × 地球靶子」双角色 IP + LibTV Wan 3.0 / 即梦 Seedance 2.5 + 本地无损修音 + Real-ESRGAN 1080p AI 超分去水印 + 双色字幕 | 模型原生配音 + 干声锁定 + `-14 LUFS` 标准化 |
| **2** | **Vibe 知识大赏**<br>`vibe-knowledge` | 深度数据科普、成分/价格避坑、专业时评 | **4:3 横屏**<br>`1440×1080` · 30fps | 全网事实查证 → 6 段分镜 → **Remotion 4** + 5 大开源动画库（黑金细颗粒 + 3D/图表动效）→ Contact Sheet 审片 → 母带出片 | 默认**纯字幕静音**（可选 2 大 CC0 微音效库） |
| **3** | **黑金科技 HUD 动态视频**<br>`hud-motion-video` | 动作教学、体态矫正、拉伸/康复演示 | **16:9 横屏**<br>`1920×1080` · 30fps | 动作视频抽帧 → 分步生成纯黑底受力/对比图 → **Remotion 4** 四角对称 HUD 装配 → 默认 **4 秒分段式**独立交付 | 默认**无音乐静音** |
| **4** | **墨线漫画健身科普**<br>`moxian-fitness-studio` | 健身科普、动作教学、双角色漫画演绎 | **16:9 横屏**<br>`1920×1080` · 30fps | 黑白硬墨线静图 + **Python 模板直接合成动效/推拉/转场（免视频模型）** | 支持**沿用参考原声重剪**，或豆包逐句配音 |
| **5** | **3D 干货科普**<br>`3d-explainer-studio` | 健身/知识类干货口播（不卖货） | **9:16 竖屏**<br>`1080×1920` | 干净摄影棚 3D IP 分镜 + **MiniMax H3** 出视频 + Python 模板（钩子标题/数字卡/进度条/字幕） | **豆包直连配音** + 真实音效 |
| **6** | **3D 写实剧情带货**<br>`3d-story-daihuo-studio` | 连贯小故事剧情带货（状态→痛点→产品→蜕变） | **9:16 竖屏**<br>`1080×1920` | 3D 写实连贯剧情分镜 + **MiniMax H3**（含中途产品出现）+ Python 贴卡模板剪辑 | **豆包直连配音** + 音效 + 自备 BGM |
| **7** | **横屏动漫带货**<br>`anime-daihuo-studio` | 日系精绘动漫夸张比喻带货 + 实拍包装展示 | **16:9 横屏**<br>`1280×720` | 有参考拆片 / 无参考直通双模式 + 自然冷暖配色分镜 + **MiniMax H3** + 黑底动态网格多立绘拼贴 + 3:4 抖音封面 | **四轨高燃混音**（人声 + 转场音效 + 保留 H3 原声 + BGM Drop 对齐） |
| **8** | **全栈爆款视频导演 v4.0**<br>`viral-video-director-v4` | 不限题材与 IP（喜剧/科普/健身/商业带货） | **16:9 / 9:16 均可** | 从 0 设计任意原创 IP + **即梦 Seedance 2.5 Flash & LibTV Wan 3.0** 双引擎防坑提示词体检 + 自己修音精剪压字幕 | 模型原生配音 + 局部干声补丁无损修音 |

> 同步内置配套子技能：`video-studio-launcher`（总选单入口）、`h3-prompt-writing`、`h3-quanneng-cankao-zhongtu-chuxian`、`minimax-h3-video-reverse`、`codex-image-bridge`。

---

## 二、学员 1 分钟快速开始（直接复制给 AI 自动装好）

### 方式 A：把下面这段话一字不改发给 反重力（Antigravity）/ Claude Code / Codex

> 将下方 `<你的仓库地址>` 替换为本仓库 GitHub URL 后直接整段发送：

```text
我要使用「AI 短视频全风格创作工作台」做视频（我用的是反重力 Antigravity，也兼容 Claude Code / Codex）。

仓库地址：https://github.com/tianruo2627-oss/guangtou-video-studio

请按下面顺序自己帮我办好，不要让我手动找隐藏目录：

1. 如果我电脑上还没有装好这套工作台和技能，请帮我把仓库拉取到本机（优先 git clone 到 ~/ai-video-studio；如果当前网络访问 GitHub 不通或没装 git，请提醒我在浏览器打开上面链接点击 Code -> Download ZIP，解压后把文件夹拖进对话即可），并运行根目录的安装脚本（Windows 用 powershell -ExecutionPolicy Bypass -File install.ps1，Mac/Linux 用 bash install.sh），把全部 13 个技能装入 ~/.gemini/config/skills（反重力免重启立即生效，同时兼容 Claude/Codex）。
2. 装好后读取 skills/video-studio-launcher/SKILL.md，直接弹出风格选择卡片让我点选这次想做的视频风格。
3. 我选定风格后，立刻运行对应环境检查并按所选风格的 SKILL.md 从第 0 步手把手带我做；凡遇到「【停】」的节点必须等我确认后再继续，严禁打印任何 API Key 明文。
```

### 方式 B：以后每次开工（连链接都不用发）
技能装好后，以后新开对话直接输入一句：
> **带我做条视频**

AI 就会自动弹出全部 8 大风格选择卡片；你也可以直接点名，例如：
- `用外星人星际短剧风做一条 30 秒健身自律视频`
- `用 Vibe 知识大赏做一期肌酸科普`
- `用横屏动漫带货做一条鱼油带货视频`

---

## 三、本机环境与按需扩展命令

| 场景 | 所需基础工具 | 一键命令（Windows PowerShell） |
| :--- | :--- | :--- |
| **一键安装全套技能与工作台** | PowerShell / Bash | `powershell -ExecutionPolicy Bypass -File .\install.ps1`（macOS/Linux：`bash ./install.sh`） |
| **统一环境自检** | Python 3.8+ / FFmpeg / Node | `powershell -ExecutionPolicy Bypass -File .\scripts\check-env.ps1` |
| **Python 渲染类依赖**（3D / 墨线 / 动漫 / 外星人） | Python 3.8+、`ffmpeg`、`numpy`、`pillow`、`scipy` | `python -m pip install numpy pillow scipy` |
| **Remotion 类依赖**（Vibe 知识大赏 / 黑金 HUD） | Node.js 18+ | `cd templates\vibe-knowledge; npm.cmd install`<br>`cd templates\hud-motion-video; npm.cmd install` |
| **拉取 4 大开源动画库 + 2 大 CC0 音效库**（可选） | `curl.exe` | `powershell -ExecutionPolicy Bypass -File .\scripts\fetch-remotion-libs.ps1` |
| **下载 Real-ESRGAN 1080p AI 超分器**（外星人可选） | 支持 Vulkan 显卡 | `powershell -ExecutionPolicy Bypass -File .\scripts\download-realesrgan.ps1` |

### 豆包配音配置说明（仅 3D / 墨线 / 动漫风格需要）
- 运行 `install.ps1` / `install.sh` 后，会自动在 `~/ai-video-studio/豆包配音配置.txt` 生成一份**空白模板**（已有配置绝不覆盖）。
- 用记事本填入你自己在火山引擎控制台申请的 `APPID`、`TOKEN` 和 `VOICE` 保存即可；**严禁把含密钥的配置文件发给他人或上传到 GitHub**。
- 做带货风格需要背景音乐时，请自备一首有授权的 BGM 放到各自项目文件夹的 `bgm/` 下（公开仓库不含版权音乐）。

---

## 四、仓库目录结构

```text
ai-video-studio/
├── README.md                              # 总览、8 大风格表与学员快速上手指南
├── AGENTS.md                              # AI 协作路由规范与安全红线
├── install.ps1 / install.sh               # 跨平台一键安装脚本（Antigravity / Claude / Codex）
├── scripts/
│   ├── check-env.ps1                      # 统一环境自检脚本
│   ├── fetch-remotion-libs.ps1            # 一键拉取 4 大开源 Remotion 动画库 + 2 大 CC0 音效库
│   └── download-realesrgan.ps1            # 一键下载 Real-ESRGAN 1080p AI 超分工具
├── skills/                                # 全套 13 个零硬编码 Agent Skills
│   ├── video-studio-launcher/             # 统一总入口（弹窗点选 8 大风格）
│   ├── alien-scifi-short/                 # 风格 1：外星人星际短剧风（脱敏双线母版 + 1080p 超分）
│   ├── vibe-knowledge/                    # 风格 2：Vibe 知识大赏（4:3 黑金科普 · Remotion）
│   ├── hud-motion-video/                  # 风格 3：黑金科技 HUD 动态视频（16:9 4秒分段 · Remotion）
│   ├── moxian-fitness-studio/             # 风格 4：墨线漫画健身科普（静图直剪）
│   ├── 3d-explainer-studio/               # 风格 5：3D 干货科普（9:16）
│   ├── 3d-story-daihuo-studio/            # 风格 6：3D 写实剧情带货（9:16）
│   ├── anime-daihuo-studio/               # 风格 7：横屏动漫带货（四轨混音 + 3:4 封面）
│   ├── viral-video-director-v4/           # 风格 8：全栈爆款视频导演 v4.0（双引擎通用）
│   └── h3-* / minimax-* / codex-*         # 4 个配套子技能（H3 提示词三件套 + Codex 生图桥接）
├── pack/                                  # Python 共用素材包（脚本 / 音效库 / 动态网格背景 / 规范 / 渲染模板）
└── templates/                             # 精简轻量化 Remotion 4 示范双工程
    ├── vibe-knowledge/                    # 4:3 纯字幕示范工程 + 归一化 CC0 微音效
    └── hud-motion-video/                  # 16:9 黑金 HUD 示范工程（骨架示范 + 4s 高抬腿示范）
```

---

## 五、合规与安全约定
- 本仓库不含任何 API Key、私有配音凭证、个人私有角色设定图/干声、成品视频或第三方版权音乐。
- 学员在制作食品/保健品带货或健康科普内容时，请确保文案符合平台广告与合规要求，所有 IP、配音音色与背景音乐均须为原创或已获合法授权。
