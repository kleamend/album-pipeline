# Album Pipeline App 外部仓库迁移实施计划

> **给 agent worker 的要求：** 必须使用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans` 逐任务执行本计划。步骤使用复选框语法（`- [ ]`）进行跟踪。

**目标：** 将 `APP/` 迁移到独立仓库 `/home/zhangyj/.openclaw/workspace/album-pipeline-app`，使 App 可以脱离 OpenClaw Skill 仓库独立开发，同时保留 `docs/superpowers/` 历史设计与执行记录，便于后续回顾。

**架构：** 把新的 App 仓库视为一个自包含 module，拥有自己的运行时、workspace、prompt/spec 副本、历史设计文档以及开发文档。Skill 仓库继续作为 OpenClaw 编排 module 存在，但不能成为 App 仓库的运行时依赖。

**技术栈：** Electron、Next.js 14、React 18、TypeScript、Tailwind CSS、FastAPI、SQLAlchemy、Python 3.11、httpx

---

## 前提假设

本计划假设目标仓库根目录为 `/home/zhangyj/.openclaw/workspace/album-pipeline-app`。

你在 Windows 侧看到的同一个目录是：

`\\wsl.localhost\Ubuntu-22.04\home\zhangyj\.openclaw\workspace\album-pipeline-app`

也就是说：
- Linux 侧开发路径：`/home/zhangyj/.openclaw/workspace/album-pipeline-app`
- Windows 侧浏览路径：`\\wsl.localhost\Ubuntu-22.04\home\zhangyj\.openclaw\workspace\album-pipeline-app`

如果你后面又改目标路径，只有 shell 命令里的 `cd`、复制命令和文档中的绝对路径需要调整。仓库内部的相对目录布局建议保持不变。

## 文件结构

### 当前的事实来源

- 当前 App 源码：`/home/zhangyj/.openclaw/workspace/album-pipeline/APP/`
- 当前 Skill 源码：`/home/zhangyj/.openclaw/workspace/album-pipeline/`
- 当前历史设计与执行记录：
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/docs/superpowers/plans/`
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/docs/superpowers/specs/`
- 当前重复定义的业务规则：
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/SKILL.md`
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/FILE_CONTRACTS.md`
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/APP/backend/app/services/agents/definitions/*.py`
  - `/home/zhangyj/.openclaw/workspace/album-pipeline/APP/backend/app/renderers/*.py`

### 目标仓库布局

```text
/home/zhangyj/.openclaw/workspace/album-pipeline-app/
├── README.md
├── .gitignore
├── .env.example
├── electron/
│   └── main.js
├── frontend/
│   ├── package.json
│   ├── next.config.js
│   ├── app/
│   └── src/
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── renderers/
│   │   ├── services/
│   │   └── workers/
│   ├── tests/
│   ├── spec/
│   │   ├── FILE_CONTRACTS.md
│   │   ├── SKILL_TO_AGENT_MAP.md
│   │   └── README.md
│   └── workspace/
└── docs/
    ├── migration-notes.md
    └── superpowers/
        ├── plans/
        └── specs/
```

### 各 module 的职责

- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/electron/`
  - 桌面外壳和本地进程启动。
- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/`
  - 产品 UI 与浏览器侧 API 调用。
- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/app/`
  - workflow module、agent runtime module、worker module、持久化 module。
- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/`
  - 文件契约和 agent 映射的内部副本。这是用来替代对 Skill 仓库隐式依赖的 seam。
- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/docs/superpowers/`
  - 历史设计、计划和规格说明。这个目录不参与运行时加载，但会成为 App 独立开发时的回顾材料。

---

### Task 1: 初始化外部仓库并迁移历史文档

**Files:**
- Copy: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/electron/**`
- Copy: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/**`
- Copy: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/**`
- Copy: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/docs/superpowers/**`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/README.md`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/.gitignore`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/.env.example`

- [ ] **Step 1: 创建目标仓库根目录**

Run:

```bash
mkdir -p /home/zhangyj/.openclaw/workspace/album-pipeline-app
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git init
```

Expected:
- `/home/zhangyj/.openclaw/workspace/album-pipeline-app/.git/` 已存在

- [ ] **Step 2: 复制当前 App 源码，但排除生成产物**

Run:

```bash
rsync -a \
  --exclude 'node_modules' \
  --exclude '.next' \
  --exclude 'out' \
  --exclude 'tsconfig.tsbuildinfo' \
  /home/zhangyj/.openclaw/workspace/album-pipeline/APP/frontend/ \
  /home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/

rsync -a \
  --exclude '.pytest_cache' \
  --exclude '.next' \
  --exclude 'workspace' \
  /home/zhangyj/.openclaw/workspace/album-pipeline/APP/backend/ \
  /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/

rsync -a \
  /home/zhangyj/.openclaw/workspace/album-pipeline/APP/electron/ \
  /home/zhangyj/.openclaw/workspace/album-pipeline-app/electron/
```

Expected:
- 新仓库里存在 `frontend/package.json`
- 新仓库里存在 `backend/pyproject.toml`
- 新仓库里存在 `electron/main.js`
- 不包含 `node_modules/`、`.next/`、以及复制过来的 runtime workspace 数据

- [ ] **Step 3: 复制 `docs/superpowers/` 历史开发记录**

Run:

```bash
mkdir -p /home/zhangyj/.openclaw/workspace/album-pipeline-app/docs

rsync -a \
  /home/zhangyj/.openclaw/workspace/album-pipeline/docs/superpowers/ \
  /home/zhangyj/.openclaw/workspace/album-pipeline-app/docs/superpowers/
```

Expected:
- 新仓库里存在 `docs/superpowers/plans/`
- 新仓库里存在 `docs/superpowers/specs/`
- 你可以在新仓库里直接回顾先前的设计与执行文档

- [ ] **Step 4: 添加根级 `.gitignore`**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/.gitignore`:

```gitignore
.DS_Store
.env
.env.local
.venv/
node_modules/
frontend/.next/
frontend/out/
frontend/tsconfig.tsbuildinfo
backend/.pytest_cache/
backend/workspace/
backend/__pycache__/
**/__pycache__/
*.pyc
*.pyo
*.sqlite3
*.db
dist/
```

- [ ] **Step 5: 添加根级 `README.md`**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/README.md`:

````md
# Album Pipeline App

基于 Electron + Next.js + FastAPI 的独立 Album Pipeline 产品应用。

## 仓库边界

这个仓库被有意设计为独立于 OpenClaw Skill 仓库。

- 运行时不得从 Skill 仓库读取 `SKILL.md`
- 它拥有自己的后端运行时、prompts、specs、workspace 和历史文档
- Skill 仓库只是单独的 authoring / orchestration module

## 开发方式

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

### Electron

```bash
cd frontend
npm run electron:dev
```
````

- [ ] **Step 6: 添加根级 `.env.example`**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/.env.example`:

```dotenv
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api
ALBUM_APP_HOME=/home/zhangyj/.album-pipeline
ALBUM_WORKSPACE=/home/zhangyj/.album-pipeline/workspace
DATABASE_URL=
LLM_API_KEY=
LLM_BASE_URL=https://api.minimaxi.com/v1
LLM_MODEL=gpt-4o
MINIMAX_API_KEY=
```

- [ ] **Step 7: 提交仓库初始化结果**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git add .
git commit -m "chore: bootstrap standalone album pipeline app repo"
```

Expected:
- 新独立仓库完成第一条提交

---

### Task 2: 让运行时路径脱离仓库 checkout

**Files:**
- Modify: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/app/config.py`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/tests/test_config.py`

- [ ] **Step 1: 先写失败的配置测试**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/tests/test_config.py`:

```python
from pathlib import Path

from app import config


def test_resolve_workspace_root_prefers_env(monkeypatch, tmp_path):
    expected = tmp_path / "workspace"
    monkeypatch.setenv("ALBUM_WORKSPACE", str(expected))
    assert config.resolve_workspace_root() == expected


def test_resolve_workspace_root_defaults_to_user_home(monkeypatch):
    monkeypatch.delenv("ALBUM_WORKSPACE", raising=False)
    monkeypatch.delenv("ALBUM_APP_HOME", raising=False)
    assert config.resolve_workspace_root() == Path.home() / ".album-pipeline" / "workspace"
```

- [ ] **Step 2: 运行测试并确认它先失败**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest tests/test_config.py -v
```

Expected:
- FAIL，因为 `resolve_workspace_root` 还不存在

- [ ] **Step 3: 在 `config.py` 中实现显式路径解析**

Replace `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/app/config.py` with:

```python
import os
from pathlib import Path


def resolve_app_home() -> Path:
    return Path(os.getenv("ALBUM_APP_HOME", Path.home() / ".album-pipeline"))


def resolve_workspace_root() -> Path:
    return Path(os.getenv("ALBUM_WORKSPACE", resolve_app_home() / "workspace"))


APP_HOME = resolve_app_home()
WORKSPACE_ROOT = resolve_workspace_root()
WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{WORKSPACE_ROOT}/album_pipeline.db")
```

