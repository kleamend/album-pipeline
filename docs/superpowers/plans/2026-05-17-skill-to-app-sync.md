# Skill To App Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让独立 app 仓库 `/home/zhangyj/.openclaw/workspace/album-pipeline-app` 完整承接成熟 skill 的 6 阶段业务能力、文件契约和产物编排，使后续 APP 开发只需要在新仓库内完成。

**Architecture:** 保留现有 `backend/app/services/agents/definitions/*` 作为 prompt/schema 层，在其下补一层“契约感知”的 orchestration/service 层。API 负责接收请求和返回结果，service 负责多轮迭代、文件写入、manifest 生成和产物校验，workspace 文件与数据库状态共同构成 app 的运行真相。

**Tech Stack:** FastAPI, SQLAlchemy, pathlib, pytest, MiniMax CLI workers, existing AgentRuntime, Markdown renderers

---

## 当前未同步清单

以下差距是我基于当前 skill 仓库与新 app 仓库逐项对比后的结论。后面的任务会逐项补齐。

1. **Phase 2 只同步了 agent 定义，没有同步成熟的多轮闭环。**
   - 现状：`backend/app/api/workflow_phase2.py` 里 `_build_phase2_context()` 仍把 `round` 固定为 `1`，并把 `core_paradox`、`core_imagery`、`previous_scores`、`rhyme_summary`、`market_summary` 留空。
   - 影响：虽然 prompt/schema 已迁入，但还没有做到 skill 中的“最少 3 轮、最多 6 轮、按 issue 定向修订、取最高分版本”。

2. **Phase 2 没有把 `songs/TN-*.md` 当成主工作文件。**
   - skill 契约要求 Phase 2 的核心输出是 `songs/T{N}-{track-name}.md`。
   - app 里已有 `backend/app/renderers/song_design.py`，但 `workflow_phase2.py` / `services/executor.py` 还没有把每轮结果落成正式 song design 文件，也没有从该文件反哺后续 phase。

3. **Phase 1 持久化的轨道字段不够，导致后续只能用占位值。**
   - 现状：`backend/app/db/models.py` 的 `Track` 只有 `core_hook`、`emotional_arc`、`arrangement_style` 等少数字段。
   - 现状：`backend/app/api/workflow.py` 在同步 Phase 1 输出时，也没有持久化 `core_paradox`、`core_imagery`、`physicality`、`estimated_duration`。
   - 影响：Phase 2 / Phase 6 所需信息在 DB 层丢失，只能在后续 context 中写空字符串。

4. **Phase 3 只生成单个歌词文本，没有输出 contract 要求的聚合文件。**
   - 现状：`backend/app/api/workflow_phase3.py` 只写 `generate/lyrics/cn|en/TN-*.txt`。
   - 缺失：`generate/lyrics/metadata.json`、`generate/lyrics/validation.txt`、instrumental 的 `has_lyrics=false` 标记。

5. **Phase 4 只做了“有 prompt / 能发起生成”，没有做到契约级验证和双语完整编排。**
   - 现状：`workflow_phase4.py` 用 `track.arrangement_style`、固定 `120 BPM`、固定 `C` Key 构造 prompt context。
   - 缺失：从 `songs/TN-*.md` 读取完整编曲；写 `generate/prompts/index.json`；按 `metadata.json` 处理中英双语；review 不通过时阻止生成；记录 artifact 清单。

6. **Phase 5 的试听选择没有真正进入数据和文件流。**
   - 现状：`workflow_phase5.py` 的 `list_takes()` 是静态三选项，`select_take()` 只改 `track.status`，`transcode_selected_takes()` 总是取 `src_files[0]`。
   - 影响：用户选了 `p2`/`p3`，后端并不会按所选版本转码。

7. **Phase 6 只同步了部分文本 agent，完整 packaging 流还没有接通。**
   - 现状：`workflow_phase6.py` 只真正执行了 `promo / artist / cover_concept / platform` 4 类文本 agent。
   - 缺失：`phase6_cover_prompt` 未执行；`MiniMaxImageWorker` / `MiniMaxVideoWorker` 未接入 Phase 6 主流程；`album-overview` 更新、封面批量生成、promo video、精确打包都未串起来。

