---
name: content-video-producer
description: Produce vertical short content videos (1080x1920) with a vibecoding-style pipeline — benchmark deconstruction, a visual shot list (镜头号/文案/画面类型/表现形式), a-roll/b-roll alternation, real or TTS voiceover, image-card animation b-roll (MG style), OpenEdit MCP assembly, proxy review and QC. Use for new Creator OS videos, tutorial/explainer content, or any vertical short video that needs a shot-by-shot production plan and animated image cards.
---

# Content Video Producer（内容视频制片）

本技能把「对标教学片的生产方法论」沉淀为可复用管线。来源：抖音《vibecoding大赏｜5分钟快速入门Codex自动剪辑【实战篇】》（Xilo今天Ai了吗）——它用「视觉编排表（镜头号/文案/画面类型/表现形式）」把一条 4:48 教学片的剪辑提前拆到每一镜，用 a-roll/b-roll 交替保证画面准确，用 MG 动画库把截图/图片做成有动效的 b-roll（图片动画卡片）。

**借鉴手法，不借鉴皮**：结构、编排表、卡片动效可学；教学片框架、TTS 依赖、暗色科技蓝灰风属于本项目红线，不得照搬。

## 工作流

1. **对标拆解**：先拆 1–3 条同类视频（用 `04_Edit_System/benchmark_deconstruction_template.md`），提炼可迁移方法，明确「不照搬」清单。参考 [references/benchmark-deconstruction.md](references/benchmark-deconstruction.md)。
2. **视觉编排表**：动手剪之前，先产出全片编排表——镜头号 / 时间 / 文案 / 画面类型（a-roll / b-roll）/ 表现形式（实拍、录屏、截图卡、动画卡、文字卡）/ 动效运镜 / 字幕 / 素材 / 风险。这是全片契约，之后所有环节只做这张表的落地。模板见 [references/visual-shot-list.md](references/visual-shot-list.md)。
3. **配音**：真人录音优先（清理 + 词级时间码，见 `openedit-creator-os`）；无录音时可用 TTS 生成配音稿并先由创作者确认。所有画面时间轴以最终配音为准。
4. **b-roll 生产**：按编排表补齐素材——实拍 / 录屏 / 图片动画卡片 /（可选）生图。图片动画卡片规范见 [references/image-card-motion.md](references/image-card-motion.md)。
5. **组装**：通过 `open-edit-mcp`（`mcp__open_edit__*`）ingest → 建轨 → 落剪辑 → HyperFrames overlay 加卡片与字幕动效。本地执行细节见 [references/local-execution.md](references/local-execution.md)。
6. **审片交付**：proxy 渲染 → 逐段检查（hook / 字幕安全区 / AI 动作段 / 结尾 / 重复镜头 / 黑帧 / 音量）→ final 显式 1080x1920@30fps → 全量 QC 通过才交付。

## 铁律

- **品牌护栏**（`00_Brand/`）：不做 AI 教程号、不写「逆袭/改变命运/财富密码」、不把未来计划写成已发生、观点必须绑定真实行动证据。
- **每镜三问**（`04_Edit_System/shot_rules.md`）：它证明了哪句旁白？已有素材还是待拍？有没有方向/清晰度/隐私/版权风险？
- **禁止静态图片堆砌**：每张图片卡片必须有动效（运镜 / 弹出 / 标注），连排无动效的图卡 = 幻灯片，不合格。
- **本项目配色**：卡片用近白底 + 暖黄强调；不用暗底科技蓝灰（参考视频的暗底浅卡要转成我们的暖色版）。
- **素材规则**：原始素材/录音永不覆盖，衍生物独立命名；录屏不得暴露账号、文件、客户或通知隐私；同一源片段在一条视频内不重复使用。
- **凭据**：生图等外部 API 的 key 由用户提供，只放环境变量或用户私有配置，绝不写入技能文件、Markdown、项目 JSON 或日志。

## 交付物

- `对标拆解.md`（迁移表 + 不照搬清单）
- `视觉编排表.md`（全片契约）
- 配音稿 / 词级时间码
- b-roll 清单（实拍 / 录屏 / 卡片，含来源范围）
- 剪辑工程（OpenEdit edit graph + HyperFrames overlay 模板）
- proxy 审片记录 → final 成片（1080x1920, 30fps, H.264 + AAC）

## 验收

成片必须通过：双流存在、1080x1920、30fps、时长符合预期、音量健康（旁白 ~-16 LUFS / 峰值 ≤ -1 dBTP）、无解码错误、无重复镜头、字幕在安全区内、hook 有力、AI 动作段有行动证据、结尾有 100 天实验的价值承诺、无悲观灰暗色调、无未证实的成果宣称。
