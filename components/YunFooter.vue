<script lang="ts" setup>
import { useScriptTag } from '@vueuse/core'
import { onBeforeUnmount, onMounted, ref } from 'vue'
import YunFooter from 'valaxy-theme-yun/components/YunFooter.vue'

// 引入不蒜子统计脚本
useScriptTag('//busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js')

// 本站运行时间（替代未安装的 VCLiveTime 组件，避免页脚出现未解析组件）
const since = new Date('2024-01-01T00:00:00+08:00').getTime()
const liveDays = ref(0)
const liveClock = ref('')
let timer: ReturnType<typeof setInterval> | undefined

function updateLiveTime() {
  const diff = Math.max(0, Date.now() - since)
  const totalSeconds = Math.floor(diff / 1000)
  const days = Math.floor(totalSeconds / 86400)
  const hours = Math.floor((totalSeconds % 86400) / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = totalSeconds % 60
  liveDays.value = days
  liveClock.value = [hours, minutes, seconds]
    .map(value => String(value).padStart(2, '0'))
    .join(':')
}

onMounted(() => {
  updateLiveTime()
  timer = setInterval(updateLiveTime, 1000)
})

onBeforeUnmount(() => {
  if (timer)
    clearInterval(timer)
})
</script>

<template>
  <YunFooter>
    <!-- 自定义页脚内容 -->
    <!-- 这里的 id 是不蒜子统计专用的，请勿修改 -->
    <div class="busuanzi-stats">
      <span id="busuanzi_container_site_pv" style="display:none">
        本站总访问量 <span id="busuanzi_value_site_pv" /> 次
      </span>
      <span class="mx-2">|</span>
      <span id="busuanzi_container_site_uv" style="display:none">
        本站访客数 <span id="busuanzi_value_site_uv" /> 人次
      </span>
    </div>

    <!-- 网站运行时间 -->
    <div class="live-time" mt="2">
      <span>本站已运行</span>
      <strong>{{ liveDays }}</strong>
      <span>天</span>
      <span class="live-clock">{{ liveClock || '--:--:--' }}</span>
    </div>
  </YunFooter>
</template>

<style scoped>
.busuanzi-stats {
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 0.8rem;
  margin-top: 0.5rem;
  opacity: 0.8;
}

.live-time {
  display: flex;
  justify-content: center;
  align-items: baseline;
  gap: 0.3rem;
  font-size: 0.8rem;
  opacity: 0.8;
}

.live-time strong {
  color: var(--va-c-primary);
  font-variant-numeric: tabular-nums;
}

.live-clock {
  font-variant-numeric: tabular-nums;
}
</style>