8. **当前测试覆盖的是“接口存在”，不是“与 skill 行为一致”。**
   - 现状：`backend/tests/test_phase2.py`、`test_phase3_4.py`、`test_phase5.py` 主要验证 endpoint 是否返回 200 或 schema 是否存在。
   - 缺失：对多轮写歌、contract 文件生成、试听选择持久化、Phase 6 物料全量生成的回归测试。

9. **需要明确“不必同步”的内容。**
   - 不需要把原 skill 里的 `sessions_spawn` / `sessions_yield` / Feishu 推送机制照搬进 app。
   - app 需要同步的是“业务能力和文件契约”，不是 OpenClaw 的会话编排语义。

---

## 目标文件结构

以下路径均相对新仓库根目录 `/home/zhangyj/.openclaw/workspace/album-pipeline-app`。

建议新增或强化的后端结构如下：

```text
backend/app/
├── api/
│   ├── workflow.py
│   ├── workflow_phase2.py
│   ├── workflow_phase3.py
│   ├── workflow_phase4.py
│   ├── workflow_phase5.py
│   └── workflow_phase6.py
├── db/
│   └── models.py
├── renderers/
│   ├── album_overview.py
│   ├── song_design.py
│   ├── promotional_materials.py         ← new
│   ├── artist_story.py                  ← new
│   ├── cover_concept.py                 ← new
│   └── platform_check.py                ← new
├── services/
│   ├── project_sync.py                  ← new
│   ├── pipeline_paths.py                ← new
│   ├── song_design_store.py             ← new
│   ├── song_design_parser.py            ← new
│   ├── manifest_store.py                ← new
│   ├── phase2_service.py                ← new
│   ├── phase3_service.py                ← new
│   ├── phase4_service.py                ← new
│   ├── phase5_service.py                ← new
│   └── phase6_service.py                ← new
└── workers/
    ├── audio_transcode.py
    ├── audio_verify.py
    ├── minimax_music.py
    ├── minimax_image.py
    ├── minimax_video.py
    └── packager.py
```

---

### Task 1: 补齐数据模型和基础路径服务

**Files:**
- Create: `backend/app/services/project_sync.py`
- Create: `backend/app/services/pipeline_paths.py`
- Modify: `backend/app/db/models.py`
- Modify: `backend/app/api/workflow.py`
- Test: `backend/tests/test_phase1_sync.py`

- [ ] **Step 1: 先写失败测试，锁定 Phase 1 轨道字段同步需求**

```python
from app.db.models import Track
from app.services.project_sync import sync_phase1_tracks


def test_sync_phase1_tracks_persists_skill_fields(db_session, album):
    track = Track(album_id=album.id, index=1, language="chinese")
    db_session.add(track)
    db_session.commit()

    creative = {
        "tracks": [
            {
                "index": 1,
                "name": "出发",
                "english_name": "Departure",
                "direction": "逃离轴",
                "core_hook": "走成天空",
                "core_paradox": "越逃离越接近自我",
                "core_imagery": "笼子/天空/铁轨",
                "physicality": "喘息/奔跑",
                "emotional_arc": "压抑→决心",
                "arrangement_style": "Alt Pop, Am, 92 BPM",
                "estimated_duration": "3:40",
            }
        ]
    }

    sync_phase1_tracks(db_session, album, creative)

    saved = db_session.query(Track).filter_by(album_id=album.id, index=1).one()
    assert saved.core_paradox == "越逃离越接近自我"
    assert saved.core_imagery == "笼子/天空/铁轨"
    assert saved.physicality == "喘息/奔跑"
    assert saved.estimated_duration == "3:40"
```

- [ ] **Step 2: 跑测试确认当前实现失败**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase1_sync.py -v`

Expected: FAIL with `AttributeError` or missing DB columns / missing `sync_phase1_tracks`

- [ ] **Step 3: 在 `models.py` 扩展 `Track` 字段，补齐后续 phase 必需的持久化信息**

```python
class Track(Base):
    __tablename__ = "tracks"

    id = Column(String, primary_key=True, default=_uid)
    album_id = Column(String, ForeignKey("album_projects.id"), nullable=False)
    index = Column(Integer, nullable=False)
    title = Column(String, nullable=True)
    title_en = Column(String, nullable=True)
    language = Column(String, nullable=False, default="chinese")
    narrative_axis = Column(String, nullable=True)
    core_hook = Column(String, nullable=True)
    core_paradox = Column(Text, nullable=True)
    core_imagery = Column(Text, nullable=True)
    physicality = Column(Text, nullable=True)
    emotional_arc = Column(Text, nullable=True)
    arrangement_style = Column(Text, nullable=True)
    estimated_duration = Column(String, nullable=True)
    score = Column(Integer, nullable=True)
    selected_prompt_version = Column(String, nullable=True)
    selected_language = Column(String, nullable=True)
    selected_source_path = Column(Text, nullable=True)
    final_audio_path = Column(Text, nullable=True)
    status = Column(String, nullable=False, default="planned")