- [ ] **Step 4: 再次运行配置测试**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
source .venv/bin/activate
pytest tests/test_config.py -v
```

Expected:
- PASS

- [ ] **Step 5: 提交运行时路径 seam**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git add backend/app/config.py backend/tests/test_config.py
git commit -m "refactor: decouple workspace path from repo checkout"
```

---

### Task 3: 清理前端与设置页里的硬编码耦合

**Files:**
- Modify: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/src/api/client.ts`
- Modify: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/app/settings/page.tsx`
- Modify: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/app/api/config.py`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/tests/test_config_api.py`

- [ ] **Step 1: 先写失败的配置 API 测试**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/tests/test_config_api.py`:

```python
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_config_includes_workspace_root():
    response = client.get("/api/config")
    assert response.status_code == 200
    assert response.json()["workspace_root"].endswith("/workspace/projects")


def test_post_config_persists_max_workers():
    response = client.post("/api/config", json={"max_workers": 4})
    assert response.status_code == 200
    assert response.json()["max_workers"] == 4
```

- [ ] **Step 2: 运行配置 API 测试并确认它先失败**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
source .venv/bin/activate
pytest tests/test_config_api.py -v
```

Expected:
- FAIL，因为 `/api/config` 还没有暴露 `workspace_root`
- FAIL，因为 `ConfigUpdate` 还不接受 `max_workers`

- [ ] **Step 3: 扩展配置 API 契约**

Replace `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/app/api/config.py` with:

```python
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from ..config import WORKSPACE_ROOT
from ..services.config_manager import load_config, save_config


router = APIRouter(tags=["config"])


class ConfigUpdate(BaseModel):
    minimax_api_key: Optional[str] = None
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    llm_model: Optional[str] = None
    music_model: Optional[str] = None
    max_workers: Optional[int] = None


@router.get("/config")
def get_config():
    config = load_config()
    return {
        **config,
        "workspace_root": str(WORKSPACE_ROOT / "projects"),
    }


@router.post("/config")
def update_config(update: ConfigUpdate):
    updates = {k: v for k, v in update.model_dump().items() if v is not None}
    return save_config(updates)
```

- [ ] **Step 4: 去掉前端 API 基地址硬编码**

Replace `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/src/api/client.ts` with:

```ts
import type { AlbumProject, NewAlbumInput, PhaseRun, ProviderStatus } from '@/src/types';

const BASE_URL =
  (process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000/api').replace(/\/$/, '');

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const { headers: customHeaders, ...rest } = options ?? {};
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...customHeaders },
    ...rest,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  const contentLength = res.headers.get('content-length');
  if (contentLength === '0' || res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  listAlbums: () => request<AlbumProject[]>('/albums'),
  getAlbum: (id: string) => request<AlbumProject>(`/albums/${id}`),
  createAlbum: (input: NewAlbumInput) =>
    request<AlbumProject>('/albums', { method: 'POST', body: JSON.stringify(input) }),
  deleteAlbum: (id: string) => request<void>(`/albums/${id}`, { method: 'DELETE' }),
  getProviderStatus: () => request<ProviderStatus>('/providers/status'),
  startPhase: (albumId: string, phase: string) =>
    request<PhaseRun>(`/albums/${albumId}/phases/${phase}/start`, { method: 'POST' }),
  executePhase1: (albumId: string) =>
    request<any>(`/albums/${albumId}/phases/phase1/execute`, { method: 'POST' }),
  getPhases: (albumId: string) => request<PhaseRun[]>(`/albums/${albumId}/phases`),
  getTrackRounds: (albumId: string, trackId: string) =>
    request<any>(`/albums/${albumId}/tracks/${trackId}/rounds`),
  getGenerationQueue: (albumId: string) => request<any>(`/albums/${albumId}/generation-queue`),
  confirmConcept: (albumId: string, approved: boolean) =>
    request<{ status: string }>(`/albums/${albumId}/decisions/concept`, {
      method: 'POST',
      body: JSON.stringify({ approved }),
    }),
  getConfig: () => request<any>('/config'),
  updateConfig: (data: Record<string, unknown>) =>
    request<any>('/config', { method: 'POST', body: JSON.stringify(data) }),
  listTakes: (albumId: string) => request<any>(`/albums/${albumId}/takes`),
  selectTake: (albumId: string, trackId: string, version: string) =>
    request<any>(`/albums/${albumId}/takes/select?track_id=${trackId}&version=${version}`, {
      method: 'POST',
    }),
  listDeliverables: (albumId: string) => request<any>(`/albums/${albumId}/deliverables`),
};
```

