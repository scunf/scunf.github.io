<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import ThemeHomeLayout from 'valaxy-theme-yun/layouts/home.vue'

const route = useRoute()
const isPage = computed(() => route.path.startsWith('/page'))
</script>

<template>
  <ThemeHomeLayout>
    <RouterView />
    <YunHomeShowcase v-if="!isPage" />
  </ThemeHomeLayout>
</template>