```

- [ ] **Step 4: 抽出 `project_sync.py`，把 Phase 1 creative 输出同步逻辑集中管理**

```python
from app.db.models import Track


def sync_phase1_tracks(db, album, creative: dict) -> None:
    for t_data in creative.get("tracks", []):
        idx = t_data.get("index")
        track = db.query(Track).filter_by(album_id=album.id, index=idx).first()
        if not track:
            continue

        track.title = t_data.get("name") or track.title
        track.title_en = t_data.get("english_name") or track.title_en
        track.narrative_axis = t_data.get("direction") or track.narrative_axis
        track.core_hook = t_data.get("core_hook") or track.core_hook
        track.core_paradox = t_data.get("core_paradox") or track.core_paradox
        track.core_imagery = t_data.get("core_imagery") or track.core_imagery
        track.physicality = t_data.get("physicality") or track.physicality
        track.emotional_arc = t_data.get("emotional_arc") or track.emotional_arc
        track.arrangement_style = t_data.get("arrangement_style") or track.arrangement_style
        track.estimated_duration = t_data.get("estimated_duration") or track.estimated_duration
```

- [ ] **Step 5: 在 `workflow.py` 改为调用新同步服务**

```python
from ..services.project_sync import sync_phase1_tracks

# ...
creative = results.get("creative", {})
if creative:
    if creative.get("album_name_cn"):
        album.title = creative["album_name_cn"]
    if creative.get("album_name_en"):
        album.title_en = creative["album_name_en"]
    sync_phase1_tracks(db, album, creative)
    db.commit()
```

- [ ] **Step 6: 增加统一 workspace 路径助手，避免后续 phase 拼路径散落在各处**

```python
from pathlib import Path


def song_file(workspace: str, index: int, title: str) -> Path:
    return Path(workspace) / "songs" / f"T{index}-{title}.md"


def lyrics_dir(workspace: str, lang: str) -> Path:
    return Path(workspace) / "generate" / "lyrics" / lang
```

- [ ] **Step 7: 重新运行测试**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase1_sync.py tests/test_api_albums.py -v`

Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/db/models.py backend/app/api/workflow.py backend/app/services/project_sync.py backend/app/services/pipeline_paths.py backend/tests/test_phase1_sync.py
git commit -m "feat: persist phase1 track fields for downstream phases"
```

### Task 2: 把 Phase 2 改成真正的多轮写歌闭环

**Files:**
- Create: `backend/app/services/song_design_store.py`
- Create: `backend/app/services/song_design_parser.py`
- Create: `backend/app/services/phase2_service.py`
- Modify: `backend/app/api/workflow_phase2.py`
- Modify: `backend/app/services/executor.py`
- Modify: `backend/app/renderers/song_design.py`
- Test: `backend/tests/test_phase2.py`

- [ ] **Step 1: 写失败测试，明确 Phase 2 的完成条件**

```python
def test_phase2_runs_minimum_three_rounds_before_finalize(client, monkeypatch):
    album_id = _create_album_and_complete_phase1(client)

    fake_scores = iter([85, 86, 87])

    def fake_run(*args, **kwargs):
        agent_key = args[0]["key"]
        if agent_key == "phase2_scoring":
            total = next(fake_scores)
            return {
                "rhythm_score": 17,
                "market_score": 17,
                "structure_score": 17,
                "philosophy_score": 18,
                "arrangement_score": 18,
                "total": total,
                "status": "✅ Finalized" if total >= 80 else "🔄 In Progress",
                "issues": [],
                "score_history": [],
            }
        return _fake_agent_payload(agent_key)

    monkeypatch.setattr("app.services.agents.runtime.AgentRuntime.run", fake_run)

    resp = client.post(f"/api/albums/{album_id}/phases/phase2/execute")
    assert resp.status_code == 200

    rounds = client.get(f"/api/albums/{album_id}/tracks/{_track_id(album_id)}/rounds").json()["rounds"]
    assert len(rounds) == 3
