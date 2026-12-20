<script setup lang="ts">
// 侧边栏推荐位：链接到早期 Hexo 博客
</script>

<template>
  <YunCard class="adboard-card">
    <a
      href="https://wusi321.github.io/"
      target="_blank"
      rel="noopener"
      class="adboard-link"
    >
      <span class="adboard-glow" aria-hidden="true" />
      <span class="adboard-kicker">另一个博客</span>
      <strong class="adboard-title">半杯凉白开</strong>
      <span class="adboard-desc">基于 Hexo 的早期个人站点</span>
      <span class="adboard-arrow" aria-hidden="true">↗</span>
    </a>
  </YunCard>
</template>

<style scoped>
.adboard-card {
  padding: 0;
  overflow: hidden;
}

.adboard-link {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  width: 100%;
  padding: 1.1rem 1rem;
  border-radius: 1rem;
  color: var(--va-c-text, inherit);
  text-decoration: none;
  background: linear-gradient(135deg, rgb(37 99 235 / 8%), rgb(236 72 153 / 8%));
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.adboard-link:hover {
  transform: translateY(-3px);
  box-shadow: 0 14px 28px rgb(37 99 235 / 14%);
}

.adboard-glow {
  position: absolute;
  top: -60px;
  right: -40px;
  width: 130px;
  height: 130px;
  border-radius: 50%;
  background: #8b5cf6;
  filter: blur(46px);
  opacity: 0.2;
  pointer-events: none;
  transition: opacity 0.3s ease;
}

.adboard-link:hover .adboard-glow {
  opacity: 0.32;
}

.adboard-kicker {
  font-size: 0.68rem;
  letter-spacing: 0.16em;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
}

.adboard-title {
  font-family: var(--va-font-serif, serif);
  font-size: 0.95rem;
  font-weight: 800;
  background: linear-gradient(120deg, #2563eb, #7c3aed 55%, #ec4899);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.adboard-desc {
  font-size: 0.7rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
}

.adboard-arrow {
  position: absolute;
  right: 0.7rem;
  bottom: 0.55rem;
  font-size: 0.8rem;
  color: var(--va-c-primary, #2563eb);
  opacity: 0.7;
  transition: transform 0.25s ease, opacity 0.25s ease;
}

.adboard-link:hover .adboard-arrow {
  transform: translate(2px, -2px);
  opacity: 1;
}

@media (prefers-reduced-motion: reduce) {
  .adboard-link,
  .adboard-glow,
  .adboard-arrow {
    transition: none !important;
  }
}
</style>
