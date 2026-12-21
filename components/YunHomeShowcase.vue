<script setup lang="ts">
import { computed } from 'vue'
import data from '../data/github-repos.json'

interface Repo {
  name: string
  desc: string
  language: string | null
  stars: number
  isFork: boolean
  category: string
  highlight?: string
  featured?: boolean
}

const categoryMeta: Record<string, { label: string; emoji: string; color: string }> = {
  robotics: { label: '机器人', emoji: '🦿', color: '#0ea5e9' },
  ai: { label: 'AI · Agent', emoji: '🧠', color: '#8b5cf6' },
  desktop: { label: '桌面应用', emoji: '🪟', color: '#f59e0b' },
  tools: { label: '工具 · 系统', emoji: '🧰', color: '#10b981' },
  web: { label: '站点', emoji: '🌐', color: '#ec4899' },
}

const featured = computed(() =>
  (data.repos as Repo[])
    .filter(repo => repo.featured)
    .sort((a, b) => b.stars - a.stars || a.name.localeCompare(b.name)),
)
</script>

<template>
  <section class="home-showcase">
    <div class="showcase-inner">
      <header class="showcase-header">
        <div>
          <p class="showcase-eyebrow">
            <span class="showcase-eyebrow-dot" />
            SELECTED WORKS
          </p>
          <h2 class="showcase-title">
            精选作品
            <span class="showcase-title-sub">机器人 · AI 工具 · 桌面应用</span>
          </h2>
          <p class="showcase-lead">
            从轮足机器人的机械、仿真与强化学习，到 DSH 插件、Linux 桌面端、桌面信息岛与开发板运维台。
          </p>
        </div>
        <div class="showcase-actions">
          <a class="showcase-link showcase-link-primary" href="/posts/liucunfu-portfolio">
            查看完整作品集
            <span aria-hidden="true">→</span>
          </a>
          <a class="showcase-link" href="https://github.com/wusi321" target="_blank" rel="noopener">
            GitHub · wusi321
            <span aria-hidden="true">↗</span>
          </a>
        </div>
      </header>

      <div class="showcase-grid" :class="{ 'showcase-grid--many': featured.length > 8 }">
        <a
          v-for="(repo, index) in featured"
          :key="repo.name"
          :href="`https://github.com/wusi321/${repo.name}`"
          target="_blank"
          rel="noopener"
          class="showcase-card"
          :style="{
            '--showcase-accent': categoryMeta[repo.category]?.color || '#64748b',
            '--showcase-index': index,
          }"
        >
          <div class="showcase-card-top">
            <span class="showcase-icon" aria-hidden="true">
              {{ categoryMeta[repo.category]?.emoji || '📦' }}
            </span>
            <span class="showcase-category">{{ categoryMeta[repo.category]?.label }}</span>
            <span v-if="repo.isFork" class="showcase-fork">Fork</span>
          </div>
          <h3 class="showcase-card-title">{{ repo.name }}</h3>
          <p v-if="repo.highlight" class="showcase-highlight">{{ repo.highlight }}</p>
          <p class="showcase-card-desc">{{ repo.desc }}</p>
          <div class="showcase-card-foot">
            <span v-if="repo.language" class="showcase-lang">{{ repo.language }}</span>
            <span v-if="repo.stars" class="showcase-stars">★ {{ repo.stars }}</span>
            <span class="showcase-arrow" aria-hidden="true">↗</span>
          </div>
        </a>
      </div>
    </div>
  </section>
</template>

<style scoped>
.home-showcase {
  width: 100%;
  max-width: 76rem;
  margin: 3.5rem auto 0;
  padding: 0 1rem;
}

.showcase-inner {
  position: relative;
  padding: clamp(1.25rem, 3vw, 2.4rem);
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 28px;
  background:
    radial-gradient(circle at 0% 0%, rgb(59 130 246 / 13%), transparent 38%),
    radial-gradient(circle at 100% 0%, rgb(168 85 247 / 11%), transparent 36%),
    radial-gradient(circle at 50% 100%, rgb(20 184 166 / 8%), transparent 40%),
    var(--va-c-bg-soft, #f8fafc);
  overflow: hidden;
}

.showcase-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.showcase-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 0 0.4rem;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  color: var(--va-c-primary, #2563eb);
}

.showcase-eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--va-c-primary, #2563eb);
  box-shadow: 0 0 0 4px rgb(37 99 235 / 15%);
  animation: showcase-pulse 2.4s ease-in-out infinite;
}

.showcase-title {
  margin: 0;
  font-family: var(--va-font-serif, serif);
  font-size: clamp(1.5rem, 2.4vw, 2.15rem);
  line-height: 1.2;
  color: var(--va-c-text, inherit);
}

.showcase-title-sub {
  display: inline-block;
  margin-left: 0.6rem;
  font-family: var(--va-font-sans, sans-serif);
  font-size: 0.78rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  vertical-align: middle;
}

