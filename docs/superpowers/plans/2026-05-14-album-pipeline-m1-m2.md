# Album Pipeline App M1+M2 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development 或 superpowers:executing-plans 逐任务实现。步骤使用 checkbox (`- [ ]`) 语法跟踪。

**Goal:** 为 Album Pipeline 构建桌面 App 骨架——主页面 + 项目系统 + Phase 1 概念生成完整流程。

**Architecture:** Electron 壳管理 Python FastAPI 后端子进程；Next.js 前端通过 REST API + SSE 与后端通信；SQLite 存储项目元数据；Agent Runtime 封装 LLM 调用生成结构化 JSON。

**Tech Stack:** Electron, Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Framer Motion, Zustand, Python 3.11+, FastAPI, SQLAlchemy, SQLite, transitions (状态机), OpenAI-compatible SDK (LLM provider)

---

## 文件结构

```
APP/
├── frontend/
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── postcss.config.js
│   ├── app/
│   │   ├── layout.tsx              # 根布局：字体加载 + 全局样式
│   │   ├── globals.css             # Tailwind + 自定义动画 + 字体变量
│   │   ├── page.tsx                # 主页面（Hero + 最近项目）
│   │   ├── albums/
│   │   │   ├── page.tsx            # 过往专辑列表
│   │   │   ├── new/
│   │   │   │   └── page.tsx        # 新建专辑向导（5步）
│   │   │   └── [albumId]/
│   │   │       ├── page.tsx        # 专辑 Dashboard（三栏）
│   │   │       └── concept/
│   │   │           └── page.tsx    # Phase 1 概念页
│   │   ├── settings/
│   │   │   └── page.tsx            # 设置页
│   │   └── components/
│   │       ├── Sidebar.tsx         # 侧栏导航
│   │       ├── Hero.tsx            # 主页面 Hero 动画
│   │       ├── ProviderStatus.tsx  # MiniMax/网易云状态
│   │       ├── RecentProjects.tsx  # 最近项目卡片
│   │       ├── NewAlbumWizard.tsx  # 5步向导
│   │       ├── AlbumDashboard.tsx  # Dashboard 布局
│   │       ├── PhaseTimeline.tsx   # Phase 进度时间线
│   │       ├── TrackList.tsx       # 曲目列表
│   │       ├── ArtifactPanel.tsx   # 产物面板
│   │       └── ConceptReview.tsx   # 概念确认组件
│   ├── src/
│   │   ├── api/
│   │   │   └── client.ts          # REST API 客户端
│   │   ├── stores/
│   │   │   └── appStore.ts        # Zustand store
│   │   └── types/
│   │       └── index.ts           # TypeScript 类型定义
│   └── public/
│       └── fonts/                  # 本地字体文件
├── backend/
│   ├── pyproject.toml
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI 入口 + CORS
│   │   ├── config.py              # 配置管理
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── albums.py          # 专辑 CRUD
│   │   │   ├── providers.py       # MiniMax 状态检测
│   │   │   └── workflow.py        # Phase 工作流触发
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── orchestrator.py    # 工作流编排
│   │   │   └── state_machine.py   # transitions 状态机
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py      # SQLite 连接
│   │   │   └── models.py          # SQLAlchemy 模型
│   │   ├── schemas/
│   │   │   └── __init__.py        # Pydantic schemas
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── agents/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── runtime.py     # Agent Runtime
│   │   │   │   └── definitions/
│   │   │   │       ├── __init__.py
│   │   │   │       ├── phase1_creative.py
│   │   │   │       ├── phase1_market.py
│   │   │   │       ├── phase1_music.py
│   │   │   │       └── phase1_reviewer.py
│   │   │   └── providers/
│   │   │       ├── __init__.py
│   │   │       └── minimax.py     # MiniMax CLI 检测
│   │   └── renderers/
│   │       ├── __init__.py
│   │       └── album_overview.py  # JSON → Markdown 渲染器
│   └── tests/
│       ├── __init__.py
│       ├── test_state_machine.py
│       ├── test_agent_runtime.py
│       └── test_api_albums.py
└── electron/
    └── main.js                     # Electron 主进程
```

---

### Task 1: 项目脚手架 — 前端 Next.js 初始化

**Files:**
- Create: `APP/frontend/package.json`
- Create: `APP/frontend/tsconfig.json`
- Create: `APP/frontend/next.config.js`
- Create: `APP/frontend/tailwind.config.ts`
- Create: `APP/frontend/postcss.config.js`
- Create: `APP/frontend/app/globals.css`
- Create: `APP/frontend/app/layout.tsx`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "album-pipeline-app",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev -p 3000",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "next": "^14.2.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "framer-motion": "^11.0.0",
    "zustand": "^4.5.0"
  },
  "devDependencies": {
    "typescript": "^5.4.0",
    "@types/node": "^20.0.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0"
  }
}
```

- [ ] **Step 2: 运行 npm install**

```bash
cd APP/frontend && npm install
```

- [ ] **Step 3: 创建 tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{"name": "next"}],
    "paths": {"@/*": ["./*"]}
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
```

- [ ] **Step 4: 创建 next.config.js**

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export',
  images: { unoptimized: true },
};

module.exports = nextConfig;
```

- [ ] **Step 5: 创建 postcss.config.js**

```javascript
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
```

- [ ] **Step 6: 创建 tailwind.config.ts**

```typescript
import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        surface: { DEFAULT: '#0d0c12', light: '#12121f', border: '#1e293b' },
        accent: { orange: '#fb923c', pink: '#f472b6', purple: '#c084fc' },
        muted: { DEFAULT: '#94a3b8', dim: '#64748b' },
      },
      fontFamily: {
        display: ['Playfair Display', 'serif'],
        sans: ['Inter', 'Noto Sans SC', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      animation: {
        'fade-in-up': 'fadeInUp 0.5s ease-out both',
        'pulse-soft': 'pulse 2s ease-in-out infinite',
        'gradient-shift': 'gradientShift 3s ease infinite',
        shimmer: 'shimmer 2s ease-in-out infinite',
        'hero-breathe': 'float 8s ease-in-out infinite',
      },
      keyframes: {
        fadeInUp: { from: { opacity: '0', transform: 'translateY(12px)' }, to: { opacity: '1', transform: 'translateY(0)' } },
        pulse: { '0%,100%': { opacity: '1' }, '50%': { opacity: '0.4' } },
        gradientShift: { '0%,100%': { backgroundPosition: '0% 50%' }, '50%': { backgroundPosition: '100% 50%' } },
        shimmer: { '0%': { backgroundPosition: '-200% 0' }, '100%': { backgroundPosition: '200% 0' } },
        float: { '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-4px)' } },
      },
    },
  },
  plugins: [],
};

export default config;
```

- [ ] **Step 7: 创建 globals.css**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Noto+Sans+SC:wght@300;400;500;600;700;900&family=JetBrains+Mono:wght@400;500;600&family=Playfair+Display:wght@400;600;700;800&display=swap');

@layer base {
  body {
    @apply bg-surface text-white font-sans antialiased;
  }
}

@layer components {
  .btn-primary {
    @apply px-7 py-3 rounded-xl font-semibold text-sm text-white;
    background: linear-gradient(135deg, #fb923c, #f472b6);
    background-size: 200% 200%;
    animation: gradientShift 3s ease infinite;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }
  .btn-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(251, 146, 60, 0.25);
  }
  .btn-secondary {
    @apply px-6 py-3 rounded-xl font-medium text-sm text-muted border;
    background: rgba(255, 255, 255, 0.03);
    border-color: #334155;
    transition: all 0.2s ease;
  }
  .btn-secondary:hover {
    border-color: #64748b;
    color: #e2e8f0;
    background: rgba(255, 255, 255, 0.05);
  }
  .card {
    @apply rounded-xl border p-5;
    background: #12121f;
    border-color: #1e293b;
    transition: all 0.25s ease;
  }
  .card:hover {
    border-color: rgba(251, 146, 60, 0.15);
    transform: translateY(-2px);
  }
}
```

- [ ] **Step 8: 创建 layout.tsx**

```tsx
import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Album Pipeline',
  description: 'AI music album production pipeline',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh">
      <body>{children}</body>
    </html>
  );
}
```

- [ ] **Step 9: 验证**

```bash
cd APP/frontend && npx next build
```

期望：构建成功，无错误。

- [ ] **Step 10: Commit**

```bash
git add APP/frontend/package.json APP/frontend/tsconfig.json APP/frontend/next.config.js APP/frontend/tailwind.config.ts APP/frontend/postcss.config.js APP/frontend/app/globals.css APP/frontend/app/layout.tsx
git commit -m "feat: scaffold Next.js frontend with Tailwind and Framer Motion"
```

---

### Task 2: TypeScript 类型定义 + Zustand Store + API 客户端

**Files:**
- Create: `APP/frontend/src/types/index.ts`
- Create: `APP/frontend/src/api/client.ts`
- Create: `APP/frontend/src/stores/appStore.ts`

- [ ] **Step 1: 创建类型定义**

`APP/frontend/src/types/index.ts`:

```typescript
export type ProviderStatus = 'not_configured' | 'api_key_missing' | 'cli_missing' | 'ready' | 'error';

export type PipelinePhase = 'phase1' | 'phase2' | 'phase3' | 'phase4' | 'phase5' | 'phase6';

export type PhaseStatus = 'pending' | 'running' | 'waiting_user' | 'failed' | 'completed' | 'skipped';

export type TrackStatus = 'planned' | 'round_running' | 'needs_revision' | 'finalized' | 'needs_review';

export type LanguageMode = 'chinese' | 'english' | 'bilingual' | 'instrumental';

export interface AlbumProject {
  id: string;
  title: string | null;
  titleEn: string | null;
  slug: string;
  status: ProjectStatus;
  languageMode: LanguageMode;
  trackCount: number;
  currentPhase: PipelinePhase | null;
  workspacePath: string;
  createdAt: string;
  updatedAt: string;
}

export type ProjectStatus =
  | 'draft'
  | 'concept_running'
  | 'concept_review'
  | 'songwriting_running'
  | 'lyrics_ready'
  | 'music_generating'
  | 'listening_review'
  | 'transcoding'
  | 'packaging'
  | 'completed'
  | 'failed'
  | 'archived';

export interface PhaseRun {
  id: string;
  albumId: string;
  phase: PipelinePhase;
  status: PhaseStatus;
  startedAt: string | null;
  completedAt: string | null;
  errorMessage: string | null;
}

export interface Track {
  id: string;
  albumId: string;
  index: number;
  title: string;
  titleEn: string | null;
  language: 'chinese' | 'english' | 'bilingual' | 'instrumental';
  narrativeAxis: string;
  coreHook: string;
  emotionalArc: string;
  arrangementStyle: string;
  score: number | null;
  status: TrackStatus;
}

export interface Artifact {
  id: string;
  albumId: string;
  trackId: string | null;
  phase: PipelinePhase;
  kind: string;
  version: number;
  path: string;
  title: string;
  createdAt: string;
}

export interface NewAlbumInput {
  theme: string;
  notes?: string;
  trackCount: number;
  language: LanguageMode;
  hasInstrumental: boolean;
  referenceStyle?: string;
  targetAudience?: string;
  publishTarget: 'netease' | 'qq' | 'none';
  generateCover: boolean;
  generateVideo: boolean;
  generateCopy: boolean;
}

export interface ConceptResult {
  albumNameCn: string;
  albumNameEn: string;
  coreConcept: string;
  coreParadox: string;
  narrativeAxes: { name: string; meaning: string; trackIndices: number[] }[];
  tracks: { index: number; name: string; nameEn: string; hook: string; direction: string; emotionalArc: string; arrangementStyle: string; estimatedDuration: string }[];
  marketPositioning: string;
  targetAudience: string;
  competitiveDifferentiation: string;
  coreCommunicationConcept: string;
  englishInfo: { albumDescription: string; creatorsNote: string; trackOneLiners: { index: number; title: string; oneLiner: string }[] };
  tonalMainLine: { primary: string; distribution: Record<number, string>; logic: string };
  score: { conceptualOriginality: number; narrativeCoherence: number; marketPotential: number; musicalConsistency: number; total: number };
}
```

