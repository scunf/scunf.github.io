<script setup lang="ts">
import { computed } from 'vue'
import data from '../data/github-repos.json'

interface PinnedRepo {
  owner?: string
  name: string
  desc: string
  language: string | null
  stars: number
  forks: number
  isFork: boolean
  team?: boolean
  role?: string
  category: string
  highlight?: string
  url?: string
}

const defaultOwner = data.owner
const pinned = data.pinned as PinnedRepo[]

const categoryMap: Record<string, { label: string; emoji: string; color: string }> = {
  robotics: { label: '机器人', emoji: '🦿', color: '#0ea5e9' },
  ai: { label: 'AI · Agent', emoji: '🧠', color: '#8b5cf6' },
  desktop: { label: '桌面应用', emoji: '🪟', color: '#f59e0b' },
  tools: { label: '工具 · 系统', emoji: '🧰', color: '#10b981' },
  web: { label: '站点', emoji: '🌐', color: '#ec4899' },
}

const langColors: Record<string, string> = {
  Python: '#3776ab',
  Rust: '#dea584',
  TypeScript: '#3178c6',
  JavaScript: '#f1e05a',
  C: '#555555',
  Tcl: '#e4cc98',
  HTML: '#e34c26',
  Astro: '#ff5a03',
}

const stats = computed(() => ({
  total: pinned.length,
  personal: pinned.filter(repo => !repo.team).length,
  team: pinned.filter(repo => repo.team).length,
  forks: pinned.filter(repo => repo.isFork).length,
}))

function repoOwner(repo: PinnedRepo) {
  return repo.owner || defaultOwner
}

function repoUrl(repo: PinnedRepo) {
  return repo.url || `https://github.com/${repoOwner(repo)}/${repo.name}`
}

function languageColor(language: string | null) {
  return language ? langColors[language] || '#94a3b8' : '#94a3b8'
}
</script>

<template>
  <section class="repo-board" aria-label="GitHub 置顶仓库">
    <div class="repo-board-stats">
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.total }}</span>
        <span class="repo-stat-label">置顶仓库</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.personal }}</span>
        <span class="repo-stat-label">个人仓库</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.team }}</span>
        <span class="repo-stat-label">战队项目</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.forks }}</span>
        <span class="repo-stat-label">Fork 仓库</span>
      </div>
    </div>

    <div class="repo-board-head">
      <span class="repo-pin-badge">PINNED</span>
      <span class="repo-board-head-text">按 GitHub 主页置顶顺序展示</span>
      <a
        class="repo-board-all"
        href="https://github.com/wusi321?tab=repositories"
        target="_blank"
        rel="noopener"
      >
        查看全部仓库 ↗
      </a>
    </div>

    <div class="repo-grid">
      <a
        v-for="(repo, index) in pinned"
        :key="`${repoOwner(repo)}/${repo.name}`"
        :href="repoUrl(repo)"
        target="_blank"
        rel="noopener"
        class="repo-card"
        :class="{ 'is-team': repo.team }"
        :style="{
          '--repo-accent': categoryMap[repo.category]?.color || '#64748b',
          '--repo-index': index,
        }"
      >
        <div class="repo-card-top">
          <span class="repo-pin-index">{{ String(index + 1).padStart(2, '0') }}</span>
          <span class="repo-cat">
            <span aria-hidden="true">{{ categoryMap[repo.category]?.emoji }}</span>
            {{ categoryMap[repo.category]?.label }}
          </span>
          <span class="repo-badges">
            <span v-if="repo.team" class="repo-team">战队项目</span>
            <span v-if="repo.isFork" class="repo-fork" title="Fork 仓库">Fork</span>
          </span>
        </div>

        <h3 class="repo-name">
          <span class="repo-owner">{{ repoOwner(repo) }}/</span>{{ repo.name }}
        </h3>

        <p v-if="repo.role" class="repo-role">{{ repo.role }}</p>
        <p v-if="repo.highlight" class="repo-highlight">{{ repo.highlight }}</p>
        <p class="repo-desc">{{ repo.desc || '暂无简介' }}</p>

        <div class="repo-card-bottom">
          <span class="repo-meta">
            <span v-if="repo.language" class="repo-lang">
              <i :style="{ backgroundColor: languageColor(repo.language) }" />{{ repo.language }}
            </span>
            <span v-if="repo.stars" class="repo-stars">★ {{ repo.stars }}</span>
            <span v-if="repo.forks" class="repo-forks">{{ repo.forks }} Fork</span>
          </span>
          <span class="repo-arrow" aria-hidden="true">↗</span>
        </div>
      </a>
    </div>

    <p class="repo-board-note">
      置顶顺序来自 GitHub 主页；第一个 zeitvex/RC_WheelLeg 为战队项目，我是开发者之一；Fork 仓库版权归原作者所有。
    </p>
  </section>