.showcase-lead {
  margin: 0.55rem 0 0;
  max-width: 38rem;
  font-size: 0.86rem;
  line-height: 1.7;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
}

.showcase-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.5rem;
  flex-shrink: 0;
}

.showcase-link {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.45rem 0.8rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 999px;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-size: 0.78rem;
  text-decoration: none;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.showcase-link:hover {
  transform: translateY(-2px);
  border-color: rgb(59 130 246 / 40%);
  box-shadow: 0 8px 18px rgb(37 99 235 / 12%);
}

.showcase-link-primary {
  color: #fff;
  border-color: transparent;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  box-shadow: 0 8px 20px rgb(79 70 229 / 25%);
}

.showcase-link-primary:hover {
  box-shadow: 0 12px 26px rgb(79 70 229 / 32%);
}

.showcase-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.85rem;
}

@media (min-width: 1101px) {
  .showcase-grid--many {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

.showcase-card {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 1rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 18px;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  text-decoration: none;
  overflow: hidden;
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease, border-color 0.3s ease;
  animation: showcase-rise 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
  animation-delay: calc(var(--showcase-index) * 55ms);
}

.showcase-card::before {
  content: '';
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: linear-gradient(90deg, var(--showcase-accent), transparent);
  opacity: 0.8;
}

.showcase-card::after {
  content: '';
  position: absolute;
  right: -50px;
  top: -60px;
  width: 150px;
  height: 150px;
  border-radius: 50%;
  background: var(--showcase-accent);
  filter: blur(52px);
  opacity: 0.1;
  transition: opacity 0.3s ease;
  pointer-events: none;
}

.showcase-card:hover {
  transform: translateY(-6px);
  border-color: color-mix(in srgb, var(--showcase-accent) 40%, var(--va-c-divider, rgb(127 127 127 / 18%)));
  box-shadow: 0 18px 36px rgb(15 23 42 / 14%);
}

.showcase-card:hover::after {
  opacity: 0.22;
}

.showcase-card-top {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  margin-bottom: 0.65rem;
}

.showcase-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  border-radius: 12px;
  background: color-mix(in srgb, var(--showcase-accent) 14%, transparent);
  font-size: 1rem;
  transition: transform 0.3s ease;
}

.showcase-card:hover .showcase-icon {
  transform: rotate(-8deg) scale(1.08);
}

.showcase-category {
  font-size: 0.68rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
}

.showcase-fork {
  margin-left: auto;
  padding: 0.05rem 0.4rem;
  border-radius: 999px;
  font-size: 0.62rem;
  font-weight: 600;
  color: #b45309;
  background: rgb(245 158 11 / 14%);
}

:global(.dark) .showcase-fork {
  color: #fbbf24;
}

.showcase-card-title {
  margin: 0;
  font-family: var(--va-font-mono, ui-monospace, monospace);
  font-size: 0.9rem;
  font-weight: 700;
  line-height: 1.35;
  word-break: break-word;
}

.showcase-highlight {
  display: inline-flex;
  align-self: flex-start;
  margin: 0.45rem 0 0;
  padding: 0.12rem 0.48rem;
  border-radius: 999px;
  font-size: 0.65rem;
  font-weight: 600;
  color: var(--showcase-accent);
  background: color-mix(in srgb, var(--showcase-accent) 12%, transparent);
}

.showcase-card-desc {
  margin: 0.45rem 0 0.7rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.76rem;
  line-height: 1.55;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.showcase-card-foot {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  margin-top: auto;
  padding-top: 0.4rem;
  font-size: 0.7rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
}

.showcase-stars {
  color: #eab308;
  font-weight: 600;
}

.showcase-arrow {
  margin-left: auto;
  color: var(--showcase-accent);
  opacity: 0.6;
  transition: transform 0.25s ease, opacity 0.25s ease;
}

.showcase-card:hover .showcase-arrow {
  transform: translate(2px, -2px);
  opacity: 1;
}

@keyframes showcase-rise {
  from {
    opacity: 0;
    transform: translateY(22px) scale(0.98);
  }

  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes showcase-pulse {
  0%,
  100% {
    transform: scale(1);
    opacity: 1;
  }

  50% {
    transform: scale(0.75);
    opacity: 0.6;
  }
}

@media (max-width: 1100px) {
  .showcase-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 767px) {
  .home-showcase {
    margin-top: 2.5rem;
  }

  .showcase-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .showcase-actions {
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
  }

  .showcase-title-sub {
    display: block;
    margin: 0.35rem 0 0;
  }
}

@media (max-width: 520px) {
  .showcase-grid {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  .showcase-card,
  .showcase-eyebrow-dot {
    animation: none;
  }

  .showcase-card,
  .showcase-icon,
  .showcase-arrow,
  .showcase-link {
    transition: none !important;
  }
}
</style>
