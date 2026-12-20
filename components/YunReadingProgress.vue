<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const progress = ref(0)
const visible = ref(false)
let frame = 0

function measure() {
  frame = 0
  if (typeof window === 'undefined')
    return

  const article = document.querySelector<HTMLElement>('.markdown-body')
  const doc = document.documentElement
  const max = doc.scrollHeight - window.innerHeight
  let ratio = max > 0 ? window.scrollY / max : 0

  if (article) {
    const top = article.getBoundingClientRect().top + window.scrollY - 96
    const height = article.scrollHeight - window.innerHeight * 0.35
    if (height > 0)
      ratio = (window.scrollY - top) / height
  }

  progress.value = Math.min(1, Math.max(0, ratio))
  visible.value = window.scrollY > 160 && progress.value > 0.005
}

function schedule() {
  if (frame)
    return
  frame = window.requestAnimationFrame(measure)
}

onMounted(() => {
  measure()
  window.addEventListener('scroll', schedule, { passive: true })
  window.addEventListener('resize', schedule)
})

onBeforeUnmount(() => {
  window.removeEventListener('scroll', schedule)
  window.removeEventListener('resize', schedule)
  if (frame)
    window.cancelAnimationFrame(frame)
})

watch(() => route.path, () => {
  window.requestAnimationFrame(measure)
})
</script>

<template>
  <div
    class="yun-reading-progress"
    :class="{ 'is-visible': visible }"
    aria-hidden="true"
  >
    <div
      class="yun-reading-progress-bar"
      :style="{ transform: `scaleX(${progress})` }"
    />
  </div>
</template>

<style scoped>
.yun-reading-progress {
  position: fixed;
  inset: 0 0 auto 0;
  z-index: 100;
  height: 3px;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s ease;
  background: rgb(127 127 127 / 8%);
}

.yun-reading-progress.is-visible {
  opacity: 1;
}

.yun-reading-progress-bar {
  height: 100%;
  width: 100%;
  transform-origin: 0 50%;
  background: linear-gradient(90deg, #2563eb, #7c3aed 55%, #ec4899);
  box-shadow: 0 0 12px rgb(99 102 241 / 55%);
  transition: transform 0.12s linear;
  will-change: transform;
}

@media (prefers-reduced-motion: reduce) {
  .yun-reading-progress-bar {
    transition: none;
  }
}
</style>