```

- [ ] **Step 2: 跑测试确认当前只会执行单轮**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase2.py::test_phase2_runs_minimum_three_rounds_before_finalize -v`

Expected: FAIL because only one round is executed

- [ ] **Step 3: 把“每首歌串行、每轮 5 专家、歌曲间并行”的核心逻辑迁入 `phase2_service.py`**

```python
def run_track_until_gate(db, album, track, phase_run_id, runtime) -> dict:
    best_round = None
    previous_scores = []

    for round_num in range(1, 7):
        outputs = run_single_round(
            db=db,
            album=album,
            track=track,
            phase_run_id=phase_run_id,
            runtime=runtime,
            round_num=round_num,
            previous_scores=previous_scores,
        )
        score = outputs["phase2_scoring"]["total"]
        previous_scores.append(score)
        persist_song_design(album.workspace_path, track, outputs, round_num)

        if best_round is None or score > best_round["score"]:
            best_round = {"round": round_num, "score": score, "outputs": outputs}

        if round_num >= 3 and score >= 80:
            track.status = "finalized"
            return best_round

    track.status = "finalized"
    return best_round
```

- [ ] **Step 4: 让 `_build_phase2_context()` 真正消费上一轮信息，而不是填空字符串**

```python
def build_phase2_context(track, round_num, previous_outputs, previous_scores, issues_to_fix, agent_key):
    base = {
        "track_name": track.title or f"T{track.index}",
        "language": track.language,
        "round": round_num,
    }

    if agent_key == "phase2_lyrics":
        base.update(
            {
                "core_hook": track.core_hook or "",
                "core_paradox": track.core_paradox or "",
                "core_imagery": track.core_imagery or "",
                "emotional_arc": track.emotional_arc or "",
                "previous_lyrics": previous_outputs.get("phase2_lyrics_markdown", ""),
                "issues_to_fix": issues_to_fix,
            }
        )
```

- [ ] **Step 5: 每轮完成后把结果写成 `songs/TN-*.md`，并保存 score history / issue list**

```python
song_markdown = render_song_design(
    basic_info=basic_info,
    lyrics=outputs["phase2_lyrics"],
    arrangement=outputs["phase2_arrangement"],
    rhyme=outputs["phase2_rhyme"],
    market=outputs["phase2_market"],
    scoring=outputs["phase2_scoring"],
    round_num=round_num,
)
song_path.write_text(song_markdown, encoding="utf-8")
```

- [ ] **Step 6: 扩展 `renderers/song_design.py`，补齐 skill contract 里的 revision plan / score history 展示**

```python
def _render_score_history(history: list[dict]) -> str:
    if not history:
        return ""
    rows = [
        f"| Round{item['round']} | {item['score']} | {item['changes']} |"
        for item in history
    ]
    return "## Score Evolution History\n\n| Stage | Score | Key Changes |\n|-------|-------|------------|\n" + "\n".join(rows)
```

- [ ] **Step 7: 用 `song_design_parser.py` 解析当前 song 文件，为下一轮提供 `issues_to_fix` 和摘要**

```python
def extract_revision_issues(song_markdown: str) -> list[str]:
    match = re.search(r"## Specific Issues for Revision.*?\n(.*?)(?:\n---|\Z)", song_markdown, re.S)
    if not match:
        return []
    return [line.strip() for line in match.group(1).splitlines() if "|" in line and "Priority" not in line]
```

- [ ] **Step 8: 跑 Phase 2 全量测试**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase2.py -v`

Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add backend/app/api/workflow_phase2.py backend/app/services/executor.py backend/app/services/phase2_service.py backend/app/services/song_design_store.py backend/app/services/song_design_parser.py backend/app/renderers/song_design.py backend/tests/test_phase2.py
git commit -m "feat: sync phase2 multi-round songwriting loop from skill"
```

### Task 3: 补齐 Phase 3 的 contract 文件输出

**Files:**
- Create: `backend/app/services/phase3_service.py`
- Modify: `backend/app/api/workflow_phase3.py`
- Reuse: `backend/app/services/song_design_parser.py`
- Test: `backend/tests/test_phase3_4.py`

- [ ] **Step 1: 写失败测试，锁定 `metadata.json` 和 `validation.txt`**