- [ ] **Step 5: 去掉设置页里的 workspace 显示硬编码**

Edit `/home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend/app/settings/page.tsx` with these changes:

```tsx
const [workspaceRoot, setWorkspaceRoot] = useState('');
```

```tsx
setWorkspaceRoot(data.workspace_root || '');
```

```tsx
<div className="input-field font-mono text-muted cursor-default">
  {workspaceRoot || '~/.album-pipeline/workspace/projects'}
</div>
```

- [ ] **Step 6: 运行后端测试和前端构建**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
source .venv/bin/activate
pytest tests/test_config.py tests/test_config_api.py -v

cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend
npm ci
npm run build
```

Expected:
- Backend tests PASS
- Frontend build 成功

- [ ] **Step 7: 提交配置 seam**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git add backend/app/api/config.py backend/tests/test_config_api.py frontend/src/api/client.ts frontend/app/settings/page.tsx
git commit -m "refactor: remove hardcoded app config coupling"
```

---

### Task 4: 把 Pipeline Spec 与迁移说明内置到 App 仓库

**Files:**
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/README.md`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/FILE_CONTRACTS.md`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/SKILL_TO_AGENT_MAP.md`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline-app/docs/migration-notes.md`

- [ ] **Step 1: 创建 `backend/spec` 目录**

Run:

```bash
mkdir -p /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec
mkdir -p /home/zhangyj/.openclaw/workspace/album-pipeline-app/docs
```

Expected:
- 已存在 `backend/spec/`
- 已存在 `docs/`

- [ ] **Step 2: 把当前文件契约复制进 App 仓库**

Run:

```bash
cp /home/zhangyj/.openclaw/workspace/album-pipeline/FILE_CONTRACTS.md \
  /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/FILE_CONTRACTS.md
```

Expected:
- App 仓库拥有自己的一份 `FILE_CONTRACTS.md`

- [ ] **Step 3: 添加固定 seam 的 spec README**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/README.md`:

```md
# Pipeline Spec

这个目录是独立 App 对 Album Pipeline 业务规范的内部副本。

## 规则

- App 运行时不得读取 OpenClaw Skill 仓库中的 `SKILL.md`
- prompts、file contracts 或 phase 行为的变更，必须被显式复制或迁移到这里
- 这个目录是 App module 承载共享业务规则的 leverage seam

## 内容

- `FILE_CONTRACTS.md`：文件布局和产物契约
- `SKILL_TO_AGENT_MAP.md`：原始 skill module 到 app agent definition 的映射
```

- [ ] **Step 4: 添加 Skill module 到 App module 的显式映射**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/backend/spec/SKILL_TO_AGENT_MAP.md`:

```md
# Skill To Agent Map

| Skill Repo Module | App Repo Module |
|---|---|
| `album-concept/SKILL.md` | `backend/app/services/agents/definitions/phase1_creative.py`, `phase1_market.py`, `phase1_music.py`, `phase1_reviewer.py` |
| `song-expert-lyrics/SKILL.md` | `backend/app/services/agents/definitions/phase2_lyrics.py` |
| `song-expert-arrangement/SKILL.md` | `backend/app/services/agents/definitions/phase2_arrangement.py` |
| `song-expert-rhyme/SKILL.md` | `backend/app/services/agents/definitions/phase2_rhyme.py` |
| `song-expert-market/SKILL.md` | `backend/app/services/agents/definitions/phase2_market.py` |
| `song-expert-scoring/SKILL.md` | `backend/app/services/agents/definitions/phase2_scoring.py` |
| `lyrics-formatter/SKILL.md` | `backend/app/services/agents/definitions/phase3_formatter.py` |
| `phase4-prompt-generator/SKILL.md` | `backend/app/services/agents/definitions/phase4_prompt_gen.py` |
| `phase4-prompt-reviewer/SKILL.md` | `backend/app/services/agents/definitions/phase4_prompt_review.py` |
| `phase6-promotional-writer/SKILL.md` | `backend/app/services/agents/definitions/phase6_promo.py` |
| `phase6-artist-story-writer/SKILL.md` | `backend/app/services/agents/definitions/phase6_artist.py` |
| `phase6-cover-designer/SKILL.md` | `backend/app/services/agents/definitions/phase6_cover_concept.py` |
| `phase6-cover-prompt-generator/SKILL.md` | `backend/app/services/agents/definitions/phase6_cover_prompt.py` |
| `phase6-platform-checker/SKILL.md` | `backend/app/services/agents/definitions/phase6_platform.py` |
```

