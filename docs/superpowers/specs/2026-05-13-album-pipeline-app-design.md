# Album Pipeline App — 设计规格

> 将现有 OpenClaw Skill 驱动的专辑流水线转化为独立的桌面 App。
> 本文档为项目宪法级别的设计参考，所有实现决策以此为准。

---

## 1. 产品定位

将 `album-pipeline` 仓库中由 OpenClaw Skill 驱动的 6 阶段 AI 专辑生产流水线，转化为独立桌面 App。

核心价值：
1. 把复杂专辑生产过程产品化 — 用户不需要理解 SKILL.md、FILE_CONTRACTS、CLI 参数
2. 把 AI 生产变成可追踪的项目流程 — 每首歌、每轮、每个 Agent、每个 Take 都有版本和状态
3. 保留人的审美决策 — 用户在关键节点参与确认（概念/方向/Take/封面/发布）

---

## 2. 技术选型

| 层面 | 选择 | 理由 |
|------|------|------|
| App 形态 | 桌面 App（Electron） | 需要系统托盘、本地进程管理、文件系统访问 |
| 前端 | React + Next.js + Tailwind CSS + Framer Motion | 已有成熟生态；SSE 实时事件；复杂 UI 状态管理 |
| 后端 | Python FastAPI + Celery + Redis | 和 ffmpeg/MiniMax CLI 天然契合；长任务队列 |
| 数据库 | SQLite | 单用户桌面应用，零配置，数据库文件随项目迁移 |
| 状态管理 | Zustand | 前端状态；轻量 |
| Agent 输出格式 | 结构化 JSON → 后端校验 → Markdown 渲染导出 | 后端精确校验；UI 分块渲染；Markdown 保持兼容 |
| 状态机 | Python `transitions` 库 | 层级状态机；自动生成状态图；防止非法状态进入 |
| 桌面框架 | Electron（Node.js 主进程管理 Python 后端子进程） |

---

## 3. 字体系统

四字体组合，覆盖所有信息层级：

| 字体 | 用途 | 典型场景 |
|------|------|----------|
| **Playfair Display** | 标题/装饰性文字 | Phase 标题、Album 名称、Hero 大标题 |
| **Inter** | UI 界面文字 | 按钮、标签、数据、徽章、元信息（9 级字重） |
| **Noto Sans SC** | 中文正文/标题 | 曲目名、歌词预览、中文 UI 文案 |
| **JetBrains Mono** | 代码/结构化信息 | Prompt 预览、编曲参数、BPM/Key 等技术字段 |

字重规范：
- 标题：Bold 700 / Black 900
- 正文：Regular 400 / Medium 500
- 辅助信息：Regular 400（`#64748b`）
- 标签/徽章：Light 300 / Medium 500

---

## 4. 动效系统

| 动效 | 应用场景 | 技术参数 |
|------|----------|----------|
| 页面入场（fadeInUp） | 所有页面元素首次加载 | 0.5s ease-out，0.1s 级联延迟 |
| 状态脉冲（pulse） | 活跃状态节点（绿灯/橙点） | 2s ease-in-out 循环 |
| 渐变流动（gradientShift） | 主按钮背景 | 3s ease 循环，background-size 200% |
| 进度流光（shimmer） | 运行中进度条 | 2s ease-in-out 循环 |
| 悬停上浮 | 卡片/列表项 hover | translateY(-2px) / translateX(4px)，0.2s |
| 背景呼吸（float） | Hero 区径向渐变 | 8s ease-in-out 循环 |

动效原则：不循环打扰用户，动画结束后保持静止；背景保持低幅度运动暗示系统活跃。

---

## 5. 视觉风格

暖色模拟唱片方向：
- 主色调：橙（`#fb923c`）→ 粉（`#f472b6`）渐变
- 背景：深色（`#0d0c12` → `#0a0a14`）
- 表面：`#12121f` 卡片，`#1e293b` 边框
- 大唱片纹理元素、径向渐变光晕
- 霓虹元素克制使用

---

## 6. 信息架构

```
主页面（侧栏 + 主内容）
├── Hero 区 — 动画问候 + 制作新专辑 / 回顾过往专辑
├── Provider 状态 — MiniMax CLI 状态 / 网易云连接状态
└── 最近项目 — 3~6 张专辑卡片

侧栏导航
├── 🏠 主页
├── 📁 过往专辑
├── ⚙️ 设置
└── 📦 当前专辑（有活跃项目时显示）

专辑工作流页面
├── /albums/new — 新建专辑向导（5 步）
├── /albums/{id} — 专辑 Dashboard（三栏）
├── /albums/{id}/tracks/{tid} — 单曲详情（独立页面，5 Tab）
├── /albums/{id}/generate — Phase 4 音乐生成
├── /albums/{id}/listen — Phase 5 听选
└── /albums/{id}/release — Phase 6 发布物料
```

---

## 7. 新建专辑向导（5 步完整控制版）