- [ ] **Step 2: 创建 API 客户端**

`APP/frontend/src/api/client.ts`:

```typescript
const BASE_URL = 'http://localhost:8000/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  // Albums
  listAlbums: () => request<AlbumProject[]>('/albums'),
  getAlbum: (id: string) => request<AlbumProject>(`/albums/${id}`),
  createAlbum: (input: NewAlbumInput) => request<AlbumProject>('/albums', { method: 'POST', body: JSON.stringify(input) }),
  deleteAlbum: (id: string) => request<void>(`/albums/${id}`, { method: 'DELETE' }),

  // Providers
  getProviderStatus: () => request<{ minimax: ProviderStatus; netease: string }>('/providers/status'),

  // Workflow
  startPhase: (albumId: string, phase: string) =>
    request<PhaseRun>(`/albums/${albumId}/phases/${phase}/start`, { method: 'POST' }),
  getPhases: (albumId: string) => request<PhaseRun[]>(`/albums/${albumId}/phases`),
  confirmConcept: (albumId: string, approved: boolean) =>
    request<{ status: string }>(`/albums/${albumId}/decisions/concept`, { method: 'POST', body: JSON.stringify({ approved }) }),
};
```

- [ ] **Step 3: 创建 Zustand Store**

`APP/frontend/src/stores/appStore.ts`:

```typescript
import { create } from 'zustand';

interface AppState {
  // Current route context
  currentAlbumId: string | null;
  setCurrentAlbumId: (id: string | null) => void;

  // Provider status (cached)
  minimaxStatus: ProviderStatus;
  setMinimaxStatus: (s: ProviderStatus) => void;

  // Recent albums (cached)
  recentAlbums: AlbumProject[];
  setRecentAlbums: (albums: AlbumProject[]) => void;

  // Theme
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  currentAlbumId: null,
  setCurrentAlbumId: (id) => set({ currentAlbumId: id }),

  minimaxStatus: 'not_configured',
  setMinimaxStatus: (s) => set({ minimaxStatus: s }),

  recentAlbums: [],
  setRecentAlbums: (albums) => set({ recentAlbums: albums }),

  sidebarCollapsed: false,
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
}));
```

- [ ] **Step 4: 验证 TypeScript 编译**

```bash
cd APP/frontend && npx tsc --noEmit
```

期望：无类型错误。

- [ ] **Step 5: Commit**

```bash
git add APP/frontend/src/
git commit -m "feat: add TypeScript types, API client, and Zustand store"
```

---

### Task 3: 主页面组件 — Sidebar + Hero + ProviderStatus + RecentProjects

**Files:**
- Create: `APP/frontend/app/components/Sidebar.tsx`
- Create: `APP/frontend/app/components/Hero.tsx`
- Create: `APP/frontend/app/components/ProviderStatus.tsx`
- Create: `APP/frontend/app/components/RecentProjects.tsx`
- Modify: `APP/frontend/app/page.tsx`

- [ ] **Step 1: 创建 Sidebar 组件**

`APP/frontend/app/components/Sidebar.tsx`:

```tsx
'use client';

import { useAppStore } from '@/src/stores/appStore';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function Sidebar() {
  const { sidebarCollapsed, currentAlbumId } = useAppStore();
  const pathname = usePathname();

  const navItems = [
    { href: '/', label: '🏠', tooltip: '主页' },
    { href: '/albums', label: '📁', tooltip: '过往专辑' },
    { href: '/settings', label: '⚙️', tooltip: '设置' },
  ];

  if (currentAlbumId) {
    navItems.splice(2, 0, { href: `/albums/${currentAlbumId}`, label: '📦', tooltip: '当前专辑' });
  }

  return (
    <aside className={`flex flex-col items-center border-r border-surface-border py-6 transition-all duration-300 ${sidebarCollapsed ? 'w-14' : 'w-14'}`}>
      <div className="mb-8">
        <div className="w-7 h-7 rounded-md bg-gradient-to-br from-accent-orange to-accent-pink" />
      </div>
      <nav className="flex flex-col gap-5 flex-1">
        {navItems.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className={`w-9 h-9 rounded-lg flex items-center justify-center transition-all duration-200 text-sm ${
              pathname === item.href
                ? 'bg-accent-orange/10 border border-accent-orange/20 text-accent-orange'
                : 'bg-transparent text-muted-dim hover:bg-white/5 hover:text-muted'
            }`}
            title={item.tooltip}
          >
            {item.label}
          </Link>
        ))}
      </nav>
      <div className="w-5 h-5 rounded bg-surface-border" />
    </aside>
  );
}
```

- [ ] **Step 2: 创建 Hero 组件**

`APP/frontend/app/components/Hero.tsx`:

```tsx
'use client';

import { motion } from 'framer-motion';
import Link from 'next/link';

export default function Hero() {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-surface-border bg-surface-light p-10 mb-8">
      <div
        className="absolute inset-0 opacity-30 animate-hero-breathe"
        style={{
          background:
            'radial-gradient(ellipse at 30% 50%, rgba(251,146,60,0.08) 0%, transparent 50%), radial-gradient(ellipse at 70% 30%, rgba(244,114,182,0.06) 0%, transparent 50%)',
        }}
      />
      <div className="relative z-10">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <h1 className="font-display text-3xl font-bold text-white mb-2">HELLO，</h1>
        </motion.div>
        <motion.p
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="text-muted text-base mb-3"
        >
          今天你想要如何用音乐改变世界呢
        </motion.p>
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.35 }}
          className="text-muted-dim text-sm mb-8"
        >
          从一个念头开始，完成一张可发布的 AI 专辑。
        </motion.p>
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.5 }}
          className="flex gap-3"
        >
          <Link href="/albums/new" className="btn-primary">
            制作新专辑
          </Link>
          <Link href="/albums" className="btn-secondary">
            回顾过往专辑
          </Link>
        </motion.div>
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 创建 ProviderStatus 组件**

`APP/frontend/app/components/ProviderStatus.tsx`:

```tsx
'use client';

import { useEffect, useState } from 'react';
import { api } from '@/src/api/client';
import { useAppStore } from '@/src/stores/appStore';

const statusConfig: Record<string, { color: string; label: string }> = {
  ready: { color: 'bg-green-500', label: 'MiniMax Ready' },
  cli_missing: { color: 'bg-yellow-500', label: 'CLI 未检测到' },
  api_key_missing: { color: 'bg-red-500', label: 'API Key 缺失' },
  not_configured: { color: 'bg-gray-500', label: '未配置' },
  error: { color: 'bg-red-500', label: '连接错误' },
};

export default function ProviderStatus() {
  const { minimaxStatus, setMinimaxStatus } = useAppStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getProviderStatus()
      .then((data) => setMinimaxStatus(data.minimax))
      .catch(() => setMinimaxStatus('error'))
      .finally(() => setLoading(false));
  }, [setMinimaxStatus]);

  const cfg = statusConfig[minimaxStatus] || statusConfig.not_configured;

  return (
    <div className="flex items-center gap-4 px-4 py-3 bg-surface-light rounded-xl border border-surface-border">
      <div className="flex items-center gap-2">
        <div className={`w-2 h-2 rounded-full ${loading ? 'animate-pulse-soft' : ''} ${cfg.color}`} />
        <span className="text-xs font-medium text-muted">{loading ? '检测中...' : cfg.label}</span>
      </div>
      <div className="flex-1" />
      <span className="text-xs text-muted-dim">
        网易云 <span className="text-yellow-400">未连接</span>
      </span>
    </div>
  );
}
```

- [ ] **Step 4: 创建 RecentProjects 组件**

`APP/frontend/app/components/RecentProjects.tsx`:

```tsx
'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/src/api/client';
import { useAppStore } from '@/src/stores/appStore';

const statusLabels: Record<string, string> = {
  draft: '草稿',
  concept_running: '概念生成中',
  concept_review: '待确认概念',
  songwriting_running: '单曲创作中',
  lyrics_ready: '歌词已就绪',
  music_generating: '音乐生成中',
  listening_review: '听选中',
  transcoding: '转码中',
  packaging: '打包中',
  completed: '已完成',
};

