<script setup lang="ts">
/**
 * 覆盖 valaxy-theme-yun 的 YunProjectCard
 *
 * 1. 修复：github 字段既支持 `owner/repo`，也支持完整 URL（原来的实现会拼出
 *    `https://github.com/https://github.com/...`）。
 * 2. 项目未填写 github 字段时，兜底指向本站作者的 GitHub 主页。
 * 3. 增加可选字段 badge / lang / stars / fork / featured，并补充悬停与入场动效。
 */
import type { CSSProperties } from 'vue'
import { TinyColor } from '@ctrl/tinycolor'
import { useMotion } from '@vueuse/motion'
import { computed, ref } from 'vue'

interface ProjectItem {
  emoji?: string
  name?: string
  desc?: string
  color?: string
  gradient?: boolean
  textColor?: string
  docs?: string
  url?: string
  github?: string
  npm?: string
  badge?: string
  lang?: string
  stars?: number
  fork?: boolean
  featured?: boolean
}

// 与 valaxy-theme-yun/client/constants 中的 cubicBezier.easeIn 保持一致
const easeIn: [number, number, number, number] = [0.18, 0.66, 0.05, 0.96]

const props = defineProps<{
  i: number
  project: ProjectItem
}>()

const cardRef = ref<HTMLElement>()
useMotion(cardRef, {
  initial: {
    opacity: 0,
    y: 50,
  },
  enter: {
    opacity: 1,
    y: 0,
    transition: {
      delay: props.i * 50,
      type: 'spring',
      ease: easeIn,
      damping: 8,
      duration: 400,
    },
  },
})

const cardStyle = computed(() => {
  const styles: CSSProperties = {
    color: props.project.textColor,
  }
  if (props.project.color && (typeof props.project.gradient === 'undefined' || props.project.gradient)) {
    const color = new TinyColor(props.project.color)
    styles['--un-gradient-stops'] = `${color.spin(55).toHexString()}, ${props.project.color}`
    if (!styles.color)
      styles.color = color.isDark() ? 'white' : 'black'
  }
  else {
    styles.backgroundColor = props.project.color || 'rgba(255,255,255,0.9)'
    if (!styles.color)
      styles.color = 'black'
  }
  return styles
})