| 步骤 | 字段 | 说明 |
|------|------|------|
| Step 1 | 专辑主题/核心概念*、补充说明 | 必填，textarea |
| Step 2 | 曲目数量、专辑语言、是否含纯音乐 | 单选/多选 |
| Step 3 | 参考风格、目标听众 | 可选，帮助 Agent 收敛 |
| Step 4 | 发布目标、需生成的物料 | 网易云/QQ 音乐/暂不；封面/视频/文案 |
| Step 5 | 确认所有参数 → 创建项目 | 汇总预览 |

---

## 8. 专辑 Dashboard（三栏布局）

| 栏位 | 内容 | 交互 |
|------|------|------|
| 左栏 | 6 Phase 时间线 + 当前操作区 + 快捷操作 | 点击 Phase 展开详情 |
| 中栏 | 曲目列表（#/名称/状态/分数） | 点击进入单曲独立详情页 |
| 右栏 | 最近产物文件列表 + 系统状态 | 点击预览/打开文件夹 |

---

## 9. 各 Phase UI 设计

### Phase 3 — 歌词标准化
- 自动流转步骤，Phase 2 完成后自动触发
- 仅在校验失败时弹出通知，展示失败原因和操作按钮（重新提取/人工修正/跳过）

### Phase 4 — 音乐生成（三栏）
- **左栏**：曲目卡片列表，每首歌显示 p1/p2/p3 状态色标
- **中栏**：Prompt 审查主工作区 — 3 策略 Tab + Prompt 预览 + 6 项审查清单网格 + 操作按钮（重新生成/人工编辑/忽略继续）
- **右栏**：MiniMax 生成队列（已完成/运行中/排队中）+ 并发数调节器 + 暂停/日志按钮
- **顶部**：Phase 进度环 + 3 步流程指示器

### Phase 5 — 听选与转码
- **顶部**：曲目药丸横排快速切换
- **中间**：3 个 Take 卡片横向对比，每个含播放按钮、波形可视化、文件信息、Phase 2 原始评分
- **键盘快捷键**：1/2/3 切换播放，Enter 确认选择
- **右侧**：转码状态面板（✓/转码中/✗）+ 校验失败详情

### Phase 6 — 发布物料（Tab 式）
- Tab：封面 / 宣传视频 / 宣传文案 / 艺人故事 / 平台检查
- 封面 Tab 三栏：左侧方案列表 → 中间生成结果网格 → 右侧交付物清单
- 顶部"导出发布包"按钮触发 zip 打包

---

## 10. 状态机设计

使用 Python `transitions` 库管理 Project / Phase / Track 三级层级状态。

### Project 状态

```
draft → concept_running → concept_review → songwriting_running
→ lyrics_ready → music_generating → listening_review
→ transcoding → packaging → completed
任意状态 → failed / archived
```

### Phase 状态

```
pending → running → waiting_user → completed
pending → running → failed → retry → running
skipped（仅纯音乐相关步骤）
```

### Track 状态

```
planned → round_running → needs_revision → round_running
planned → round_running → finalized
finalized → music_generated → take_selected → transcoded → packaged
```

### Orchestrator 硬规则

- Phase 1 未完成 + 用户未确认 → 禁止进 Phase 2
- Phase 2 任一 Track score < 80 或 round < 3 → 禁止进 Phase 3
- Phase 3 校验失败 → 禁止进 Phase 4
- Phase 4 任一 Take 缺失 → 禁止进 Phase 5
- Phase 5 任一 Track 未选定 → 禁止转码
- Phase 5 音频校验失败 → 禁止进 Phase 6
- Phase 6 文件缺失 → 禁止打包完成

---

## 11. Agent Runtime 设计

```
Orchestrator（状态机）
  → 发给 Agent Runtime：AgentDefinition + Input Context (JSON)
    → Agent Runtime 组装 System Prompt + 调用 LLM
    → 返回结构化 JSON
    → Validator 用 JSON Schema 校验
  → 校验通过 → 保存 Artifact + 更新状态 → 下一步
  → 校验失败 → 重试（最多 2 次）→ 仍失败 → 标记 needs_review
```

关键原则：
- Agent 不直接读文件。Orchestrator 将所需上下文组装成 JSON 输入
- 每个 Agent 对应一个 JSON Schema（从 FILE_CONTRACTS.md 字段定义导出）
- LLM 调用通过 Provider 抽象，不绑定具体模型

### Agent 定义结构

```ts
type AgentDefinition = {
  key: string
  name: string
  phase: string
  rolePrompt: string           // 从 SKILL.md 提取核心角色描述
  inputSchema: JsonSchema      // 从 FILE_CONTRACTS 输入定义萃取
  outputSchema: JsonSchema     // 从 FILE_CONTRACTS 字段表萃取
  validationRules: Rule[]      // 从 "Required Field Validation" 表转换
  allowedArtifacts: ArtifactKind[]
  maxRetries: number
}
```

### SKILL.md → AgentDefinition 映射