</template>

<style scoped>
.repo-board {
  --repo-border: var(--va-c-divider, rgb(127 127 127 / 20%));
  --repo-card-bg: var(--va-c-bg, #fff);
  --repo-card-hover: var(--va-c-bg-soft, #f7f7f8);
  --repo-text-light: var(--va-c-text-2, rgb(127 127 127 / 85%));

  margin: 1.25rem 0 0.5rem;
  padding: 1.25rem;
  border: 1px solid var(--repo-border);
  border-radius: 24px;
  background:
    radial-gradient(circle at 0% 0%, rgb(59 130 246 / 12%), transparent 42%),
    radial-gradient(circle at 100% 0%, rgb(168 85 247 / 10%), transparent 40%);
}

.repo-board-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.repo-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.15rem;
  padding: 0.7rem 0.5rem;
  border-radius: 16px;
  background: rgb(var(--va-c-primary-rgb, 0 120 231) / 6%);
  border: 1px solid var(--repo-border);
}

.repo-stat-value {
  font-size: 1.5rem;
  font-weight: 800;
  line-height: 1.1;
  background: linear-gradient(120deg, #2563eb, #8b5cf6);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.repo-stat-label {
  font-size: 0.75rem;
  color: var(--repo-text-light);
}

.repo-board-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.repo-pin-badge {
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  font-size: 0.62rem;
  font-weight: 800;
  letter-spacing: 0.12em;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
}

.repo-board-head-text {
  font-size: 0.75rem;
  color: var(--repo-text-light);
}

.repo-board-all {
  margin-left: auto;
  font-size: 0.75rem;
  color: var(--va-c-primary, #2563eb);
  text-decoration: none;
  transition: color 0.2s ease, transform 0.2s ease;
}

.repo-board-all:hover {
  color: var(--wusi-accent-2, #7c3aed);
  transform: translateX(2px);
}

.repo-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.repo-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  min-width: 0;
  padding: 0.95rem 1rem 0.95rem 1.15rem;
  border: 1px solid var(--repo-border);
  border-radius: 16px;
  background: var(--repo-card-bg);
  color: var(--va-c-text, inherit);
  text-decoration: none;
  overflow: hidden;
  animation: repo-pin-in 0.5s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--repo-index, 0) * 55ms);
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease, border-color 0.3s ease, background-color 0.3s ease;
}

.repo-card::before {
  content: '';
  position: absolute;
  inset: 0 auto 0 0;
  width: 3px;
  background: var(--repo-accent);
  opacity: 0.85;
}

.repo-card::after {
  content: '';
  position: absolute;
  inset: -60% -20% auto auto;
  width: 160px;
  height: 160px;
  border-radius: 50%;
  background: var(--repo-accent);
  filter: blur(46px);
  opacity: 0;
  transition: opacity 0.35s ease;
  pointer-events: none;
}

.repo-card.is-team {
  background:
    linear-gradient(120deg, rgb(245 158 11 / 9%), rgb(124 58 237 / 7%)),
    var(--repo-card-bg);
  border-color: rgb(245 158 11 / 38%);
}

.repo-card:hover {
  transform: translateY(-4px);
  border-color: color-mix(in srgb, var(--repo-accent) 45%, var(--repo-border));
  box-shadow: 0 14px 30px rgb(15 23 42 / 12%);
  background-color: var(--repo-card-hover);
}

.repo-card:hover::after {
  opacity: 0.16;
}

.repo-card-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.repo-pin-index {
  font-family: var(--va-font-mono, ui-monospace, monospace);
  font-size: 0.68rem;
  font-weight: 700;
  color: var(--repo-accent);
  opacity: 0.9;
}

.repo-cat {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.7rem;
  color: var(--repo-text-light);
}

.repo-badges {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  margin-left: auto;
}

.repo-team {
  padding: 0.05rem 0.42rem;
  border-radius: 999px;
  font-size: 0.65rem;
  font-weight: 700;
  color: #b45309;
  background: rgb(245 158 11 / 16%);
  border: 1px solid rgb(245 158 11 / 32%);
}

:global(.dark) .repo-team {
  color: #fbbf24;
}

.repo-fork {
  padding: 0.05rem 0.42rem;
  border-radius: 999px;
  font-size: 0.65rem;
  font-weight: 600;
  color: #b45309;
  background: rgb(245 158 11 / 14%);
  border: 1px solid rgb(245 158 11 / 25%);
}

:global(.dark) .repo-fork {
  color: #fbbf24;
  background: rgb(245 158 11 / 14%);
}

.repo-name {
  margin: 0;
  font-family: var(--va-font-mono, ui-monospace, monospace);
  font-size: 0.92rem;
  font-weight: 700;
  line-height: 1.35;
  word-break: break-word;
}

.repo-owner {
  color: var(--repo-text-light);
  font-weight: 500;
}

.repo-card:hover .repo-name {
  color: var(--va-c-primary, #2563eb);
}

.repo-role {
  display: inline-flex;
  align-self: flex-start;
  margin: 0;
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  font-size: 0.68rem;
  font-weight: 600;
  color: #b45309;
  background: rgb(245 158 11 / 14%);
}

:global(.dark) .repo-role {
  color: #fbbf24;
}

.repo-highlight {
  display: inline-flex;
  align-self: flex-start;
  margin: 0;
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  font-size: 0.68rem;
  font-weight: 600;
  color: var(--repo-accent);
  background: color-mix(in srgb, var(--repo-accent) 12%, transparent);
}

.repo-desc {
  margin: 0;
  color: var(--repo-text-light);
  font-size: 0.8rem;
  line-height: 1.55;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.repo-card-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  margin-top: auto;
  padding-top: 0.2rem;
}

.repo-meta {
  display: inline-flex;
  align-items: center;
  gap: 0.65rem;
  font-size: 0.72rem;
  color: var(--repo-text-light);
}

.repo-lang {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
}

.repo-lang i {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.repo-stars {
  color: #eab308;
  font-weight: 600;
}

.repo-forks {
  color: var(--repo-text-light);
}

.repo-arrow {
  font-size: 0.9rem;
  color: var(--va-c-primary, #2563eb);
  opacity: 0.55;
  transition: transform 0.25s ease, opacity 0.25s ease;
}

.repo-card:hover .repo-arrow {
  transform: translate(2px, -2px);
  opacity: 1;
}

.repo-board-note {
  margin: 0.9rem 0 0;
  font-size: 0.72rem;
  line-height: 1.6;
  color: var(--repo-text-light);
  text-align: center;
}

@keyframes repo-pin-in {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.98);
  }

  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@media (max-width: 767px) {
  .repo-board {
    padding: 0.9rem;
    border-radius: 18px;
  }

  .repo-board-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .repo-board-all {
    margin-left: 0;
  }

  .repo-grid {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  .repo-card,
  .repo-board-all,
  .repo-arrow {
    animation: none !important;
    transition: none !important;
  }
}
</style>
