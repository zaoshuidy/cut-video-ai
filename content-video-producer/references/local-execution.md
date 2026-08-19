# 本地执行链（Local Execution）

本机 Windows 环境的组装与渲染细节。**规范源**：`openedit-creator-os/references/local-environment.md` 与 `open-edit-mcp` 技能是权威契约；本文只记录内容视频制片视角的关键路径与踩坑结论。

## 工具链

- OpenEdit MCP（本地 STDIO，钉在 ASCII 工程 `D:\codexproject\rpa\tools\OpenEditProjects\<project>`，勿改指向）；工具优先级：`query_project` → `edit_project` → `run_script`（仅当结构化 API 表达不了时）→ `trigger_render` → `get_render_job`。
- 操作前先 `query_project`：**从不猜测素材 hash / 时长 / 时间码**。
- 音频清理 + 词级中文时间码：`D:\codexproject\rpa\tools\OpenEditRuntime\.venv\Scripts\python.exe` + faster-whisper small（模型缓存 `D:\mcp-cache\whisper-models\faster-whisper-small`，语言 zh）。
- ffmpeg/ffprobe 9.0：`C:\Users\yang\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\`。
- 视觉分析（无图像输入时用像素/人脸检测兜底）：`D:\codexproject\rpa\tools\vision-venv`（opencv-python-headless 4.10.0；中文路径用 `cv2.imdecode(np.fromfile(...))`）。
- 幂等规则：`run_script` MCP 工具在本机会挂起，改用结构化 ops + 直接读 SQLite edit graph。

## 关键踩坑结论（已修复，勿回退）

1. HyperFrames 二进制路径：`html_overlay.py` 必须用 `shlex.split(..., posix=False)`，否则 Windows 反斜杠路径被剥掉（WinError 2）。
2. HyperFrames strict lint：字体必须 @font-face `src: local(...)`；定时元素必须 `class="clip"`；GSAP timeline 必须注册到 DOM 中存在的 `data-composition-id`（缺省 `open_edit_overlay`）；禁 wall-clock/无限动画。
3. **代理适配**：proxy 640x360，9:16 内容信箱化（x≈224–413）。1080x1920 设计稿 overlay 必须 fit()：`transformOrigin:"0 0"` + `scale(s)` + 显式 left/top 居中。漏掉 = 空帧。
4. 渲染前自检：手动 hyperframes render + 逐时间点非黑扫描（示例脚本：`audio_v9/analysis/manual_hyperframes_test.py` + `scan_new.py`），确认全时长有内容再进工程 proxy。
5. 中文路径：MLT 会损坏中文路径，工程与中间产物用 ASCII 路径；素材读入用 np.fromfile/imdecode 兜底。
6. 素材规则：原始素材/录音不覆盖，衍生物独立命名；录屏隐私条打码（gblur sigma≥2）。

## 渲染与 QC

- proxy（640x360）→ 抽代表帧 + 音量/重复/黑帧检查 → 通过后 final **显式** 1080x1920@30fps，H.264 视频 + AAC 音频。
- 最终 QC（`qc_video.py` 思路）：ffprobe 双流 / 时长 / 分辨率 / 帧率；全帧解码无错；ebur128 音量（旁白 ~-16 LUFS，峰值 ≤ -1 dBTP，无削波）；代表帧抽检 hook、字幕安全区、AI 动作段、结尾；无重复镜头、无黑帧、无静态图卡长驻。
- 交付副本按用户指定命名复制到桌面；旧版本永不覆盖。
