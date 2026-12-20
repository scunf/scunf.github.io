<script setup lang="ts">
import { computed, ref } from 'vue'
import data from '../data/github-repos.json'

interface Repo {
  name: string
  desc: string
  language: string | null
  stars: number
  forks: number
  isFork: boolean
  upstream?: string
  category: string
  updatedAt: string
  featured?: boolean
  highlight?: string
}

const repos = data.repos as Repo[]
const owner = data.owner
const generatedAt = data.generatedAt

const categories = [
  { key: 'all', label: '全部', emoji: '✨' },
  { key: 'robotics', label: '机器人', emoji: '🦿' },
  { key: 'ai', label: 'AI · Agent', emoji: '🧠' },
  { key: 'desktop', label: '桌面应用', emoji: '🪟' },
  { key: 'tools', label: '工具 · 系统', emoji: '🧰' },
  { key: 'web', label: '站点', emoji: '🌐' },
] as const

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

const active = ref<string>('all')
const originalOnly = ref(false)

const counts = computed<Record<string, number>>(() => {
  const result: Record<string, number> = { all: repos.length }
  for (const repo of repos)
    result[repo.category] = (result[repo.category] || 0) + 1
  return result
})

const stats = computed(() => ({
  total: repos.length,
  originals: repos.filter(repo => !repo.isFork).length,
  forks: repos.filter(repo => repo.isFork).length,
  stars: repos.reduce((sum, repo) => sum + repo.stars, 0),
}))

const filtered = computed(() => repos
  .filter(repo => (active.value === 'all' || repo.category === active.value) && (!originalOnly.value || !repo.isFork))
  .sort((a, b) =>
    Number(Boolean(b.featured)) - Number(Boolean(a.featured))
    || b.stars - a.stars
    || a.name.localeCompare(b.name),
  ))

function languageColor(language: string | null) {
  return language ? langColors[language] || '#94a3b8' : '#94a3b8'
}
</script>

<template>
  <section class="repo-board" aria-label="GitHub 仓库地图">
    <div class="repo-board-stats">
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.total }}</span>
        <span class="repo-stat-label">公开仓库</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.originals }}</span>
        <span class="repo-stat-label">原创仓库</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.forks }}</span>
        <span class="repo-stat-label">Fork 仓库</span>
      </div>
      <div class="repo-stat">
        <span class="repo-stat-value">{{ stats.stars }}</span>
        <span class="repo-stat-label">累计 Star</span>
      </div>
    </div>

    <div class="repo-board-toolbar" aria-label="按分类筛选仓库">
      <button
        v-for="category in categories"
        :key="category.key"
        type="button"
        class="repo-chip"
        :class="{ active: active === category.key }"
        @click="active = category.key"
      >
        <span aria-hidden="true">{{ category.emoji }}</span>
        {{ category.label }}
        <span class="repo-chip-count">{{ counts[category.key] || 0 }}</span>
      </button>
      <button
        type="button"
        class="repo-chip repo-chip-fork"
        :class="{ active: originalOnly }"
        @click="originalOnly = !originalOnly"
      >
        {{ originalOnly ? '✓ ' : '' }}只看原创
      </button>
    </div>

    <TransitionGroup name="repo-list" tag="div" class="repo-grid">
      <a
        v-for="repo in filtered"
        :key="repo.name"
        :href="`https://github.com/${owner}/${repo.name}`"
        target="_blank"
        rel="noopener"
        class="repo-card"
        :style="{ '--repo-accent': categoryMap[repo.category]?.color || '#64748b' }"
      >
        <div class="repo-card-top">
          <span class="repo-cat">
            <span aria-hidden="true">{{ categoryMap[repo.category]?.emoji }}</span>
            {{ categoryMap[repo.category]?.label }}
          </span>
          <span
            v-if="repo.isFork"
            class="repo-fork"
            :title="repo.upstream ? `Fork 自 ${repo.upstream}` : 'Fork 仓库'"
          >Fork</span>
        </div>
        <h3 class="repo-name">{{ repo.name }}</h3>
        <p class="repo-desc">{{ repo.desc || '暂无简介' }}</p>
        <div class="repo-card-bottom">
          <span class="repo-meta">
            <span v-if="repo.language" class="repo-lang">
              <i :style="{ backgroundColor: languageColor(repo.language) }" />{{ repo.language }}
            </span>
            <span v-if="repo.stars" class="repo-stars">★ {{ repo.stars }}</span>
          </span>
          <span class="repo-arrow" aria-hidden="true">↗</span>
        </div>
      </a>
    </TransitionGroup>

    <p class="repo-board-note">
      当前展示 {{ filtered.length }} / {{ stats.total }} 个仓库 · 数据整理自 GitHub（{{ generatedAt }}）· Fork 仓库版权归原作者所有。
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

.repo-board-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.repo-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.35rem 0.7rem;
  border: 1px solid var(--repo-border);
  border-radius: 999px;
  background: var(--repo-card-bg);
  color: var(--va-c-text, inherit);
  font-size: 0.8rem;
  line-height: 1.2;
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease, background-color 0.25s ease;
}

.repo-chip:hover {
  transform: translateY(-2px);
  border-color: rgb(59 130 246 / 45%);
  box-shadow: 0 6px 16px rgb(59 130 246 / 12%);
}

.repo-chip.active {
  color: #fff;
  border-color: transparent;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  box-shadow: 0 8px 20px rgb(79 70 229 / 28%);
}

.repo-chip-count {
  font-size: 0.68rem;
  opacity: 0.75;
}

.repo-chip-fork {
  margin-left: auto;
}

.repo-chip-fork.active {
  background: linear-gradient(120deg, #0f766e, #0d9488);
  box-shadow: 0 8px 20px rgb(13 148 136 / 24%);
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
  padding: 0.95rem 1rem;
  border: 1px solid var(--repo-border);
  border-radius: 16px;
  background: var(--repo-card-bg);
  color: var(--va-c-text, inherit);
  text-decoration: none;
  overflow: hidden;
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

.repo-card:hover {
  transform: translateY(-4px);
  border-color: color-mix(in srgb, var(--repo-accent) 45%, var(--repo-border));
  box-shadow: 0 14px 30px rgb(15 23 42 / 12%);
  background: var(--repo-card-hover);
}

.repo-card:hover::after {
  opacity: 0.16;
}

.repo-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.repo-cat {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.7rem;
  color: var(--repo-text-light);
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

.repo-card:hover .repo-name {
  color: var(--va-c-primary, #2563eb);
}

.repo-desc {
  margin: 0;
  color: var(--repo-text-light);
  font-size: 0.8rem;
  line-height: 1.55;
  display: -webkit-box;
  -webkit-line-clamp: 2;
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
  color: var(--repo-text-light);
  text-align: center;
}

.repo-list-move,
.repo-list-enter-active,
.repo-list-leave-active {
  transition: all 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.repo-list-enter-from,
.repo-list-leave-to {
  opacity: 0;
  transform: translateY(12px) scale(0.97);
}

.repo-list-leave-active {
  position: absolute;
  pointer-events: none;
}

@media (max-width: 767px) {
  .repo-board {
    padding: 0.9rem;
    border-radius: 18px;
  }

  .repo-board-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .repo-chip-fork {
    margin-left: 0;
  }

  .repo-grid {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  .repo-card,
  .repo-chip,
  .repo-arrow,
  .repo-list-move,
  .repo-list-enter-active,
  .repo-list-leave-active {
    transition: none !important;
  }
}
</style>