| 现有目录 | Agent Key | Phase |
|----------|-----------|-------|
| `album-concept/SKILL.md` | `phase1_creative`, `phase1_market`, `phase1_music`, `phase1_reviewer` | 1 |
| `song-expert-lyrics/SKILL.md` | `phase2_lyrics` | 2 |
| `song-expert-arrangement/SKILL.md` | `phase2_arrangement` | 2 |
| `song-expert-rhyme/SKILL.md` | `phase2_rhyme` | 2 |
| `song-expert-market/SKILL.md` | `phase2_market` | 2 |
| `song-expert-scoring/SKILL.md` | `phase2_scoring` | 2 |
| `lyrics-formatter/SKILL.md` | `phase3_formatter` | 3 |
| `phase4-prompt-generator/SKILL.md` | `phase4_prompt_gen` | 4 |
| `phase4-prompt-reviewer/SKILL.md` | `phase4_prompt_review` | 4 |
| `phase4-music-executor/SKILL.md` → Worker | `MiniMaxMusicWorker` | 4 |
| `phase5-listener-selector/SKILL.md` | `phase5_listener` | 5 |
| `phase5-quality-verifier/SKILL.md` → Worker | `AudioQualityVerifyWorker` | 5 |
| Phase 6 各子模块 SKILL.md | `phase6_overview`, `phase6_promo`, `phase6_artist`, `phase6_cover_concept`, `phase6_cover_prompt`, `phase6_platform` | 6 |
| Phase 6 Worker | `MiniMaxImageWorker`, `MiniMaxVideoWorker`, `PackagingWorker` | 6 |

---

## 12. 数据模型（核心实体）

- **AlbumProject** — 专辑项目（id, title, slug, status, languageMode, trackCount, currentPhase, workspacePath）
- **Track** — 单曲（id, albumId, index, title, language, score, status）
- **PhaseRun** — 阶段运行记录（id, albumId, phase, status, startedAt, completedAt, errorMessage）
- **ExpertRun** — Agent 运行记录（id, albumId, trackId, agentKey, round, status, input/output artifact IDs, score）
- **Artifact** — 产物（id, albumId, trackId, phase, kind, version, path, mimeType, metadata）
- **AudioTake** — 音频 Take（id, trackId, language, promptVersion, strategy, raw/final artifact, selected, duration, qualityStatus）
- **ProviderCredential** — 凭证（id, provider, status, encryptedPayload）

---

## 13. 文件工作区

```text
workspace/projects/{album-slug}/
├── album.json
├── docs/          ← Phase 1 + 6 输出
├── songs/         ← Phase 2 输出
├── generate/
│   ├── lyrics/    ← Phase 3 输出
│   ├── prompts/   ← Phase 4 输出
│   ├── cn/        ← Phase 4 原始音频
│   ├── en/
│   ├── cn_320k/   ← Phase 5 最终音频
│   ├── en_320k/
│   └── covers/    ← Phase 6 封面
├── assets/
├── logs/
└── packages/      ← zip 导出
```

数据库存状态和索引，文件夹存真实产物，Artifact 表记录文件路径。

---

## 14. MVP 里程碑

### M1：主页面和项目系统
- 主页面（侧栏 + Hero + Provider 状态 + 最近项目）
- 新建专辑完整向导
- 过往专辑列表
- MiniMax CLI 状态检测
- 本地 workspace 创建

### M2：Phase 1 概念生成
- 4 个 Phase 1 Agents（并行 3 + 串行 1）
- album-overview 生成 + 确认
- Orchestrator 状态机骨架

### M3：Phase 2 单曲创作
- 5 个单曲 Agents 串行
- 3~6 轮状态机
- 分数趋势 + 问题清单
- 单曲独立详情页（5 Tab）
- Markdown 导出

### M4：Phase 3/4 音乐生成
- 歌词自动提取
- Prompt 生成 + 审查
- MiniMax CLI Worker 封装
- 生成队列 + 并发控制

### M5：Phase 5 听选转码
- Take 对比播放器
- 转码 Worker + ffprobe 校验
- Loudness report

### M6：Phase 6 发布物料
- 封面/视频/文案/故事 Agent
- MiniMax Image/Video Worker
- 平台检查 + zip 打包

---

## 15. 非目标（第一版不做）

- 不做通用工作流平台
- 不做多租户 SaaS
- 不自动上传网易云音乐
- 不保存网易云明文密码
- 不接入非官方逆向接口
- 不一开始就支持 Suno/Udio/OpenAI 等其它音乐模型

---

## 16. 安全要求

- MiniMax API Key：前端不完整展示，不写入 git，本地加密存储，日志脱敏
- 网易云：不保存明文密码，默认不要求 Cookie
- 文件安全：所有路径限制在 workspace 下，禁止路径穿越，shell 调用使用参数数组
- 删除操作必须二次确认

---

## 17. 技术约束

- 不依赖 OpenClaw（不调用 `sessions_spawn`、`sessions_yield`）
- Agent 不直接读写任意文件 — 后端控制流程
- 所有长任务通过 Worker/Queue 运行
- MiniMax CLI 调用必须经过 Provider Wrapper
- ffmpeg/ffprobe 调用必须经过 Audio Worker
- 所有 Agent 输出必须落库为 Artifact