- [ ] **Step 5: 添加迁移说明**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline-app/docs/migration-notes.md`:

```md
# Migration Notes

## 已迁移内容

- `APP/electron` -> `electron/`
- `APP/frontend` -> `frontend/`
- `APP/backend` -> `backend/`
- `docs/superpowers/plans` -> `docs/superpowers/plans`
- `docs/superpowers/specs` -> `docs/superpowers/specs`

## 留在原仓库中的内容

- OpenClaw Skill 入口
- 仅属于 Skill 的 orchestration 语言
- 根目录 `SKILL.md`

## 第一阶段迁移的非目标

- 不重写 agent system
- 不在迁移过程中重新设计 Phase 2-6
- 在独立仓库通过 smoke test 之前，不删除旧仓库里的 in-repo app
```

- [ ] **Step 6: 提交内部 spec seam**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git add backend/spec docs/migration-notes.md
git commit -m "docs: vendor pipeline spec into standalone app repo"
```

---

### Task 5: 在切换开发前跑独立 smoke test

**Files:**
- No source changes

- [ ] **Step 1: 运行后端测试套件**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
source .venv/bin/activate
pytest -v
```

Expected:
- 测试套件通过

- [ ] **Step 2: 运行前端生产构建**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend
npm ci
npm run build
```

Expected:
- Next.js build 成功，且不再依赖旧仓库里的硬编码路径假设

- [ ] **Step 3: 手动启动后端**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/backend
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Expected:
- FastAPI 成功启动在 `http://127.0.0.1:8000`

- [ ] **Step 4: 手动启动前端**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend
npm run dev
```

Expected:
- Frontend 成功启动在 `http://localhost:3000`

- [ ] **Step 5: 以开发模式启动 Electron**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app/frontend
npm run electron:dev
```

Expected:
- Electron 成功打开
- 它会从同级目录 `../backend` 启动后端
- App shell 从 Next 开发服务器加载成功

- [ ] **Step 6: 提交已验证的迁移状态**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline-app
git add .
git commit -m "chore: verify standalone app migration"
```

---

### Task 6: 冻结旧仓库边界

**Files:**
- Modify: `/home/zhangyj/.openclaw/workspace/album-pipeline/APP/README.md`
- Create: `/home/zhangyj/.openclaw/workspace/album-pipeline/docs/app-repo-pointer.md`

- [ ] **Step 1: 在旧仓库里添加指向新仓库的说明文档**

Create `/home/zhangyj/.openclaw/workspace/album-pipeline/docs/app-repo-pointer.md`:

```md
# App Repo Pointer

独立的 Album Pipeline App 现在已经迁移到本仓库之外。

## 开发规则

- 不要继续在本仓库的 `APP/` 下进行主动开发
- 请改用外部独立仓库
- 除非是有意进行同步，否则本仓库只保留 Skill 侧工作
```

- [ ] **Step 2: 在旧 app README 顶部增加提示**

Insert at the top of `/home/zhangyj/.openclaw/workspace/album-pipeline/APP/README.md`:

```md
> Status: this in-repo app copy is deprecated for active development after the external repo migration.
> Use the standalone app repo for ongoing implementation work.
```

- [ ] **Step 3: 提交旧仓库边界说明**

Run:

```bash
cd /home/zhangyj/.openclaw/workspace/album-pipeline
git add APP/README.md docs/app-repo-pointer.md
git commit -m "docs: point app development to external repo"
```

---

## 迁移完成判定标准

- 已存在独立仓库 `/home/zhangyj/.openclaw/workspace/album-pipeline-app`
- 独立仓库包含 `electron/`、`frontend/`、`backend/`、`backend/spec/` 和根级文档
- 独立仓库包含 `docs/superpowers/plans/` 与 `docs/superpowers/specs/`
- 独立仓库运行时不再依赖 Skill 仓库
- API base URL 和 workspace path 不再硬编码到旧仓库
- Backend tests 通过
- Frontend build 通过
- Electron 开发模式启动正常
- 旧仓库已经明确告知后续贡献者：App 开发已迁出