const githubUrl = computed(() => {
  const raw = props.project.github?.trim()
  if (!raw)
    return 'https://github.com/wusi321'
  if (/^https?:\/\//i.test(raw))
    return raw
  return `https://github.com/${raw.replace(/^\/+/, '')}`
})

const npmLink = computed(() => {
  return props.project.npm ? `https://www.npmjs.com/package/${props.project.npm}` : ''
})

const projectUrl = computed(() => {
  return props.project.url || githubUrl.value
})

const links = computed(() => [
  {
    url: projectUrl.value,
    icon: 'i-ri-global-line',
    color: '#6eb7f9',
  },
  {
    url: props.project.docs,
    icon: 'i-ri-book-line',
    color: '#443ed1',
  },
  {
    url: githubUrl.value,
    icon: 'i-ri-github-line',
    color: 'black',
  },
  {
    url: npmLink.value,
    icon: 'i-ri-npmjs-line',
    color: 'red',
  },
])

const badges = computed(() => {
  const list: string[] = []
  if (props.project.badge)
    list.push(props.project.badge)
  if (props.project.fork && props.project.badge !== 'Fork')
    list.push('Fork')
  return list
})

const meta = computed(() => {
  return [
    props.project.lang,
    props.project.stars ? `★ ${props.project.stars}` : '',
  ].filter(Boolean).join(' · ')
})

const isExternal = computed(() => /^https?:\/\//i.test(projectUrl.value))
</script>

<template>
  <div
    ref="cardRef"
    class="project-card-shell m-2 w-90 max-w-full"
    :class="{ 'is-featured': project.featured }"
  >
    <div
      class="project-card relative flex flex-col items-center overflow-hidden rounded-2xl bg-gradient-to-br p-x-2 shadow-md grayscale-30"
      bg="opacity-80"
      :style="cardStyle"
    >
      <div class="project-card-glow" aria-hidden="true" />

      <div class="project-card-head">
        <span class="project-card-emoji" aria-hidden="true">
          {{ project.emoji || '📦' }}
        </span>
        <span
          v-for="badge in badges"
          :key="badge"
          class="project-card-badge"
        >
          {{ badge }}
        </span>
      </div>

      <a
        :href="projectUrl"
        :target="isExternal ? '_blank' : undefined"
        :rel="isExternal ? 'noopener' : undefined"
        class="project-card-title-link text-unset"
      >
        <h2 text="lg" font="bold" m="2">
          {{ project.name || '忘记叫啥了' }}
        </h2>
      </a>

      <small
        class="project-card-desc block"
        p="2"
        text="center"
        v-html="project.desc || '说点什么好呢'"
      />

      <div v-if="meta" class="project-card-meta">
        {{ meta }}
      </div>

      <div class="project-card-links absolute left-0 right-0 bottom-0 flex items-center justify-center">
        <template v-for="item in links" :key="item.icon">
          <YunProjectLinkItem
            v-if="item.url"
            :item="item"
          />
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
.project-card-shell {
  perspective: 900px;
}

.project-card {
  position: relative;
  min-height: 11.5rem;
  padding: 0 0.5rem 2.9rem;
  border: 1px solid rgb(255 255 255 / 18%);
  box-shadow: 0 10px 24px rgb(15 23 42 / 10%);
  transition:
    transform 0.35s cubic-bezier(0.22, 1, 0.36, 1),
    box-shadow 0.35s ease,
    filter 0.35s ease;
  isolation: isolate;
}

.project-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: -70%;
  width: 55%;
  height: 100%;
  background: linear-gradient(100deg, transparent, rgb(255 255 255 / 22%), transparent);
  transform: skewX(-18deg);
  transition: left 0.65s cubic-bezier(0.22, 1, 0.36, 1);
  pointer-events: none;
  z-index: 1;
}

.project-card:hover {
  transform: translateY(-6px) scale(1.015);
  filter: grayscale(0);
  box-shadow: 0 20px 40px rgb(15 23 42 / 22%);
}

.project-card:hover::before {
  left: 130%;
}

.project-card-glow {
  position: absolute;
  inset: auto -20% -55% -20%;
  height: 70%;
  background: radial-gradient(circle at 50% 50%, rgb(255 255 255 / 30%), transparent 70%);
  opacity: 0.5;
  pointer-events: none;
  transition: opacity 0.35s ease, transform 0.35s ease;
  z-index: -1;
}

.project-card:hover .project-card-glow {
  opacity: 0.75;
  transform: translateY(-6px);
}

.project-card-head {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  margin-top: 0.9rem;
  min-height: 2rem;
}

.project-card-emoji {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.35rem;
  height: 2.35rem;
  border-radius: 14px;
  background: rgb(255 255 255 / 24%);
  box-shadow: inset 0 0 0 1px rgb(255 255 255 / 18%);
  font-size: 1.25rem;
  line-height: 1;
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.project-card:hover .project-card-emoji {
  transform: rotate(-8deg) scale(1.08);
}

.project-card-badge {
  padding: 0.08rem 0.45rem;
  border-radius: 999px;
  font-size: 0.65rem;
  font-weight: 700;
  line-height: 1.4;
  background: rgb(255 255 255 / 26%);
  color: inherit;
  backdrop-filter: blur(4px);
}

.project-card-title-link {
  text-decoration: none;
  color: inherit;
  transition: transform 0.3s ease;
}

.project-card-title-link:hover {
  transform: translateY(-1px);
}

.project-card-title-link h2 {
  line-height: 1.35;
  text-align: center;
}

.project-card-desc {
  max-width: 100%;
  opacity: 0.92;
  line-height: 1.6;
}

.project-card-meta {
  margin-bottom: 0.5rem;
  padding: 0.1rem 0.55rem;
  border-radius: 999px;
  background: rgb(0 0 0 / 10%);
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  opacity: 0.85;
}

.project-card-links {
  height: 2.5rem;
  border-top: 1px solid rgb(255 255 255 / 18%);
  background: rgb(0 0 0 / 6%);
  z-index: 2;
}

@media (prefers-reduced-motion: reduce) {
  .project-card,
  .project-card::before,
  .project-card-emoji,
  .project-card-glow,
  .project-card-title-link {
    transition: none !important;
  }
}
</style>