```python
def test_phase3_writes_metadata_and_validation_files(client, monkeypatch, tmp_path):
    album_id = _create_album_with_phase2_song_files(client, tmp_path)
    monkeypatch.setattr("app.services.agents.runtime.AgentRuntime.run", lambda *args, **kwargs: {
        "has_lyrics": True,
        "char_count": 1200,
        "structure_tags": ["Verse", "Hook", "Bridge"],
        "section_count": 3,
        "has_hook": True,
        "tags_valid": True,
        "lyrics_lines": ["[Verse]", "第一行", "[Hook]", "第二行"],
    })

    resp = client.post(f"/api/albums/{album_id}/phases/phase3/execute")
    assert resp.status_code == 200

    workspace = Path(_workspace_for(album_id))
    assert (workspace / "generate" / "lyrics" / "metadata.json").exists()
    assert (workspace / "generate" / "lyrics" / "validation.txt").exists()
```

- [ ] **Step 2: 跑测试确认当前实现失败**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase3_4.py::test_phase3_writes_metadata_and_validation_files -v`

Expected: FAIL because aggregate files are not written

- [ ] **Step 3: 在 `phase3_service.py` 中统一处理常规中文、双语、英文、纯音乐**

```python
def export_phase3_outputs(album, tracks, runtime, db, phase_run_id):
    manifest = {"songs": []}
    validation_lines = []

    for track in tracks:
        result = _run_formatter_for_track(...)
        manifest["songs"].append(_manifest_entry(track, result))
        validation_lines.append(_validation_line(track, result))

    (lyrics_root / "metadata.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (lyrics_root / "validation.txt").write_text("\n".join(validation_lines), encoding="utf-8")
```

- [ ] **Step 4: 对纯音乐轨生成 `has_lyrics=false` 条目，而不是硬写空文本**

```python
if track.language == "instrumental":
    manifest["songs"].append(
        {
            "track": f"T{track.index}-{track.title}",
            "has_lyrics": False,
            "language": "纯音乐",
        }
    )
    validation_lines.append(f"T{track.index}-{track.title}: ✅ Instrumental, skipped")
    continue
```

- [ ] **Step 5: 改 `workflow_phase3.py`，让 endpoint 调用 service 并返回 manifest 摘要**

```python
summary = export_phase3_outputs(album, tracks, runtime, db, run.id)
return {"phase_run_id": run.id, "results": summary["results"], "errors": summary["errors"]}
```

- [ ] **Step 6: 运行 Phase 3 / 4 相关测试**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase3_4.py -v`

Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add backend/app/api/workflow_phase3.py backend/app/services/phase3_service.py backend/tests/test_phase3_4.py
git commit -m "feat: export phase3 metadata and validation artifacts"
```

### Task 4: 把 Phase 4 改成真正依赖 song file 和 lyrics manifest 的生成流程

**Files:**
- Create: `backend/app/services/manifest_store.py`
- Create: `backend/app/services/phase4_service.py`
- Modify: `backend/app/api/workflow_phase4.py`
- Test: `backend/tests/test_phase3_4.py`

- [ ] **Step 1: 写失败测试，要求生成 `generate/prompts/index.json` 且 review 失败时禁止继续**

```python
def test_phase4_writes_prompt_index_and_blocks_failed_reviews(client, monkeypatch):
    album_id = _create_album_ready_for_phase4(client)

    responses = {
        "phase4_prompt_gen": {
            "prompts": [
                {"version": "p1", "strategy": "编曲忠实型", "content": "A" * 1600, "char_count": 1600},
                {"version": "p2", "strategy": "情绪叙事型", "content": "B" * 1600, "char_count": 1600},
                {"version": "p3", "strategy": "听感质感型", "content": "C" * 1600, "char_count": 1600},
            ]
        },
        "phase4_prompt_review": {
            "results": [{"version": "p1", "passed": False, "checks": {}, "issues": ["missing params"]}],
            "all_passed": False,
        },
    }
```

- [ ] **Step 2: 跑测试确认当前没有 `index.json` / 也不会阻止生成**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase3_4.py::test_phase4_writes_prompt_index_and_blocks_failed_reviews -v`

Expected: FAIL

- [ ] **Step 3: 让 `phase4_service.py` 从 `songs/TN-*.md` 和 `generate/lyrics/metadata.json` 构建 prompt context**

```python
ctx = {
    "track_name": track.title or f"T{track.index}",
    "arrangement_design": parser.extract_arrangement(song_markdown),
    "lyrics_summary": parser.extract_lyrics_summary(song_markdown),
    "style": parser.extract_style(song_markdown),
    "bpm": parser.extract_bpm(song_markdown),
    "key": parser.extract_key(song_markdown),
}
```

- [ ] **Step 4: 写 `generate/prompts/index.json`，记录每首歌每个版本的 prompt 文件和字数**

```python
prompt_index["tracks"].append(
    {
        "track": f"T{track.index}-{track.title}",
        "language": lang,
        "versions": [
            {"version": p["version"], "file": rel_path, "char_count": p["char_count"]}
            for p, rel_path in written_prompts
        ],
    }
)
```

- [ ] **Step 5: 只有 `all_passed=True` 才允许 `generate-music` 进入 MiniMax worker**

```python
if not review_output.get("all_passed", False):
    raise HTTPException(400, "Prompt review failed; fix prompts before music generation")
```

- [ ] **Step 6: 依据 `metadata.json` 决定生成中文、英文还是双语 mp3**

```python
for language in languages_for_track(track, lyrics_manifest):
    output_dir = Path(album.workspace_path) / "generate" / language.code
    lyrics_file = language.lyrics_file
```

- [ ] **Step 7: 重新运行 `test_phase3_4.py`**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase3_4.py -v`

Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/api/workflow_phase4.py backend/app/services/manifest_store.py backend/app/services/phase4_service.py backend/tests/test_phase3_4.py
git commit -m "feat: enforce phase4 prompt manifests and review gates"
```

### Task 5: 让 Phase 5 的试听选择真正生效

**Files:**
- Create: `backend/app/services/phase5_service.py`
- Modify: `backend/app/api/workflow_phase5.py`
- Modify: `backend/app/workers/audio_verify.py`
- Test: `backend/tests/test_phase5.py`

- [ ] **Step 1: 写失败测试，锁定“选了哪个版本，就转哪个版本”**

```python
def test_phase5_transcodes_user_selected_version(client, tmp_path):
    album_id, track_id = _create_album_with_generated_mp3s(client, tmp_path)

    select = client.post(f"/api/albums/{album_id}/takes/select?track_id={track_id}&version=p3")
    assert select.status_code == 200

    resp = client.post(f"/api/albums/{album_id}/phases/phase5/transcode")
    assert resp.status_code == 200

    saved = _get_track(track_id)
    assert saved.selected_prompt_version == "p3"
    assert saved.final_audio_path.endswith("-p3.mp3")
```

- [ ] **Step 2: 跑测试确认当前实现总是取第一个源文件**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase5.py::test_phase5_transcodes_user_selected_version -v`

Expected: FAIL

- [ ] **Step 3: 把 `list_takes()` 改成真实读取 `generate/cn|en/*.mp3`**

```python
def list_track_versions(workspace: str, track) -> list[dict]:
    versions = []
    for lang in ("cn", "en"):
        for path in sorted((Path(workspace) / "generate" / lang).glob(f"T{track.index}-*.mp3")):
            version = path.stem.split("-")[-1]
            versions.append({"language": lang, "version": version, "path": str(path)})
    return versions
```

- [ ] **Step 4: 在 `select_take()` 中持久化所选版本、语言和源文件路径**

```python
track.selected_prompt_version = version
track.selected_language = language
track.selected_source_path = source_path
track.status = "take_selected"
```

- [ ] **Step 5: `transcode_selected_takes()` 只读取 `selected_source_path`，并输出 `loudness-report.txt`**

```python
src = Path(track.selected_source_path)
out = out_dir / src.name
verify = verifier.verify(out)
report_lines.append(f"{src.name}: bitrate={verify['bit_rate']} sample_rate={verify['sample_rate']} loudness={verify['lufs']}")
```

- [ ] **Step 6: 扩展 `AudioVerifyWorker` 返回可写入报告的结构化指标**

```python
return {
    "status": "completed",
    "bit_rate": 320000,
    "sample_rate": 44100,
    "duration_sec": 212.4,
    "lufs": -14.2,
}
```

- [ ] **Step 7: 运行 Phase 5 测试**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase5.py -v`

Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/api/workflow_phase5.py backend/app/services/phase5_service.py backend/app/workers/audio_verify.py backend/tests/test_phase5.py
git commit -m "feat: persist take selection and transcode the chosen version"
```

### Task 6: 完整接通 Phase 6 的文案、封面、视频和打包

**Files:**
- Create: `backend/app/renderers/promotional_materials.py`
- Create: `backend/app/renderers/artist_story.py`
- Create: `backend/app/renderers/cover_concept.py`
- Create: `backend/app/renderers/platform_check.py`
- Create: `backend/app/services/phase6_service.py`
- Modify: `backend/app/api/workflow_phase6.py`
- Modify: `backend/app/workers/packager.py`
- Modify: `backend/app/workers/minimax_image.py`
- Modify: `backend/app/workers/minimax_video.py`
- Test: `backend/tests/test_phase6.py`

- [ ] **Step 1: 写失败测试，锁定 Phase 6 的最小完整交付面**

```python
def test_phase6_execute_writes_contract_deliverables(client, monkeypatch, tmp_path):
    album_id = _create_album_ready_for_phase6(client, tmp_path)

    monkeypatch.setattr("app.services.agents.runtime.AgentRuntime.run", _fake_phase6_agent_outputs)
    monkeypatch.setattr("app.workers.minimax_image.MiniMaxImageWorker.generate", _fake_image_generate)
    monkeypatch.setattr("app.workers.minimax_video.MiniMaxVideoWorker.generate", _fake_video_generate)

    resp = client.post(f"/api/albums/{album_id}/phases/phase6/execute")
    assert resp.status_code == 200

    workspace = Path(_workspace_for(album_id))
    assert (workspace / "docs" / "promotional-materials.md").exists()
    assert (workspace / "docs" / "artist-story-cn.md").exists()
    assert (workspace / "docs" / "cover-concept.md").exists()
    assert (workspace / "generate" / "covers" / "album-cover-p1.png").exists()
    assert (workspace / "docs" / "promo-video.mp4").exists()
```

- [ ] **Step 2: 跑测试确认当前 Phase 6 还没串起这些产物**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase6.py -v`

Expected: FAIL

- [ ] **Step 3: 在 `phase6_service.py` 中按 skill 的顺序串行执行 6.1→6.7**

```python
def execute_phase6(album, db, run):
    overview = update_album_overview(...)
    promo = generate_promotional_materials(...)
    artist = generate_artist_story(...)
    cover = generate_cover_concept(...)
    cover_prompts = generate_cover_prompts(...)
    cover_images = generate_cover_images(...)
    platform = generate_platform_check(...)
    video = generate_promo_video(...)
    package = package_deliverables(...)
    return {...}
```

- [ ] **Step 4: 真的执行 `phase6_cover_prompt`，并写出 `generate/covers/prompts/index.json`**

```python
output = runtime.run(COVER_PROMPT_AGENT, ctx, expert_run)
for prompt in output["prompts"]:
    prompt_path = covers_prompt_dir / f"album-cover-{prompt['version']}.txt"
```

- [ ] **Step 5: 接入 `MiniMaxImageWorker`，生成 album cover 和 track covers**

```python
for prompt_file in sorted(covers_prompt_dir.glob("*.txt")):
    output_file = resolve_cover_output(prompt_file, workspace)
    worker.generate(prompt_file=prompt_file, output_file=output_file)
```

- [ ] **Step 6: 接入 `MiniMaxVideoWorker`，基于封面首帧输出 `docs/promo-video.mp4`**

```python
video_prompt = build_video_prompt(album_overview, promotional_materials, cover_concept)
worker.generate(video_prompt, workspace / "docs" / "promo-video.mp4", first_frame=workspace / "generate" / "covers" / "album-cover-p1.png")
```

- [ ] **Step 7: 让 `list_deliverables()` 真实检查文件存在性，不再返回静态状态**

```python
return {
    "deliverables": [
        {"file": rel, "status": "done" if (workspace / rel).exists() else "pending"}
        for rel in CONTRACT_DELIVERABLES
    ]
}
```

- [ ] **Step 8: 改 `PackagerWorker`，只打包 contract 要求的物料，而不是整个 workspace**

```python
PACKAGE_FILES = [
    "docs/album-overview.md",
    "docs/promotional-materials.md",
    "docs/cover-concept.md",
    "docs/artist-story-cn.md",
    "docs/artist-story-en.md",
    "docs/artist-story-short.md",
    "docs/artist-story-quotes.md",
    "docs/platform-check.txt",
    "docs/promo-video.mp4",
]
```

- [ ] **Step 9: 运行 Phase 6 测试**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests/test_phase6.py -v`

Expected: PASS

- [ ] **Step 10: Commit**

```bash
git add backend/app/api/workflow_phase6.py backend/app/services/phase6_service.py backend/app/renderers/promotional_materials.py backend/app/renderers/artist_story.py backend/app/renderers/cover_concept.py backend/app/renderers/platform_check.py backend/app/workers/packager.py backend/app/workers/minimax_image.py backend/app/workers/minimax_video.py backend/tests/test_phase6.py
git commit -m "feat: sync full phase6 packaging flow from skill"
```

### Task 7: 用 contract 回归测试锁住同步结果

**Files:**
- Create: `backend/tests/test_contract_outputs.py`
- Modify: `backend/spec/README.md`
- Modify: `README.md`

- [ ] **Step 1: 写回归测试，验证最关键 contract 文件真的存在**

```python
def test_end_to_end_contract_outputs(tmp_path):
    workspace = tmp_path / "album-demo"
    expected = [
        "docs/album-overview.md",
        "songs/T1-出发.md",
        "generate/lyrics/metadata.json",
        "generate/prompts/index.json",
        "generate/loudness-report.txt",
        "docs/promotional-materials.md",
    ]
    for rel in expected:
        assert (workspace / rel).exists(), rel
```

- [ ] **Step 2: 在 `backend/spec/README.md` 里明确“spec 是 app 的单一契约来源”**

```markdown
`backend/spec/FILE_CONTRACTS.md` is the runtime contract for the standalone app.
Phase implementations must read/write files that conform to this document.
```

- [ ] **Step 3: 在根 `README.md` 里补一节“Skill parity status”**

```markdown
## Skill Parity

The standalone app mirrors the mature album-pipeline skill at the business-contract level.
OpenClaw-specific session orchestration is intentionally excluded.
```

- [ ] **Step 4: 跑后端测试总集**

Run: `cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend && pytest tests -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/tests/test_contract_outputs.py backend/spec/README.md README.md
git commit -m "docs: record app contract parity with skill"
```

---

## 执行顺序建议

按下面顺序推进最稳：

1. Task 1
   先补数据模型，不然后续 phase 只能继续吃占位值。
2. Task 2
   先把 Phase 2 做成真正闭环，因为 Phase 3/4/6 都依赖 `songs/TN-*.md`。
3. Task 3
   Phase 3 要把 lyrics contract 变成稳定输入。
4. Task 4
   让 Prompt / music generation 真正建立在 Phase 2/3 的产物之上。
5. Task 5
   把“用户选择”变成系统真相，避免转码错版本。
6. Task 6
   最后打通 packaging，全量生成物料。
7. Task 7
   用回归测试封住同步成果。

---

## 风险与注意事项

1. 当前 app 没有显式迁移系统。
   - 修改 `backend/app/db/models.py` 后，如果你本地已经有旧 SQLite 文件，需要手动清库或补迁移脚本。

2. `songs/` 与 `generate/` 将成为真正的运行时真相。
   - 后续不要再让各个 phase 直接从零猜 context，而是优先读 contract 文件。

3. 需要接受“app 不等于 OpenClaw skill runner”。
   - app 只需要同步业务行为、文件结构和验证规则。
   - 不需要同步 `sessions_spawn`、Feishu 推送、OpenClaw 的 turn 结束机制。

4. Phase 6 的图像/视频 worker 最好全部走可 mock 的接口。
   - 否则测试会严重依赖外部 CLI 和网络环境。

---

## 完成标准

满足以下条件时，可以认为“skill 功能已同步到 app”：

1. `backend/spec/FILE_CONTRACTS.md` 中 Phase 2-6 的关键输出文件都能由 app 自动生成。
2. Phase 2 支持最少 3 轮、最多 6 轮、issue 驱动修订、取最高分版本。
3. Phase 3 会写 `metadata.json` 和 `validation.txt`。
4. Phase 4 会写 `generate/prompts/index.json`，并在 review 失败时阻止 music generation。
5. Phase 5 会真正按用户选中的 `p1/p2/p3` 转码，并输出 `loudness-report.txt`。
6. Phase 6 会生成文本物料、封面 prompt、封面图、promo video，并精确打包 contract 规定的文件。
7. `pytest tests -v` 全绿。

