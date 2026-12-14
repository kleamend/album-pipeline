# Album Pipeline M3-M6 实现计划

> **For agentic workers:** 使用 subagent-driven-development 逐任务实现。

**Goal:** 完成 Phase 2 到 Phase 6 的完整流水线——单曲创作、歌词提取、音乐生成、听选转码、发布物料。

**Architecture:** 在 M1-M2 已建立的架构上扩展：FastAPI 后端 + Next.js 前端 + SQLite + Agent Runtime + transitions 状态机。每个 Phase 增加对应的 Agent 定义、API 端点、前端 UI 组件。

---

## M3: Phase 2 单曲创作

### Task 12: Phase 2 Agent 定义（5 个）

**Files:**
- Create: `APP/backend/app/services/agents/definitions/phase2_lyrics.py`
- Create: `APP/backend/app/services/agents/definitions/phase2_arrangement.py`
- Create: `APP/backend/app/services/agents/definitions/phase2_rhyme.py`
- Create: `APP/backend/app/services/agents/definitions/phase2_market.py`
- Create: `APP/backend/app/services/agents/definitions/phase2_scoring.py`

为歌词/编曲/押韵/市场/评分 5 个专家创建 Agent 定义，格式与 Phase 1 Agent 一致（key, name, phase, role_prompt, input_schema, output_schema）。

### Task 13: Phase 2 工作流 API + 歌曲 Markdown 渲染器

**Files:**
- Create: `APP/backend/app/api/workflow_phase2.py` — 启动/轮次管理/评分 API
- Create: `APP/backend/app/renderers/song_design.py` — JSON → songs/T{N}.md 渲染器
- Modify: `APP/backend/app/core/orchestrator.py` — 增加 Phase 2 轮次逻辑
- Create: `APP/backend/tests/test_phase2.py` — Phase 2 集成测试

### Task 14: 单曲详情页（前端）

**Files:**
- Create: `APP/frontend/app/albums/[albumId]/tracks/[trackId]/page.tsx`
- Create: `APP/frontend/app/components/SongDetail.tsx` — 5 Tab（歌词/编曲/押韵/市场/评分）
- Create: `APP/frontend/app/components/RoundHistory.tsx` — 轮次历史和分数趋势

---

## M4: Phase 3 + Phase 4 音乐生成

### Task 15: Phase 3 歌词提取 + Phase 4 Prompt Agent

**Files:**
- Create: `APP/backend/app/services/agents/definitions/phase3_formatter.py`
- Create: `APP/backend/app/services/agents/definitions/phase4_prompt_gen.py`
- Create: `APP/backend/app/services/agents/definitions/phase4_prompt_review.py`
- Create: `APP/backend/app/api/workflow_phase3.py`
- Create: `APP/backend/app/api/workflow_phase4.py`
- Create: `APP/backend/tests/test_phase3_4.py`

### Task 16: MiniMax CLI Worker + Phase 4 前端

**Files:**
- Create: `APP/backend/app/workers/minimax_music.py` — MiniMax CLI 调用封装
- Create: `APP/frontend/app/albums/[albumId]/generate/page.tsx` — Phase 4 生成页
- Create: `APP/frontend/app/components/MusicGenPanel.tsx` — Prompt 审查 + 队列 UI

---

## M5: Phase 5 听选转码

### Task 17: 音频转码 Worker + 听选 API

**Files:**
- Create: `APP/backend/app/workers/audio_transcode.py` — ffmpeg 转码
- Create: `APP/backend/app/workers/audio_verify.py` — ffprobe 校验
- Create: `APP/backend/app/api/workflow_phase5.py`
- Create: `APP/backend/tests/test_phase5.py`

### Task 18: Phase 5 听选页（前端）

**Files:**
- Create: `APP/frontend/app/albums/[albumId]/listen/page.tsx`
- Create: `APP/frontend/app/components/TakePlayer.tsx` — 3 Take 对比播放器

---

## M6: Phase 6 发布物料

### Task 19: Phase 6 Agent 定义 + Workers

**Files:**
- Create: `APP/backend/app/services/agents/definitions/phase6_promo.py`
- Create: `APP/backend/app/services/agents/definitions/phase6_artist.py`
- Create: `APP/backend/app/services/agents/definitions/phase6_cover_concept.py`
- Create: `APP/backend/app/services/agents/definitions/phase6_cover_prompt.py`
- Create: `APP/backend/app/services/agents/definitions/phase6_platform.py`
- Create: `APP/backend/app/workers/minimax_image.py`
- Create: `APP/backend/app/workers/minimax_video.py`
- Create: `APP/backend/app/workers/packager.py`
- Create: `APP/backend/app/api/workflow_phase6.py`

### Task 20: Phase 6 发布物料页（前端）

**Files:**
- Create: `APP/frontend/app/albums/[albumId]/release/page.tsx`
- Create: `APP/frontend/app/components/ReleasePanel.tsx` — Tab 式（封面/视频/文案/故事/平台检查）
