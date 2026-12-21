<template>
  <YunLayoutWrapper>
    <YunLayoutLeft />
    <main class="community-main">
      <CommunityBoard />
    </main>
  </YunLayoutWrapper>
  <YunFooter />
</template>

<style scoped>
.community-main {
  flex: 1 1 0%;
  width: 100%;
  min-width: 0;
  max-width: 60rem;
}
</style>