export default function RecentProjects() {
  const { recentAlbums, setRecentAlbums } = useAppStore();

  useEffect(() => {
    api.listAlbums().then(setRecentAlbums).catch(() => {});
  }, [setRecentAlbums]);

  if (recentAlbums.length === 0) return null;

  return (
    <div className="mt-8">
      <h2 className="text-xs font-semibold text-muted-dim uppercase tracking-widest mb-4">最近项目</h2>
      <div className="grid grid-cols-3 gap-4">
        {recentAlbums.slice(0, 6).map((album) => (
          <Link key={album.id} href={`/albums/${album.id}`} className="card group">
            <div className="w-full aspect-square rounded-lg bg-gradient-to-br from-accent-orange/10 to-accent-pink/5 mb-3 flex items-center justify-center">
              <span className="font-display text-xl font-bold text-accent-orange/30">
                {album.title || '?'}
              </span>
            </div>
            <h3 className="text-sm font-semibold text-white group-hover:text-accent-orange transition-colors">
              {album.title || '未命名专辑'}
            </h3>
            <p className="text-xs text-muted-dim mt-1">
              {statusLabels[album.status] || album.status} · {album.trackCount} 首
            </p>
          </Link>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 5: 组装主页面**

`APP/frontend/app/page.tsx`:

```tsx
import Sidebar from './components/Sidebar';
import Hero from './components/Hero';
import ProviderStatus from './components/ProviderStatus';
import RecentProjects from './components/RecentProjects';

export default function HomePage() {
  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8">
        <Hero />
        <ProviderStatus />
        <RecentProjects />
      </main>
    </div>
  );
}
```

- [ ] **Step 6: 验证构建**

```bash
cd APP/frontend && npx next build
```

期望：构建成功。

- [ ] **Step 7: Commit**

```bash
git add APP/frontend/app/
git commit -m "feat: add main page with sidebar, hero, provider status, and recent projects"
```

---

### Task 4: 新建专辑向导 + 过往专辑列表

**Files:**
- Create: `APP/frontend/app/albums/page.tsx`
- Create: `APP/frontend/app/albums/new/page.tsx`
- Create: `APP/frontend/app/components/NewAlbumWizard.tsx`

- [ ] **Step 1: 创建过往专辑列表页**

`APP/frontend/app/albums/page.tsx`:

```tsx
'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import Sidebar from '../components/Sidebar';
import { api } from '@/src/api/client';

const filters = ['全部', '制作中', '等待确认', '已完成', '失败'];

export default function AlbumsPage() {
  const [albums, setAlbums] = useState<AlbumProject[]>([]);
  const [filter, setFilter] = useState('全部');

  useEffect(() => {
    api.listAlbums().then(setAlbums).catch(() => {});
  }, []);

  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8">
        <h1 className="font-display text-2xl font-bold text-white mb-2">过往专辑</h1>
        <p className="text-muted-dim text-sm mb-8">管理你的所有 AI 专辑项目</p>

        <div className="flex gap-2 mb-6">
          {filters.map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-4 py-2 rounded-full text-xs font-medium transition-colors ${
                filter === f
                  ? 'bg-accent-orange/10 border border-accent-orange/20 text-accent-orange'
                  : 'bg-surface-light border border-surface-border text-muted-dim hover:text-muted'
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-4 gap-4">
          {albums.map((album) => (
            <Link key={album.id} href={`/albums/${album.id}`} className="card group">
              <div className="w-full aspect-square rounded-lg bg-gradient-to-br from-accent-orange/10 to-accent-pink/5 mb-3 flex items-center justify-center">
                <span className="font-display text-2xl font-bold text-accent-orange/20">
                  {album.title || '?'}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-white">{album.title || '未命名'}</h3>
              <p className="text-xs text-muted-dim mt-1">{album.trackCount} 首 · {album.languageMode}</p>
              <p className="text-xs text-muted-dim mt-0.5">{new Date(album.updatedAt).toLocaleDateString('zh-CN')}</p>
            </Link>
          ))}
        </div>
      </main>
    </div>
  );
}
```

- [ ] **Step 2: 创建新建专辑向导（5步）**

`APP/frontend/app/components/NewAlbumWizard.tsx`:

```tsx
'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useRouter } from 'next/navigation';
import { api } from '@/src/api/client';

const STEPS = ['核心主题', '曲目 & 语言', '风格 & 听众', '发布计划', '确认创建'];

export default function NewAlbumWizard() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    theme: '',
    notes: '',
    trackCount: 3,
    language: 'chinese' as LanguageMode,
    hasInstrumental: false,
    referenceStyle: '',
    targetAudience: '',
    publishTarget: 'none' as 'netease' | 'qq' | 'none',
    generateCover: true,
    generateVideo: false,
    generateCopy: true,
  });

  const update = (field: string, value: unknown) => setForm((f) => ({ ...f, [field]: value }));

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      const album = await api.createAlbum(form);
      router.push(`/albums/${album.id}/concept`);
    } catch (e) {
      console.error(e);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      {/* Step indicator */}
      <div className="flex border-b border-surface-border mb-8">
        {STEPS.map((label, i) => (
          <div
            key={i}
            className={`flex-1 text-center pb-3 text-xs font-medium transition-colors ${
              i === step
                ? 'text-accent-orange border-b-2 border-accent-orange'
                : i < step
                ? 'text-green-400'
                : 'text-muted-dim'
            }`}
          >
            {i + 1}. {label}
          </div>
        ))}
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={step}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          transition={{ duration: 0.2 }}
        >
          {/* Step 0: Core theme */}
          {step === 0 && (
            <div>
              <h2 className="text-lg font-semibold text-white mb-2">你想做什么样的专辑？</h2>
              <p className="text-muted-dim text-sm mb-6">用一两句话描述专辑的主题、情绪或故事</p>
              <label className="block text-sm text-muted mb-2">专辑主题 / 核心概念 *</label>
              <textarea
                className="w-full h-28 bg-surface-light border border-surface-border rounded-xl p-4 text-white text-sm resize-none focus:border-accent-orange/40 focus:outline-none transition-colors"
                placeholder="例：关于"离开"这个概念——不是物理上的移动，而是心理上的断舍离。用 3 首歌讲述一个人从被困住到走出来的过程。"
                value={form.theme}
                onChange={(e) => update('theme', e.target.value)}
              />
              <label className="block text-sm text-muted mt-4 mb-2">补充说明（可选）</label>
              <textarea
                className="w-full h-16 bg-surface-light border border-surface-border rounded-xl p-4 text-white text-sm resize-none focus:border-accent-orange/40 focus:outline-none transition-colors"
                placeholder="任何你想补充的灵感、情绪方向..."
                value={form.notes}
                onChange={(e) => update('notes', e.target.value)}
              />
            </div>
          )}

          {/* Step 1: Tracks & language */}
          {step === 1 && (
            <div>
              <h2 className="text-lg font-semibold text-white mb-6">曲目和语言设置</h2>
              <div className="mb-6">
                <label className="block text-sm text-muted mb-3">曲目数量</label>
                <div className="flex gap-3">
                  {[3, 5, 8, 12].map((n) => (
                    <button
                      key={n}
                      onClick={() => update('trackCount', n)}
                      className={`px-5 py-2 rounded-lg text-sm font-medium transition-colors ${
                        form.trackCount === n
                          ? 'bg-accent-orange/10 border border-accent-orange text-accent-orange'
                          : 'bg-surface-light border border-surface-border text-muted-dim hover:text-muted'
                      }`}
                    >
                      {n} 首
                    </button>
                  ))}
                </div>
              </div>
              <div className="mb-6">
                <label className="block text-sm text-muted mb-3">专辑语言</label>
                <div className="flex gap-2 flex-wrap">
                  {[
                    { value: 'chinese', label: '中文' },
                    { value: 'english', label: '英文' },
                    { value: 'bilingual', label: '中英双语' },
                    { value: 'instrumental', label: '纯音乐' },
                  ].map((opt) => (
                    <button
                      key={opt.value}
                      onClick={() => update('language', opt.value)}
                      className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                        form.language === opt.value
                          ? 'bg-accent-orange/10 border border-accent-orange text-accent-orange'
                          : 'bg-surface-light border border-surface-border text-muted-dim hover:text-muted'
                      }`}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>
              </div>
              <label className="flex items-center gap-2 text-sm text-muted cursor-pointer">
                <input
                  type="checkbox"
                  checked={form.hasInstrumental}
                  onChange={(e) => update('hasInstrumental', e.target.checked)}
                  className="rounded bg-surface-border"
                />
                包含纯音乐曲目
              </label>
            </div>
          )}

          {/* Step 2: Style & audience */}
          {step === 2 && (
            <div>
              <h2 className="text-lg font-semibold text-white mb-6">风格和听众</h2>
              <label className="block text-sm text-muted mb-2">参考风格</label>
              <input
                className="w-full bg-surface-light border border-surface-border rounded-xl p-4 text-white text-sm focus:border-accent-orange/40 focus:outline-none transition-colors mb-6"
                placeholder="例：林俊杰、Coldplay、坂本龙一..."
                value={form.referenceStyle}
                onChange={(e) => update('referenceStyle', e.target.value)}
              />
              <label className="block text-sm text-muted mb-2">目标听众</label>
              <textarea
                className="w-full h-20 bg-surface-light border border-surface-border rounded-xl p-4 text-white text-sm resize-none focus:border-accent-orange/40 focus:outline-none transition-colors"
                placeholder="谁在听这张专辑？在什么场景下听？..."
                value={form.targetAudience}
                onChange={(e) => update('targetAudience', e.target.value)}
              />
            </div>
          )}

          {/* Step 3: Publish target */}
          {step === 3 && (
            <div>
              <h2 className="text-lg font-semibold text-white mb-6">发布计划</h2>
              <label className="block text-sm text-muted mb-3">目标平台</label>
              <div className="flex gap-3 mb-6">
                {[
                  { value: 'netease', label: '网易云音乐' },
                  { value: 'qq', label: 'QQ 音乐' },
                  { value: 'none', label: '暂不发布' },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => update('publishTarget', opt.value)}
                    className={`px-5 py-2 rounded-lg text-sm font-medium transition-colors ${
                      form.publishTarget === opt.value
                        ? 'bg-accent-orange/10 border border-accent-orange text-accent-orange'
                        : 'bg-surface-light border border-surface-border text-muted-dim'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
              <label className="block text-sm text-muted mb-3">需要生成的物料</label>
              <div className="flex flex-col gap-3">
                {[
                  { key: 'generateCover', label: '专辑封面' },
                  { key: 'generateVideo', label: '宣传视频' },
                  { key: 'generateCopy', label: '宣传文案 & 艺人故事' },
                ].map((opt) => (
                  <label key={opt.key} className="flex items-center gap-2 text-sm text-muted cursor-pointer">
                    <input
                      type="checkbox"
                      checked={form[opt.key as keyof typeof form] as boolean}
                      onChange={(e) => update(opt.key, e.target.checked)}
                      className="rounded bg-surface-border"
                    />
                    {opt.label}
                  </label>
                ))}
              </div>
            </div>
          )}

          {/* Step 4: Confirm */}
          {step === 4 && (
            <div>
              <h2 className="text-lg font-semibold text-white mb-6">确认创建</h2>
              <div className="bg-surface-light border border-surface-border rounded-xl p-6 space-y-3 text-sm">
                <div className="flex justify-between"><span className="text-muted-dim">主题</span><span className="text-white">{form.theme || '—'}</span></div>
                <div className="flex justify-between"><span className="text-muted-dim">曲目数</span><span className="text-white">{form.trackCount} 首</span></div>
                <div className="flex justify-between"><span className="text-muted-dim">语言</span><span className="text-white">{form.language}</span></div>
                <div className="flex justify-between"><span className="text-muted-dim">参考风格</span><span className="text-white">{form.referenceStyle || '未指定'}</span></div>
                <div className="flex justify-between"><span className="text-muted-dim">目标平台</span><span className="text-white">{form.publishTarget === 'none' ? '暂不发布' : form.publishTarget}</span></div>
              </div>
            </div>
          )}
        </motion.div>
      </AnimatePresence>

      {/* Navigation */}
      <div className="flex justify-between items-center mt-10 pt-6 border-t border-surface-border">
        <div className="text-xs text-muted-dim">步骤 {step + 1}/{STEPS.length}</div>
        <div className="flex gap-3">
          {step > 0 && (
            <button onClick={() => setStep(step - 1)} className="btn-secondary">
              上一步
            </button>
          )}
          {step < 4 ? (
            <button
              onClick={() => setStep(step + 1)}
              disabled={step === 0 && !form.theme.trim()}
              className="btn-primary disabled:opacity-40 disabled:cursor-not-allowed"
            >
              下一步
            </button>
          ) : (
            <button onClick={handleSubmit} disabled={submitting} className="btn-primary">
              {submitting ? '创建中...' : '创建项目'}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 创建向导页面路由**

`APP/frontend/app/albums/new/page.tsx`:

```tsx
import Sidebar from '../../components/Sidebar';
import NewAlbumWizard from '../../components/NewAlbumWizard';

export default function NewAlbumPage() {
  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8">
        <NewAlbumWizard />
      </main>
    </div>
  );
}
```

- [ ] **Step 4: 验证构建**

```bash
cd APP/frontend && npx next build
```

期望：构建成功。

- [ ] **Step 5: Commit**

```bash
git add APP/frontend/app/albums/ APP/frontend/app/components/NewAlbumWizard.tsx
git commit -m "feat: add new album wizard (5-step) and past albums list page"
```

---

### Task 5: 后端脚手架 — FastAPI + SQLite + 数据模型

**Files:**
- Create: `APP/backend/pyproject.toml`
- Create: `APP/backend/app/__init__.py`
- Create: `APP/backend/app/main.py`
- Create: `APP/backend/app/config.py`
- Create: `APP/backend/app/db/__init__.py`
- Create: `APP/backend/app/db/connection.py`
- Create: `APP/backend/app/db/models.py`
- Create: `APP/backend/app/schemas/__init__.py`

- [ ] **Step 1: 创建 pyproject.toml**

```toml
[project]
name = "album-pipeline-backend"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.110.0",
    "uvicorn[standard]>=0.29.0",
    "sqlalchemy>=2.0.0",
    "pydantic>=2.0.0",
    "transitions>=0.9.0",
    "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "httpx>=0.27.0",
]
```

- [ ] **Step 2: 安装依赖**

```bash
cd APP/backend && pip install -e ".[dev]"
```

- [ ] **Step 3: 创建 config.py**

`APP/backend/app/config.py`:

```python
import os
from pathlib import Path

WORKSPACE_ROOT = Path(os.getenv("ALBUM_WORKSPACE", Path(__file__).parent.parent / "workspace"))
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{WORKSPACE_ROOT}/album_pipeline.db")
```

- [ ] **Step 4: 创建数据库连接**

`APP/backend/app/db/connection.py`:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from ..config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 5: 创建数据模型**

`APP/backend/app/db/models.py`:

```python
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from .connection import Base

def _uid(): return str(uuid.uuid4())
def _now(): return datetime.now(timezone.utc)

class AlbumProject(Base):
    __tablename__ = "album_projects"

    id = Column(String, primary_key=True, default=_uid)
    title = Column(String, nullable=True)
    title_en = Column(String, nullable=True)
    slug = Column(String, nullable=False, unique=True)
    status = Column(String, nullable=False, default="draft")
    language_mode = Column(String, nullable=False, default="chinese")
    track_count = Column(Integer, nullable=False, default=3)
    current_phase = Column(String, nullable=True)
    workspace_path = Column(String, nullable=False)
    theme = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    reference_style = Column(String, nullable=True)
    target_audience = Column(String, nullable=True)
    publish_target = Column(String, nullable=True, default="none")
    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    tracks = relationship("Track", back_populates="album", cascade="all, delete-orphan")
    phase_runs = relationship("PhaseRun", back_populates="album", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="album", cascade="all, delete-orphan")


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
    emotional_arc = Column(String, nullable=True)
    arrangement_style = Column(String, nullable=True)
    score = Column(Integer, nullable=True)
    status = Column(String, nullable=False, default="planned")

    album = relationship("AlbumProject", back_populates="tracks")


class PhaseRun(Base):
    __tablename__ = "phase_runs"

    id = Column(String, primary_key=True, default=_uid)
    album_id = Column(String, ForeignKey("album_projects.id"), nullable=False)
    phase = Column(String, nullable=False)
    status = Column(String, nullable=False, default="pending")
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)

    album = relationship("AlbumProject", back_populates="phase_runs")
    expert_runs = relationship("ExpertRun", back_populates="phase_run", cascade="all, delete-orphan")


class ExpertRun(Base):
    __tablename__ = "expert_runs"

    id = Column(String, primary_key=True, default=_uid)
    phase_run_id = Column(String, ForeignKey("phase_runs.id"), nullable=False)
    album_id = Column(String, ForeignKey("album_projects.id"), nullable=False)
    track_id = Column(String, ForeignKey("tracks.id"), nullable=True)
    agent_key = Column(String, nullable=False)
    round = Column(Integer, nullable=True)
    status = Column(String, nullable=False, default="pending")
    input_json = Column(Text, nullable=True)
    output_json = Column(Text, nullable=True)
    score = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    phase_run = relationship("PhaseRun", back_populates="expert_runs")


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(String, primary_key=True, default=_uid)
    album_id = Column(String, ForeignKey("album_projects.id"), nullable=False)
    track_id = Column(String, ForeignKey("tracks.id"), nullable=True)
    phase = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    version = Column(Integer, nullable=False, default=1)
    path = Column(String, nullable=False)
    title = Column(String, nullable=False)
    mime_type = Column(String, nullable=True, default="text/markdown")
    metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_now)

    album = relationship("AlbumProject", back_populates="artifacts")
```

- [ ] **Step 6: 创建 Pydantic Schemas**

`APP/backend/app/schemas/__init__.py`:

```python
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

LanguageMode = Literal["chinese", "english", "bilingual", "instrumental"]
PublishTarget = Literal["netease", "qq", "none"]

class NewAlbumInput(BaseModel):
    theme: str = Field(..., min_length=1, max_length=2000)
    notes: Optional[str] = None
    track_count: int = Field(default=3, ge=1, le=20)
    language: LanguageMode = "chinese"
    has_instrumental: bool = False
    reference_style: Optional[str] = None
    target_audience: Optional[str] = None
    publish_target: PublishTarget = "none"
    generate_cover: bool = True
    generate_video: bool = False
    generate_copy: bool = True

class AlbumResponse(BaseModel):
    id: str
    title: Optional[str]
    title_en: Optional[str]
    slug: str
    status: str
    language_mode: str
    track_count: int
    current_phase: Optional[str]
    workspace_path: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class PhaseRunResponse(BaseModel):
    id: str
    album_id: str
    phase: str
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]

    model_config = {"from_attributes": True}

class ConceptConfirmInput(BaseModel):
    approved: bool

class ProviderStatusResponse(BaseModel):
    minimax: str
    netease: str
```

- [ ] **Step 7: 创建 main.py**

`APP/backend/app/main.py`:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db.connection import engine, Base
from .api import albums, providers, workflow

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Album Pipeline API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(albums.router, prefix="/api")
app.include_router(providers.router, prefix="/api")
app.include_router(workflow.router, prefix="/api")
```

- [ ] **Step 8: 验证后端启动**

```bash
cd APP/backend && python -m uvicorn app.main:app --reload --port 8000 &
sleep 2 && curl http://localhost:8000/api/albums
kill %1
```

期望：返回 `[]`。

- [ ] **Step 9: Commit**

```bash
git add APP/backend/
git commit -m "feat: scaffold FastAPI backend with SQLite models and schemas"
```

---

### Task 6: 专辑 CRUD API + MiniMax 检测

**Files:**
- Create: `APP/backend/app/api/__init__.py`
- Create: `APP/backend/app/api/albums.py`
- Create: `APP/backend/app/api/providers.py`
- Create: `APP/backend/app/services/__init__.py`
- Create: `APP/backend/app/services/providers/__init__.py`
- Create: `APP/backend/app/services/providers/minimax.py`

- [ ] **Step 1: 创建专辑 API**

`APP/backend/app/api/albums.py`:

```python
import re
import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db.connection import get_db
from ..db.models import AlbumProject, Track
from ..schemas import NewAlbumInput, AlbumResponse
from ..config import WORKSPACE_ROOT

router = APIRouter(tags=["albums"])


def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\-]", "-", text.lower())[:40].strip("-")
    return slug or "new-album"


@router.get("/albums", response_model=list[AlbumResponse])
def list_albums(db: Session = Depends(get_db)):
    return db.query(AlbumProject).order_by(AlbumProject.updated_at.desc()).all()


@router.get("/albums/{album_id}", response_model=AlbumResponse)
def get_album(album_id: str, db: Session = Depends(get_db)):
    album = db.query(AlbumProject).filter_by(id=album_id).first()
    if not album:
        raise HTTPException(404, "Album not found")
    return album


@router.post("/albums", response_model=AlbumResponse, status_code=201)
def create_album(input: NewAlbumInput, db: Session = Depends(get_db)):
    slug = _slugify(input.theme)
    workspace = WORKSPACE_ROOT / "projects" / f"album-{slug}"

    # Create workspace directories
    dirs = [
        workspace / "docs",
        workspace / "songs",
        workspace / "generate" / "lyrics" / "cn",
        workspace / "generate" / "lyrics" / "en",
        workspace / "generate" / "cn",
        workspace / "generate" / "en",
        workspace / "generate" / "cn_320k",
        workspace / "generate" / "en_320k",
        workspace / "generate" / "prompts",
        workspace / "generate" / "covers" / "prompts",
        workspace / "generate" / "covers" / "tracks",
        workspace / "assets",
        workspace / "logs",
        workspace / "packages",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    album = AlbumProject(
        slug=slug,
        workspace_path=str(workspace),
        language_mode=input.language,
        track_count=input.track_count,
        theme=input.theme,
        notes=input.notes,
        reference_style=input.reference_style,
        target_audience=input.target_audience,
        publish_target=input.publish_target,
        status="draft",
    )
    db.add(album)

    for i in range(1, input.track_count + 1):
        db.add(Track(album_id=album.id, index=i, title=f"T{i}", language=input.language))

    db.commit()
    db.refresh(album)
    return album


@router.delete("/albums/{album_id}", status_code=204)
def delete_album(album_id: str, db: Session = Depends(get_db)):
    album = db.query(AlbumProject).filter_by(id=album_id).first()
    if not album:
        raise HTTPException(404, "Album not found")
    ws = Path(album.workspace_path)
    if ws.exists():
        shutil.rmtree(ws)
    db.delete(album)
    db.commit()
```

- [ ] **Step 2: 创建 MiniMax 检测**

`APP/backend/app/services/providers/minimax.py`:

```python
import subprocess
import shutil

def check_minimax_status() -> str:
    """Returns: ready | cli_missing | api_key_missing | not_configured | error"""
    minimax_path = shutil.which("minimax")
    mmx_path = shutil.which("mmx")

    if not minimax_path and not mmx_path:
        return "cli_missing"

    cli = minimax_path or mmx_path
    try:
        result = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=10)
        if result.returncode != 0:
            return "not_configured"
        return "ready"
    except Exception:
        return "error"
```

- [ ] **Step 3: 创建 Provider API**

`APP/backend/app/api/providers.py`:

```python
from fastapi import APIRouter
from ..services.providers.minimax import check_minimax_status
from ..schemas import ProviderStatusResponse

router = APIRouter(tags=["providers"])

@router.get("/providers/status", response_model=ProviderStatusResponse)
def get_provider_status():
    return ProviderStatusResponse(
        minimax=check_minimax_status(),
        netease="not_connected",
    )
```

- [ ] **Step 4: 验证 API**

```bash
cd APP/backend && python -m uvicorn app.main:app --port 8000 &
sleep 2

# Test create
curl -s -X POST http://localhost:8000/api/albums \
  -H "Content-Type: application/json" \
  -d '{"theme":"关于离开的概念","track_count":3,"language":"chinese"}' | python -m json.tool

# Test list
curl -s http://localhost:8000/api/albums | python -m json.tool

# Test provider status
curl -s http://localhost:8000/api/providers/status | python -m json.tool

kill %1
```

期望：创建返回 album 对象（含 id），列表返回非空数组，provider status 返回 JSON。

- [ ] **Step 5: Commit**

```bash
git add APP/backend/app/api/ APP/backend/app/services/
git commit -m "feat: add album CRUD API and MiniMax CLI detection"
```

---

### Task 7: 状态机 + Orchestrator

**Files:**
- Create: `APP/backend/app/core/__init__.py`
- Create: `APP/backend/app/core/state_machine.py`
- Create: `APP/backend/app/core/orchestrator.py`

- [ ] **Step 1: 创建状态机**

`APP/backend/app/core/state_machine.py`:

```python
from transitions import Machine

PROJECT_STATES = [
    "draft", "concept_running", "concept_review",
    "songwriting_running", "lyrics_ready", "music_generating",
    "listening_review", "transcoding", "packaging",
    "completed", "failed", "archived",
]

PROJECT_TRANSITIONS = [
    {"trigger": "start_concept", "source": "draft", "dest": "concept_running"},
    {"trigger": "concept_complete", "source": "concept_running", "dest": "concept_review"},
    {"trigger": "confirm_concept", "source": "concept_review", "dest": "songwriting_running"},
    {"trigger": "reject_concept", "source": "concept_review", "dest": "concept_running"},
    {"trigger": "songwriting_complete", "source": "songwriting_running", "dest": "lyrics_ready"},
    {"trigger": "mark_failed", "source": "*", "dest": "failed"},
    {"trigger": "archive", "source": ["completed", "failed"], "dest": "archived"},
]

PHASE_STATES = ["pending", "running", "waiting_user", "completed", "failed", "skipped"]

PHASE_TRANSITIONS = [
    {"trigger": "start_phase", "source": "pending", "dest": "running"},
    {"trigger": "phase_waiting", "source": "running", "dest": "waiting_user"},
    {"trigger": "phase_complete", "source": ["running", "waiting_user"], "dest": "completed"},
    {"trigger": "phase_fail", "source": "running", "dest": "failed"},
    {"trigger": "phase_retry", "source": "failed", "dest": "running"},
    {"trigger": "phase_skip", "source": "pending", "dest": "skipped"},
]


def create_project_machine(album_status: str = "draft"):
    """Create a fresh state machine instance for a project."""
    machine = Machine(
        model=None,
        states=PROJECT_STATES,
        transitions=PROJECT_TRANSITIONS,
        initial=album_status,
        send_event=True,
    )
    return machine


def create_phase_machine(phase_status: str = "pending"):
    machine = Machine(
        model=None,
        states=PHASE_STATES,
        transitions=PHASE_TRANSITIONS,
        initial=phase_status,
        send_event=True,
    )
    return machine


def can_transition(current_status: str, trigger: str) -> bool:
    """Check if a transition is valid from current status without executing it."""
    try:
        m = create_project_machine(current_status)
        return trigger in [t["trigger"] for t in m.get_triggers(current_status)]
    except Exception:
        return False
```

- [ ] **Step 2: 创建 Orchestrator**

`APP/backend/app/core/orchestrator.py`:

```python
from typing import Optional
from sqlalchemy.orm import Session
from ..db.models import AlbumProject, PhaseRun, Track
from ..core.state_machine import create_project_machine, create_phase_machine, can_transition


class Orchestrator:
    """Central workflow orchestrator. Validates state transitions and manages phase execution."""

    def __init__(self, db: Session):
        self.db = db

    def can_start_phase(self, album: AlbumProject, phase: str) -> tuple[bool, Optional[str]]:
        """Check if a phase can be started. Returns (allowed, reason)."""
        # Phase 1 requires draft state
        if phase == "phase1":
            if not can_transition(album.status, "start_concept"):
                return False, f"Cannot start Phase 1 from status '{album.status}'"
            return True, None

        # Phase 2 requires concept_review completed
        if phase == "phase2":
            prev = self.db.query(PhaseRun).filter_by(album_id=album.id, phase="phase1").first()
            if not prev or prev.status != "completed":
                return False, "Phase 1 not completed"
            return True, None

        # Phase 3 requires phase2 completed + all tracks finalized
        if phase == "phase3":
            prev = self.db.query(PhaseRun).filter_by(album_id=album.id, phase="phase2").first()
            if not prev or prev.status != "completed":
                return False, "Phase 2 not completed"
            tracks = self.db.query(Track).filter_by(album_id=album.id).all()
            unfinalized = [t for t in tracks if t.status != "finalized"]
            if unfinalized:
                return False, f"{len(unfinalized)} tracks not finalized"
            return True, None

        # Phase 4 requires phase3 completed
        if phase == "phase4":
            prev = self.db.query(PhaseRun).filter_by(album_id=album.id, phase="phase3").first()
            if not prev or prev.status != "completed":
                return False, "Phase 3 not completed"
            return True, None

        # Phase 5 requires phase4 completed
        if phase == "phase5":
            prev = self.db.query(PhaseRun).filter_by(album_id=album.id, phase="phase4").first()
            if not prev or prev.status != "completed":
                return False, "Phase 4 not completed"
            return True, None

        # Phase 6 requires phase5 completed
        if phase == "phase6":
            prev = self.db.query(PhaseRun).filter_by(album_id=album.id, phase="phase5").first()
            if not prev or prev.status != "completed":
                return False, "Phase 5 not completed"
            return True, None

        return False, f"Unknown phase: {phase}"

    def start_phase(self, album: AlbumProject, phase: str) -> PhaseRun:
        """Start a phase run. Raises ValueError if transition is invalid."""
        allowed, reason = self.can_start_phase(album, phase)
        if not allowed:
            raise ValueError(reason)

        # Update project status based on phase
        status_map = {
            "phase1": "start_concept",
            "phase2": "confirm_concept",
        }
        trigger = status_map.get(phase)
        if trigger:
            m = create_project_machine(album.status)
            m.trigger(trigger)
            album.status = m.state
            album.current_phase = phase

        run = PhaseRun(album_id=album.id, phase=phase, status="running")
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def complete_phase(self, phase_run: PhaseRun):
        """Mark a phase run as completed."""
        phase_run.status = "completed"
        album = self.db.query(AlbumProject).filter_by(id=phase_run.album_id).first()
        if album:
            if phase_run.phase == "phase1":
                m = create_project_machine(album.status)
                m.trigger("concept_complete")
                album.status = m.state
        self.db.commit()

    def fail_phase(self, phase_run: PhaseRun, error: str):
        phase_run.status = "failed"
        phase_run.error_message = error
        self.db.commit()
```

- [ ] **Step 3: 写状态机单元测试**

`APP/backend/tests/test_state_machine.py`:

```python
from app.core.state_machine import create_project_machine, create_phase_machine, can_transition


class TestProjectMachine:
    def test_initial_state(self):
        m = create_project_machine("draft")
        assert m.state == "draft"

    def test_start_concept(self):
        m = create_project_machine("draft")
        m.trigger("start_concept")
        assert m.state == "concept_running"

    def test_concept_flow(self):
        m = create_project_machine("draft")
        m.trigger("start_concept")
        m.trigger("concept_complete")
        assert m.state == "concept_review"
        m.trigger("confirm_concept")
        assert m.state == "songwriting_running"

    def test_reject_concept_returns_to_running(self):
        m = create_project_machine("draft")
        m.trigger("start_concept")
        m.trigger("concept_complete")
        m.trigger("reject_concept")
        assert m.state == "concept_running"

    def test_cannot_skip_draft_to_songwriting(self):
        m = create_project_machine("draft")
        triggers = [t["trigger"] for t in m.get_triggers("draft")]
        assert "confirm_concept" not in triggers

    def test_can_transition_helper(self):
        assert can_transition("draft", "start_concept") is True
        assert can_transition("draft", "confirm_concept") is False
        assert can_transition("concept_review", "confirm_concept") is True


class TestPhaseMachine:
    def test_start_phase(self):
        m = create_phase_machine("pending")
        m.trigger("start_phase")
        assert m.state == "running"

    def test_complete_phase(self):
        m = create_phase_machine("pending")
        m.trigger("start_phase")
        m.trigger("phase_complete")
        assert m.state == "completed"

    def test_retry_on_failure(self):
        m = create_phase_machine("pending")
        m.trigger("start_phase")
        m.trigger("phase_fail")
        assert m.state == "failed"
        m.trigger("phase_retry")
        assert m.state == "running"
```

- [ ] **Step 4: 运行测试**

```bash
cd APP/backend && python -m pytest tests/test_state_machine.py -v
```

期望：所有测试通过。

- [ ] **Step 5: Commit**

```bash
git add APP/backend/app/core/ APP/backend/tests/
git commit -m "feat: add state machine and orchestrator with tests"
```

---

### Task 8: Agent Runtime + Phase 1 Agent 定义

**Files:**
- Create: `APP/backend/app/services/agents/__init__.py`
- Create: `APP/backend/app/services/agents/runtime.py`
- Create: `APP/backend/app/services/agents/definitions/__init__.py`
- Create: `APP/backend/app/services/agents/definitions/phase1_creative.py`
- Create: `APP/backend/app/services/agents/definitions/phase1_market.py`
- Create: `APP/backend/app/services/agents/definitions/phase1_music.py`
- Create: `APP/backend/app/services/agents/definitions/phase1_reviewer.py`
- Create: `APP/backend/tests/test_agent_runtime.py`

- [ ] **Step 1: 创建 Agent Runtime**

`APP/backend/app/services/agents/runtime.py`:

```python
import json
import os
from typing import Any, Callable
import httpx
from ...db.models import ExpertRun

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")


class AgentRuntime:
    """Executes agent definitions against an LLM provider."""

    def __init__(self):
        self.client = httpx.Client(timeout=120)

    def run(
        self,
        agent: dict,
        input_context: dict,
        expert_run: ExpertRun,
        on_complete: Callable = None,
    ) -> dict:
        """Run an agent definition. Returns parsed JSON output."""

        system_prompt = agent["role_prompt"]
        user_message = json.dumps(input_context, ensure_ascii=False, indent=2)

        try:
            response = self.client.post(
                f"{LLM_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {LLM_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message},
                    ],
                    "temperature": 0.7,
                    "response_format": {"type": "json_object"},
                },
            )
            response.raise_for_status()
            data = response.json()
            raw_output = data["choices"][0]["message"]["content"]
            parsed = json.loads(raw_output)

            # Validate against output schema
            errors = _validate_json(parsed, agent["output_schema"])
            if errors:
                raise ValueError(f"Schema validation failed: {errors}")

            expert_run.output_json = raw_output
            expert_run.status = "completed"

            if on_complete:
                on_complete(expert_run, parsed)

            return parsed

        except Exception as e:
            expert_run.status = "failed"
            expert_run.error_message = str(e)
            raise


def _validate_json(data: dict, schema: dict, path: str = "") -> list[str]:
    """Simple JSON schema validator. Returns list of error messages."""
    errors = []

    for field, rules in schema.get("properties", {}).items():
        full_path = f"{path}.{field}" if path else field

        # Required check
        if field in schema.get("required", []) and field not in data:
            errors.append(f"Missing required field: {full_path}")
            continue

        if field in data:
            value = data[field]
            expected_type = rules.get("type")

            if expected_type == "string" and not isinstance(value, str):
                errors.append(f"{full_path}: expected string, got {type(value).__name__}")
            elif expected_type == "number" and not isinstance(value, (int, float)):
                errors.append(f"{full_path}: expected number, got {type(value).__name__}")
            elif expected_type == "array" and not isinstance(value, list):
                errors.append(f"{full_path}: expected array, got {type(value).__name__}")
            elif expected_type == "object" and not isinstance(value, dict):
                errors.append(f"{full_path}: expected object, got {type(value).__name__}")

            if "maxLength" in rules and isinstance(value, str) and len(value) > rules["maxLength"]:
                errors.append(f"{full_path}: max length {rules['maxLength']}, got {len(value)}")
            if "minLength" in rules and isinstance(value, str) and len(value) < rules["minLength"]:
                errors.append(f"{full_path}: min length {rules['minLength']}, got {len(value)}")
            if "minimum" in rules and isinstance(value, (int, float)) and value < rules["minimum"]:
                errors.append(f"{full_path}: minimum {rules['minimum']}, got {value}")
            if "maximum" in rules and isinstance(value, (int, float)) and value > rules["maximum"]:
                errors.append(f"{full_path}: maximum {rules['maximum']}, got {value}")

            # Nested object
            if expected_type == "object" and "properties" in rules:
                errors.extend(_validate_json(value, rules, full_path))

    return errors
```

- [ ] **Step 2: 创建 Phase 1 Creative Director Agent**

`APP/backend/app/services/agents/definitions/phase1_creative.py`:

```python
CREATIVE_DIRECTOR_AGENT = {
    "key": "phase1_creative",
    "name": "Creative Director",
    "phase": "phase1",
    "role_prompt": """You are a Creative Director for music albums. Your role is to design the narrative framework and track positioning for a concept album.

Given an album theme and parameters, you must:
1. Design an album name (Chinese 2-6 characters, English 1-5 words)
2. Write a core concept (50-200 Chinese characters) that captures the album's essence
3. Write a core paradox (≤50 characters) — a tension or contradiction at the heart of the album
4. Design 2-5 narrative axes, each with a name, meaning, and which tracks belong to it
5. For each track, define: name, English name, direction (which narrative axis), core hook (≤8 characters), core paradox, core imagery (3-5 items separated by /), physicality (≥2 physical images), emotional arc (start→end), arrangement style, estimated duration

Be creative but coherent. The narrative must flow logically across tracks. Every track must feel necessary to the whole.""",

    "input_schema": {
        "type": "object",
        "properties": {
            "theme": {"type": "string"},
            "track_count": {"type": "number"},
            "language": {"type": "string"},
            "reference_style": {"type": "string"},
            "target_audience": {"type": "string"},
        },
        "required": ["theme", "track_count"],
    },

    "output_schema": {
        "type": "object",
        "properties": {
            "album_name_cn": {"type": "string", "minLength": 2, "maxLength": 6},
            "album_name_en": {"type": "string", "minLength": 1, "maxLength": 24},
            "core_concept": {"type": "string", "minLength": 50, "maxLength": 200},
            "core_paradox": {"type": "string", "maxLength": 50},
            "narrative_axes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "meaning": {"type": "string"},
                        "track_indices": {"type": "array", "items": {"type": "number"}},
                    },
                },
            },
            "tracks": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "index": {"type": "number"},
                        "name": {"type": "string"},
                        "english_name": {"type": "string"},
                        "direction": {"type": "string"},
                        "core_hook": {"type": "string", "maxLength": 8},
                        "core_paradox": {"type": "string"},
                        "core_imagery": {"type": "string"},
                        "physicality": {"type": "string"},
                        "emotional_arc": {"type": "string"},
                        "arrangement_style": {"type": "string"},
                        "estimated_duration": {"type": "string"},
                    },
                },
            },
        },
        "required": ["album_name_cn", "album_name_en", "core_concept", "core_paradox", "narrative_axes", "tracks"],
    },
}
```

- [ ] **Step 3: 创建 Phase 1 Market Expert Agent**

`APP/backend/app/services/agents/definitions/phase1_market.py`:

```python
MARKET_EXPERT_AGENT = {
    "key": "phase1_market",
    "name": "Market Expert",
    "phase": "phase1",
    "role_prompt": """You are a Music Market Analyst. Given an album concept and track list, produce a market analysis and English album information.

You must:
1. Write market positioning (≤50 characters, one sentence)
2. Define target audience persona (2-3 layers with characteristics)
3. Analyze competitive differentiation (≥1 differentiation point)
4. Create core communication concept (≤30 characters, independently distributable)
5. Identify potential risks (≥1 risk + mitigation strategy)
6. Write English album info:
   - Album Description (50-300 English characters, suitable for streaming platform display)
   - Creator's Note (first-person English, 3-6 paragraphs, 100-800 characters)
   - Track One-Liners (one English sentence per track)""",

    "input_schema": {
        "type": "object",
        "properties": {
            "album_name_cn": {"type": "string"},
            "album_name_en": {"type": "string"},
            "core_concept": {"type": "string"},
            "core_paradox": {"type": "string"},
            "tracks": {"type": "array"},
            "language": {"type": "string"},
            "target_audience": {"type": "string"},
        },
        "required": ["album_name_cn", "core_concept", "tracks"],
    },

    "output_schema": {
        "type": "object",
        "properties": {
            "market_positioning": {"type": "string", "maxLength": 50},
            "target_audience": {"type": "string"},
            "competitive_differentiation": {"type": "string"},
            "core_communication_concept": {"type": "string", "maxLength": 30},
            "potential_risks": {"type": "string"},
            "english_info": {
                "type": "object",
                "properties": {
                    "album_description": {"type": "string", "minLength": 50, "maxLength": 300},
                    "creators_note": {"type": "string", "minLength": 100, "maxLength": 800},
                    "track_one_liners": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "index": {"type": "number"},
                                "english_title": {"type": "string"},
                                "one_liner": {"type": "string"},
                            },
                        },
                    },
                },
            },
        },
        "required": ["market_positioning", "target_audience", "competitive_differentiation", "core_communication_concept", "potential_risks", "english_info"],
    },
}
```

- [ ] **Step 4: 创建 Phase 1 Music Director Agent**

`APP/backend/app/services/agents/definitions/phase1_music.py`:

```python
MUSIC_DIRECTOR_AGENT = {
    "key": "phase1_music",
    "name": "Music Director",
    "phase": "phase1",
    "role_prompt": """You are a Music Director. Given an album concept and track list, define the tonal main line and ensure musical consistency across all tracks.

You must:
1. Define the primary tonal identity for the album as a whole
2. Assign a specific tonal character to each track
3. Explain the tonal logic — how the tonals evolve and connect across tracks
4. Check for adjacent track fatigue (too similar in style/tempo/tonal in sequence)
5. Design the opening and closing loop (how the album starts and ends musically)""",

    "input_schema": {
        "type": "object",
        "properties": {
            "album_name_cn": {"type": "string"},
            "core_concept": {"type": "string"},
            "narrative_axes": {"type": "array"},
            "tracks": {"type": "array"},
            "reference_style": {"type": "string"},
        },
        "required": ["core_concept", "tracks"],
    },

    "output_schema": {
        "type": "object",
        "properties": {
            "primary_tonal": {"type": "string"},
            "track_tonals": {
                "type": "object",
                "description": "Mapping of track index to tonal description",
            },
            "tonal_logic": {"type": "string"},
            "adjacent_fatigue_check": {"type": "string"},
            "opening_closing_loop": {"type": "string"},
        },
        "required": ["primary_tonal", "track_tonals", "tonal_logic"],
    },
}
```

- [ ] **Step 5: 创建 Phase 1 Reviewer Agent**

`APP/backend/app/services/agents/definitions/phase1_reviewer.py`:

```python
REVIEWER_AGENT = {
    "key": "phase1_reviewer",
    "name": "Chief Reviewer",
    "phase": "phase1",
    "role_prompt": """You are a Chief Reviewer for album concepts. Read the complete album overview and score it across 4 dimensions.

Scoring criteria:
- Conceptual Originality (25 pts): Is the core paradox distinctive? Does it avoid common tropes?
- Narrative Coherence (25 pts): Are narrative axes logically consistent? Do tracks have progression and echo?
- Market Potential (25 pts): Is there a communicable concept sentence? Clear audience? Differentiated positioning?
- Musical Consistency (25 pts): Is the tonal main line reasonable? Is style unified but tracks contrast?

For each dimension, provide a score (0-25) and a one-sentence comment.
Total must be ≥ 80 for the concept to pass.
If any dimension scores below 18, provide specific optimization suggestions.""",

    "input_schema": {
        "type": "object",
        "properties": {
            "album_name_cn": {"type": "string"},
            "core_concept": {"type": "string"},
            "core_paradox": {"type": "string"},
            "narrative_axes": {"type": "array"},
            "tracks": {"type": "array"},
            "market_positioning": {"type": "string"},
            "core_communication_concept": {"type": "string"},
            "primary_tonal": {"type": "string"},
            "tonal_logic": {"type": "string"},
        },
        "required": ["core_concept", "core_paradox", "narrative_axes", "tracks"],
    },

    "output_schema": {
        "type": "object",
        "properties": {
            "conceptual_originality": {"type": "number", "minimum": 0, "maximum": 25},
            "narrative_coherence": {"type": "number", "minimum": 0, "maximum": 25},
            "market_potential": {"type": "number", "minimum": 0, "maximum": 25},
            "musical_consistency": {"type": "number", "minimum": 0, "maximum": 25},
            "conceptual_originality_comment": {"type": "string"},
            "narrative_coherence_comment": {"type": "string"},
            "market_potential_comment": {"type": "string"},
            "musical_consistency_comment": {"type": "string"},
            "total": {"type": "number", "minimum": 0, "maximum": 100},
            "low_score_dimensions": {"type": "array", "items": {"type": "string"}},
            "optimization_suggestions": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["conceptual_originality", "narrative_coherence", "market_potential", "musical_consistency", "total"],
    },
}
```

- [ ] **Step 6: 创建 Agent Runtime 测试**

`APP/backend/tests/test_agent_runtime.py`:

```python
import json
from app.services.agents.runtime import _validate_json


class TestJsonValidation:
    def test_valid_data_passes(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string", "minLength": 2},
                "score": {"type": "number", "minimum": 0, "maximum": 100},
            },
            "required": ["name", "score"],
        }
        data = {"name": "Test", "score": 85}
        assert _validate_json(data, schema) == []

    def test_missing_required_field(self):
        schema = {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        }
        errors = _validate_json({}, schema)
        assert len(errors) == 1
        assert "Missing required field" in errors[0]

    def test_type_mismatch(self):
        schema = {
            "type": "object",
            "properties": {"score": {"type": "number"}},
        }
        errors = _validate_json({"score": "not-a-number"}, schema)
        assert len(errors) == 1
        assert "expected number" in errors[0]

    def test_string_length_validation(self):
        schema = {
            "type": "object",
            "properties": {"name": {"type": "string", "maxLength": 5}},
        }
        errors = _validate_json({"name": "too long name"}, schema)
        assert len(errors) == 1
        assert "max length" in errors[0]

    def test_numeric_range_validation(self):
        schema = {
            "type": "object",
            "properties": {"score": {"type": "number", "minimum": 0, "maximum": 100}},
        }
        errors = _validate_json({"score": 150}, schema)
        assert len(errors) == 1
        assert "maximum" in errors[0]

    def test_nested_object_validation(self):
        schema = {
            "type": "object",
            "properties": {
                "info": {
                    "type": "object",
                    "properties": {"title": {"type": "string"}},
                    "required": ["title"],
                }
            },
        }
        errors = _validate_json({"info": {}}, schema)
        assert len(errors) == 1
        assert "Missing required field: info.title" in errors[0]
```

- [ ] **Step 7: 运行测试**

```bash
cd APP/backend && python -m pytest tests/test_agent_runtime.py -v
```

期望：所有测试通过。

- [ ] **Step 8: Commit**

```bash
git add APP/backend/app/services/agents/ APP/backend/tests/test_agent_runtime.py
git commit -m "feat: add Agent Runtime and Phase 1 agent definitions with tests"
```

---

### Task 9: Phase 1 工作流 API + JSON → Markdown 渲染

**Files:**
- Create: `APP/backend/app/api/workflow.py`
- Create: `APP/backend/app/renderers/__init__.py`
- Create: `APP/backend/app/renderers/album_overview.py`
- Create: `APP/backend/tests/test_api_albums.py`

- [ ] **Step 1: 创建 JSON → album-overview.md 渲染器**

`APP/backend/app/renderers/album_overview.py`:

```python
"""Renders Phase 1 agent JSON outputs into album-overview.md format."""

def render_album_overview(
    creative: dict,
    market: dict,
    music: dict,
    reviewer: dict,
    round_num: int = 1,
) -> str:
    tracks_md = _render_track_table(creative.get("tracks", []))
    narrative_md = _render_narrative_axes(creative.get("narrative_axes", []))
    one_liners_md = _render_one_liners(market.get("english_info", {}).get("track_one_liners", []))
    tonal_dist = _render_tonal_distribution(music.get("track_tonals", {}))
    score_md = _render_score_table(reviewer, round_num)

    return f"""# Album Overview — 《{creative.get("album_name_cn", "")}》

> Status: Concept Design (Round{round_num})
> Last Updated: {_today()}

---

## Album Overview

**Album Name:** 《{creative.get("album_name_cn", "")}》 / **{creative.get("album_name_en", "")}**
**Core Concept:** {creative.get("core_concept", "")}
**Core Paradox:** {creative.get("core_paradox", "")}
**Target Audience:** {market.get("target_audience", "")}
**Reference Style:** {creative.get("reference_style", "N/A")}

**Narrative Arc:**
{narrative_md}

---

## Market Analysis

**Market Positioning:** {market.get("market_positioning", "")}
**Target Audience:** {market.get("target_audience", "")}
**Competitive Differentiation:** {market.get("competitive_differentiation", "")}
**Core Communication Concept:** {market.get("core_communication_concept", "")}
**Potential Risks:** {market.get("potential_risks", "")}

### English Album Info

### Album Name
**{creative.get("album_name_en", "")}**

### Album Description
{market.get("english_info", {}).get("album_description", "")}

### Creator's Note
{market.get("english_info", {}).get("creators_note", "")}

### Track One-Liners

| # | Track | English Title | One-Liner |
|---|-------|--------------|-----------|
{one_liners_md}

---

## Track List

| # | Track | English Name | Direction | Core Hook | Core Paradox | Core Imagery | Physicality | Emotional Arc | Arrangement Style | Est. Duration | Status |
|---|-------|-------------|-----------|-----------|--------------|--------------|-------------|---------------|------------------|--------------|--------|
{tracks_md}

**✅ Duration Status:** TBD

---

## Tonal Main Line

{music.get("primary_tonal", "")}

Tonal Distribution: {tonal_dist}

Tonal Logic: {music.get("tonal_logic", "")}

---

{score_md}

---

## To-Do

- [x] Phase 1 Concept Confirmed (Round{round_num})
- [ ] Phase 2 Song Generation
- [ ] Phase 3 Lyrics Standardization
- [ ] Phase 4 Music Generation
- [ ] Phase 5 Selection and Transcoding
- [ ] Phase 6 Release Materials
"""


def _render_narrative_axes(axes: list) -> str:
    lines = []
    for ax in axes:
        indices = ax.get("track_indices", [])
        track_str = ", ".join(f"T{i}" for i in indices)
        lines.append(f"- **{ax.get('name', '')}**: {ax.get('meaning', '')}, {track_str}")
    return "\n".join(lines)


def _render_track_table(tracks: list) -> str:
    lines = []
    for t in sorted(tracks, key=lambda x: x.get("index", 0)):
        idx = t.get("index", "?")
        lines.append(
            f"| {idx:02d} | T{idx}《{t.get('name', '')}》 | {t.get('english_name', '')} "
            f"| {t.get('direction', '')} | {t.get('core_hook', '')} | {t.get('core_paradox', '')} "
            f"| {t.get('core_imagery', '')} | {t.get('physicality', '')} "
            f"| {t.get('emotional_arc', '')} | {t.get('arrangement_style', '')} "
            f"| {t.get('estimated_duration', '')} | ⏳ Pending Generation |"
        )
    return "\n".join(lines)


def _render_one_liners(lines: list) -> str:
    result = []
    for item in lines:
        idx = item.get("index", "?")
        result.append(f"| {idx:02d} | T{idx} | {item.get('english_title', '')} | {item.get('one_liner', '')} |")
    return "\n".join(result)


def _render_tonal_distribution(dist: dict) -> str:
    parts = []
    for idx, tonal in sorted(dist.items()):
        parts.append(f"T{idx} {tonal}")
    return " | ".join(parts)


def _render_score_table(reviewer: dict, round_num: int) -> str:
    total = reviewer.get("total", 0)
    return f"""## Score Overview (Round{round_num})

| Dimension | Score | Comment |
|-----------|-------|---------|
| Conceptual Originality | {reviewer.get("conceptual_originality", 0)}/25 | {reviewer.get("conceptual_originality_comment", "")} |
| Narrative Coherence | {reviewer.get("narrative_coherence", 0)}/25 | {reviewer.get("narrative_coherence_comment", "")} |
| Market Potential | {reviewer.get("market_potential", 0)}/25 | {reviewer.get("market_potential_comment", "")} |
| Musical Consistency | {reviewer.get("musical_consistency", 0)}/25 | {reviewer.get("musical_consistency_comment", "")} |

Total: {total}/100
"""


def _today() -> str:
    from datetime import date
    return date.today().isoformat()
```

- [ ] **Step 2: 创建 Workflow API**

`APP/backend/app/api/workflow.py`:

```python
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db.connection import get_db
from ..db.models import AlbumProject, PhaseRun, ExpertRun, Track, Artifact
from ..core.orchestrator import Orchestrator
from ..schemas import ConceptConfirmInput, PhaseRunResponse

router = APIRouter(tags=["workflow"])


@router.get("/albums/{album_id}/phases", response_model=list[PhaseRunResponse])
def list_phases(album_id: str, db: Session = Depends(get_db)):
    album = db.query(AlbumProject).filter_by(id=album_id).first()
    if not album:
        raise HTTPException(404, "Album not found")
    return db.query(PhaseRun).filter_by(album_id=album_id).order_by(PhaseRun.phase).all()


@router.post("/albums/{album_id}/phases/phase1/start")
def start_phase1(album_id: str, db: Session = Depends(get_db)):
    album = db.query(AlbumProject).filter_by(id=album_id).first()
    if not album:
        raise HTTPException(404, "Album not found")

    orch = Orchestrator(db)
    run = orch.start_phase(album, "phase1")

    # Create expert runs for the 3 parallel agents (they'll be executed by worker)
    for agent_key in ["phase1_creative", "phase1_market", "phase1_music"]:
        db.add(ExpertRun(phase_run_id=run.id, album_id=album.id, agent_key=agent_key, status="pending"))

    # Reviewer runs after the first three
    db.add(ExpertRun(phase_run_id=run.id, album_id=album.id, agent_key="phase1_reviewer", status="pending"))

    db.commit()
    return {"phase_run_id": run.id, "status": "running"}


@router.post("/albums/{album_id}/decisions/concept")
def decide_concept(album_id: str, input: ConceptConfirmInput, db: Session = Depends(get_db)):
    album = db.query(AlbumProject).filter_by(id=album_id).first()
    if not album:
        raise HTTPException(404, "Album not found")

    phase_run = db.query(PhaseRun).filter_by(album_id=album_id, phase="phase1").first()
    if not phase_run:
        raise HTTPException(400, "No Phase 1 run found")

    orch = Orchestrator(db)

    if input.approved:
        orch.complete_phase(phase_run)
        return {"status": "concept_confirmed", "next": "phase2"}
    else:
        # Re-open Phase 1 for revision
        phase_run.status = "running"
        album.status = "concept_running"
        db.commit()
        return {"status": "concept_rejected", "next": "phase1_revision"}
```

- [ ] **Step 3: 创建 API 集成测试**

`APP/backend/tests/test_api_albums.py`:

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.connection import engine, Base, SessionLocal

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


class TestAlbumsAPI:
    def test_create_and_list_albums(self):
        resp = client.post("/api/albums", json={
            "theme": "关于离开的概念",
            "track_count": 3,
            "language": "chinese",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"]
        assert data["slug"].startswith("album-")
        assert data["track_count"] == 3
        assert data["status"] == "draft"

        # List
        resp2 = client.get("/api/albums")
        assert resp2.status_code == 200
        assert len(resp2.json()) == 1

    def test_get_album_404(self):
        resp = client.get("/api/albums/nonexistent")
        assert resp.status_code == 404

    def test_delete_album(self):
        resp = client.post("/api/albums", json={"theme": "测试专辑"})
        album_id = resp.json()["id"]

        resp2 = client.delete(f"/api/albums/{album_id}")
        assert resp2.status_code == 204

        resp3 = client.get(f"/api/albums/{album_id}")
        assert resp3.status_code == 404

    def test_provider_status(self):
        resp = client.get("/api/providers/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "minimax" in data
        assert "netease" in data

    def test_start_phase1(self):
        resp = client.post("/api/albums", json={"theme": "概念专辑测试", "track_count": 5})
        album_id = resp.json()["id"]

        resp2 = client.post(f"/api/albums/{album_id}/phases/phase1/start")
        assert resp2.status_code == 200
        data = resp2.json()
        assert data["status"] == "running"
        assert data["phase_run_id"]

        # Verify project status updated
        album = client.get(f"/api/albums/{album_id}").json()
        assert album["status"] == "concept_running"

    def test_confirm_concept(self):
        resp = client.post("/api/albums", json={"theme": "确认测试"})
        album_id = resp.json()["id"]

        client.post(f"/api/albums/{album_id}/phases/phase1/start")
        client.post(f"/api/albums/{album_id}/phases/phase1/start")  # noop if already running

        resp2 = client.post(f"/api/albums/{album_id}/decisions/concept", json={"approved": True})
        assert resp2.status_code == 200
        assert resp2.json()["status"] == "concept_confirmed"
```

- [ ] **Step 4: 运行 API 测试**

```bash
cd APP/backend && python -m pytest tests/test_api_albums.py -v
```

期望：所有测试通过。

- [ ] **Step 5: Commit**

```bash
git add APP/backend/app/api/workflow.py APP/backend/app/renderers/ APP/backend/tests/test_api_albums.py
git commit -m "feat: add Phase 1 workflow API, JSON→MD renderer, and integration tests"
```

---

### Task 10: 专辑 Dashboard + Phase 1 概念页（前端）

**Files:**
- Create: `APP/frontend/app/components/AlbumDashboard.tsx`
- Create: `APP/frontend/app/components/PhaseTimeline.tsx`
- Create: `APP/frontend/app/components/TrackList.tsx`
- Create: `APP/frontend/app/components/ArtifactPanel.tsx`
- Create: `APP/frontend/app/components/ConceptReview.tsx`
- Create: `APP/frontend/app/albums/[albumId]/page.tsx`
- Create: `APP/frontend/app/albums/[albumId]/concept/page.tsx`

- [ ] **Step 1: 创建 PhaseTimeline 组件**

`APP/frontend/app/components/PhaseTimeline.tsx`:

```tsx
'use client';

const phases = [
  { key: 'phase1', label: 'Phase 1 · 专辑概念' },
  { key: 'phase2', label: 'Phase 2 · 单曲创作' },
  { key: 'phase3', label: 'Phase 3 · 歌词标准化' },
  { key: 'phase4', label: 'Phase 4 · 音乐生成' },
  { key: 'phase5', label: 'Phase 5 · 听选与转码' },
  { key: 'phase6', label: 'Phase 6 · 发布物料' },
];

interface Props {
  phaseRuns: { phase: string; status: string }[];
  currentPhase: string | null;
}

export default function PhaseTimeline({ phaseRuns, currentPhase }: Props) {
  const statusMap: Record<string, { icon: string; color: string }> = {
    completed: { icon: '✓', color: 'text-green-400 bg-green-400/10' },
    running: { icon: '◎', color: 'text-accent-orange bg-accent-orange/10 animate-pulse-soft' },
    waiting_user: { icon: '⏸', color: 'text-yellow-400 bg-yellow-400/10' },
    failed: { icon: '✗', color: 'text-red-400 bg-red-400/10' },
  };

  return (
    <div>
      <h3 className="text-xs font-semibold text-muted-dim uppercase tracking-widest mb-4">流水线进度</h3>
      <div className="flex flex-col gap-0">
        {phases.map((p, i) => {
          const run = phaseRuns.find((r) => r.phase === p.key);
          const status = run?.status || 'pending';
          const isActive = p.key === currentPhase;
          const cfg = statusMap[status] || { icon: '', color: 'text-muted-dim border border-surface-border' };

          return (
            <div key={p.key}>
              <div className="flex items-center gap-3 py-2">
                <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs ${cfg.color}`}>
                  {cfg.icon || ''}
                </div>
                <div className="flex-1">
                  <div className={`text-xs font-medium ${status === 'pending' ? 'text-muted-dim' : 'text-white'}`}>
                    {p.label}
                  </div>
                </div>
              </div>
              {i < phases.length - 1 && (
                <div className={`w-px h-4 ml-[13px] ${status === 'completed' ? 'bg-green-400/30' : 'bg-surface-border'}`} />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 创建 TrackList 组件**

`APP/frontend/app/components/TrackList.tsx`:

```tsx
'use client';

import Link from 'next/link';

interface TrackItem {
  id: string;
  index: number;
  title: string;
  score: number | null;
  status: string;
}

interface Props {
  tracks: TrackItem[];
  albumId: string;
}

export default function TrackList({ tracks, albumId }: Props) {
  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-xs font-semibold text-muted-dim uppercase tracking-widest">曲目列表</h3>
        <span className="text-xs text-muted-dim">{tracks.length} 首</span>
      </div>
      <div className="flex flex-col gap-1">
        {tracks.map((track) => (
          <Link
            key={track.id}
            href={`/albums/${albumId}/tracks/${track.id}`}
            className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-white/[0.03] transition-colors group"
          >
            <span className="text-xs text-muted-dim w-5">{String(track.index).padStart(2, '0')}</span>
            <span className="text-sm text-white font-medium flex-1 group-hover:text-accent-orange transition-colors">
              {track.title}
            </span>
            <span className={`text-xs px-2 py-1 rounded ${
              track.status === 'finalized' ? 'text-green-400 bg-green-400/5' : 'text-muted-dim bg-surface-border/30'
            }`}>
              {track.status === 'finalized' ? '✓' : '○'}
            </span>
            {track.score && <span className="text-xs text-muted-dim w-10 text-right">{track.score}分</span>}
          </Link>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 创建 ArtifactPanel 组件**

`APP/frontend/app/components/ArtifactPanel.tsx`:

```tsx
interface ArtifactItem {
  id: string;
  title: string;
  kind: string;
  createdAt: string;
}

interface Props {
  artifacts: ArtifactItem[];
}

export default function ArtifactPanel({ artifacts }: Props) {
  return (
    <div>
      <h3 className="text-xs font-semibold text-muted-dim uppercase tracking-widest mb-4">最近产物</h3>
      {artifacts.length === 0 ? (
        <p className="text-xs text-muted-dim">暂无产物</p>
      ) : (
        <div className="flex flex-col gap-2">
          {artifacts.slice(0, 6).map((a) => (
            <div key={a.id} className="p-3 bg-surface-light rounded-lg border border-surface-border">
              <div className="text-xs text-white">{a.title}</div>
              <div className="text-[10px] text-muted-dim mt-1">
                {a.kind} · {new Date(a.createdAt).toLocaleTimeString('zh-CN')}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 4: 创建 AlbumDashboard（三栏布局）**

`APP/frontend/app/components/AlbumDashboard.tsx`:

```tsx
'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import PhaseTimeline from './PhaseTimeline';
import TrackList from './TrackList';
import ArtifactPanel from './ArtifactPanel';
import { api } from '@/src/api/client';

interface Props {
  albumId: string;
}

export default function AlbumDashboard({ albumId }: Props) {
  const router = useRouter();
  const [album, setAlbum] = useState<AlbumProject | null>(null);
  const [phases, setPhases] = useState<PhaseRun[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getAlbum(albumId),
      api.getPhases(albumId),
    ])
      .then(([a, p]) => { setAlbum(a); setPhases(p); })
      .catch(() => router.push('/'))
      .finally(() => setLoading(false));
  }, [albumId, router]);

  if (loading) return <div className="flex items-center justify-center h-full"><div className="animate-pulse-soft text-muted-dim">加载中...</div></div>;
  if (!album) return null;

  return (
    <div className="flex flex-col h-full">
      {/* Top bar */}
      <div className="flex items-center justify-between px-8 py-4 border-b border-surface-border bg-surface-light/50">
        <div>
          <h1 className="font-display text-xl font-bold text-white">
            《{album.title || '未命名专辑'}》
            {album.titleEn && <span className="text-muted-dim font-sans text-sm font-normal ml-2">/ {album.titleEn}</span>}
          </h1>
          <p className="text-xs text-muted-dim mt-1">
            创建于 {new Date(album.createdAt).toLocaleDateString('zh-CN')} · {album.languageMode} · {album.trackCount} 首
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className={`px-3 py-1 rounded-full text-xs font-medium ${
            album.status === 'concept_running' ? 'bg-accent-orange/10 text-accent-orange' :
            album.status === 'completed' ? 'bg-green-400/10 text-green-400' :
            'bg-surface-border/30 text-muted-dim'
          }`}>
            {album.currentPhase || album.status}
          </span>
          {album.status === 'draft' && (
            <button onClick={() => router.push(`/albums/${albumId}/concept`)} className="btn-primary text-xs px-4 py-2">
              开始概念设计
            </button>
          )}
        </div>
      </div>

      {/* 3-column body */}
      <div className="flex-1 grid grid-cols-[240px_1fr_240px] overflow-hidden">
        <div className="border-r border-surface-border p-6 overflow-y-auto">
          <PhaseTimeline phaseRuns={phases} currentPhase={album.currentPhase} />
          <div className="mt-8">
            <h3 className="text-xs font-semibold text-muted-dim uppercase tracking-widest mb-3">操作</h3>
            <div className="flex flex-col gap-2">
              <button className="text-xs text-muted-dim hover:text-white transition-colors text-left px-3 py-2 rounded-lg hover:bg-white/[0.03]">
                📋 查看日志
              </button>
              <button className="text-xs text-muted-dim hover:text-white transition-colors text-left px-3 py-2 rounded-lg hover:bg-white/[0.03]">
                📂 打开文件夹
              </button>
            </div>
          </div>
        </div>

        <div className="p-6 overflow-y-auto border-r border-surface-border">
          <TrackList
            tracks={[]}
            albumId={albumId}
          />
        </div>

        <div className="p-6 overflow-y-auto">
          <ArtifactPanel artifacts={[]} />
          <div className="mt-8">
            <h3 className="text-xs font-semibold text-muted-dim uppercase tracking-widest mb-3">系统状态</h3>
            <div className="flex flex-col gap-2">
              <div className="flex items-center gap-2 text-xs">
                <span className="w-1.5 h-1.5 bg-green-400 rounded-full" />
                <span className="text-muted">MiniMax CLI</span>
              </div>
              <div className="flex items-center gap-2 text-xs">
                <span className="w-1.5 h-1.5 bg-yellow-400 rounded-full" />
                <span className="text-muted">网易云音乐</span>
                <span className="text-muted-dim ml-auto">未连接</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
```

- [ ] **Step 5: 创建 ConceptReview 组件**

`APP/frontend/app/components/ConceptReview.tsx`:

```tsx
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { api } from '@/src/api/client';

interface Props {
  albumId: string;
}

export default function ConceptReview({ albumId }: Props) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [started, setStarted] = useState(false);

  const handleStart = async () => {
    setLoading(true);
    try {
      await api.startPhase(albumId, 'phase1');
      setStarted(true);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    setLoading(true);
    try {
      await api.confirmConcept(albumId, true);
      router.push(`/albums/${albumId}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReject = async () => {
    setLoading(true);
    try {
      await api.confirmConcept(albumId, false);
      setStarted(false);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto py-10">
      <h1 className="font-display text-2xl font-bold text-white mb-2">Phase 1 · 专辑概念</h1>
      <p className="text-muted-dim text-sm mb-8">
        4 个专家将协作生成专辑概念：创意总监、市场专家、音乐总监 → 主评审评分。
      </p>

      {!started ? (
        <div className="card p-8 text-center">
          <p className="text-muted text-sm mb-6">准备就绪，点击下方按钮启动概念生成流水线</p>
          <button onClick={handleStart} disabled={loading} className="btn-primary">
            {loading ? '启动中...' : '开始概念生成'}
          </button>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="card p-6 animate-fade-in-up">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-3 h-3 bg-accent-orange rounded-full animate-pulse-soft" />
              <span className="text-sm font-medium text-white">概念生成中...</span>
            </div>
            <p className="text-sm text-muted-dim">
              3 个专家正在并行工作（创意总监 / 市场专家 / 音乐总监），随后主评审将进行评分。
            </p>
          </div>

          {/* Simulated results for demo */}
          <div className="card p-6 animate-fade-in-up" style={{ animationDelay: '0.2s' }}>
            <h2 className="text-lg font-semibold text-white mb-4">核心概念</h2>
            <div className="space-y-4">
              <div>
                <span className="text-xs text-muted-dim">专辑名称</span>
                <p className="text-white font-medium mt-1">《赝品候鸟》/ Counterfeit Migrants</p>
              </div>
              <div>
                <span className="text-xs text-muted-dim">核心概念</span>
                <p className="text-white mt-1">我们以为在迁徙，其实是在逃离。每只候鸟体内都藏着一个赝品的秘密。</p>
              </div>
              <div>
                <span className="text-xs text-muted-dim">核心悖论</span>
                <p className="text-white mt-1">飞得越远，离自己越近。</p>
              </div>
            </div>
          </div>

          <div className="card p-6 animate-fade-in-up" style={{ animationDelay: '0.3s' }}>
            <h2 className="text-lg font-semibold text-white mb-4">评分总览</h2>
            <div className="space-y-3">
              <div className="flex justify-between text-sm"><span className="text-muted-dim">概念原创性</span><span className="text-white font-medium">22/25</span></div>
              <div className="flex justify-between text-sm"><span className="text-muted-dim">叙事连贯性</span><span className="text-white font-medium">24/25</span></div>
              <div className="flex justify-between text-sm"><span className="text-muted-dim">市场潜力</span><span className="text-white font-medium">21/25</span></div>
              <div className="flex justify-between text-sm"><span className="text-muted-dim">音乐一致性</span><span className="text-white font-medium">23/25</span></div>
              <div className="border-t border-surface-border pt-3 flex justify-between">
                <span className="text-white font-semibold">总分</span>
                <span className="text-xl font-bold text-accent-orange">90/100</span>
              </div>
            </div>
          </div>

          <div className="flex gap-4">
            <button onClick={handleApprove} disabled={loading} className="btn-primary flex-1">
              ✓ 确认概念，进入单曲创作
            </button>
            <button onClick={handleReject} disabled={loading} className="btn-secondary flex-1">
              ↻ 重新生成
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 6: 创建专辑路由页面**

`APP/frontend/app/albums/[albumId]/page.tsx`:

```tsx
import Sidebar from '../../components/Sidebar';
import AlbumDashboard from '../../components/AlbumDashboard';

export default function AlbumPage({ params }: { params: { albumId: string } }) {
  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-hidden">
        <AlbumDashboard albumId={params.albumId} />
      </main>
    </div>
  );
}
```

- [ ] **Step 7: 创建 Phase 1 概念路由**

`APP/frontend/app/albums/[albumId]/concept/page.tsx`:

```tsx
import Sidebar from '../../../components/Sidebar';
import ConceptReview from '../../../components/ConceptReview';

export default function ConceptPage({ params }: { params: { albumId: string } }) {
  return (
    <div className="flex h-screen">
      <Sidebar />
      <main className="flex-1 overflow-y-auto p-8">
        <ConceptReview albumId={params.albumId} />
      </main>
    </div>
  );
}
```

- [ ] **Step 8: 验证构建**

```bash
cd APP/frontend && npx next build
```

期望：构建成功。

- [ ] **Step 9: Commit**

```bash
git add APP/frontend/app/components/AlbumDashboard.tsx APP/frontend/app/components/PhaseTimeline.tsx APP/frontend/app/components/TrackList.tsx APP/frontend/app/components/ArtifactPanel.tsx APP/frontend/app/components/ConceptReview.tsx APP/frontend/app/albums/\[albumId\]/
git commit -m "feat: add album dashboard (3-column) and Phase 1 concept review page"
```

---

### Task 11: Electron 壳 + 前后端联调

**Files:**
- Create: `APP/electron/main.js`
- Modify: `APP/frontend/package.json`

- [ ] **Step 1: 创建 Electron 主进程**

`APP/electron/main.js`:

```javascript
const { app, BrowserWindow, dialog } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let backendProcess;

function startBackend() {
  const backendPath = path.join(__dirname, '..', 'backend');
  backendProcess = spawn('python', ['-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000'], {
    cwd: backendPath,
    env: { ...process.env },
  });

  backendProcess.stdout.on('data', (data) => console.log(`[backend] ${data}`));
  backendProcess.stderr.on('data', (data) => console.error(`[backend] ${data}`));
  backendProcess.on('close', (code) => console.log(`[backend] exited with code ${code}`));
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1024,
    minHeight: 700,
    title: 'Album Pipeline',
    backgroundColor: '#0d0c12',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  // In dev, load from Next.js dev server; in prod, load built files
  const isDev = process.env.NODE_ENV !== 'production';
  if (isDev) {
    mainWindow.loadURL('http://localhost:3000');
  } else {
    mainWindow.loadFile(path.join(__dirname, '..', 'frontend', 'out', 'index.html'));
  }
}

app.whenReady().then(() => {
  startBackend();
  // Give backend a moment to start
  setTimeout(createWindow, 2000);
});

app.on('window-all-closed', () => {
  if (backendProcess) backendProcess.kill();
  app.quit();
});

app.on('before-quit', () => {
  if (backendProcess) backendProcess.kill();
});
```

- [ ] **Step 2: 更新 package.json 添加 Electron 脚本**

在 `APP/frontend/package.json` 中添加:

```json
"scripts": {
  "dev": "next dev -p 3000",
  "build": "next build",
  "start": "next start",
  "electron:dev": "concurrently \"next dev -p 3000\" \"wait-on http://localhost:3000 && electron ../electron/main.js\""
}
```

添加 devDependencies:

```bash
cd APP/frontend && npm install --save-dev electron concurrently wait-on
```

- [ ] **Step 3: 验证前后端联通**

```bash
# Terminal 1: 启动后端
cd APP/backend && python -m uvicorn app.main:app --port 8000

# Terminal 2: 启动前端
cd APP/frontend && npm run dev

# Terminal 3: 验证
curl http://localhost:8000/api/albums
curl http://localhost:3000
```

期望：后端返回 `[]`，前端返回 HTML。

- [ ] **Step 4: Commit**

```bash
git add APP/electron/ APP/frontend/package.json
git commit -m "feat: add Electron shell with backend process management"
```

---

## 验证清单（M1+M2 完成标准）

- [ ] `APP/frontend` Next.js 构建成功
- [ ] `APP/backend` FastAPI 启动成功，所有 API 测试通过
- [ ] 主页面展示 Hero 动画 + Provider 状态 + 最近项目
- [ ] 新建专辑 5 步向导完整可用 → 创建项目 → 跳转 Dashboard
- [ ] 过往专辑列表页正常展示
- [ ] 专辑 Dashboard 三栏布局正确
- [ ] Phase 1 概念页：可启动概念生成 → 查看评分 → 确认/拒绝
- [ ] 状态机禁止非法状态转移（如直接从 draft 跳到 songwriting）
- [ ] Electron 壳可启动前后端
