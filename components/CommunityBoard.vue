<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { BLOG_API_BASE } from '../data/blog-api'

interface CommunityUser {
  id: number
  username: string
  role: string
}

interface Announcement {
  id: number
  title: string
  content: string
  pinned: boolean
  created_at: number
  updated_at: number
  user: CommunityUser
}

interface ThreadSummary {
  id: number
  title: string
  excerpt: string
  created_at: number
  updated_at: number
  reply_count: number
  user: CommunityUser
}

interface ThreadReply {
  id: number
  thread_id: number
  content: string
  status: string
  deleted: boolean
  created_at: number
  updated_at: number
  user: CommunityUser
}

interface ThreadDetail {
  id: number
  title: string
  content: string
  created_at: number
  updated_at: number
  reply_count: number
  user: CommunityUser
  replies: ThreadReply[]
}

interface Stats {
  threads: number
  replies: number
  announcements: number
}

class ApiClientError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

const apiBase = (BLOG_API_BASE || '').replace(/\/+$/, '')
const tokenKey = 'wusi-blog-session'
const route = useRoute()
const router = useRouter()

const token = ref('')
const me = ref<CommunityUser | null>(null)
const authMode = ref<'login' | 'register'>('login')
const formUsername = ref('')
const formPassword = ref('')
const authBusy = ref(false)
const authError = ref('')

const overviewLoading = ref(true)
const overviewError = ref('')
const pageError = ref('')
const announcements = ref<Announcement[]>([])
const threads = ref<ThreadSummary[]>([])
const stats = ref<Stats>({ threads: 0, replies: 0, announcements: 0 })

const threadTitle = ref('')
const threadContent = ref('')
const threadSubmitting = ref(false)
const threadError = ref('')

const threadDetail = ref<ThreadDetail | null>(null)
const threadLoading = ref(false)
const threadLoadError = ref('')
const replyText = ref('')
const replySubmitting = ref(false)
const replyError = ref('')
const deletingThread = ref(false)
const deletingReplyId = ref<number | null>(null)

const showAnnouncementForm = ref(false)
const announcementTitle = ref('')
const announcementContent = ref('')
const announcementPinned = ref(false)
const announcementBusy = ref(false)
const announcementError = ref('')
const deletingAnnouncementId = ref<number | null>(null)

let threadSeq = 0

const isAdmin = computed(() => me.value?.role === 'admin')

const selectedThreadId = computed<number | null>(() => {
  const raw = route.query.thread
  const value = Array.isArray(raw) ? raw[0] : raw
  if (typeof value === 'string' && /^\d+$/.test(value))
    return Number(value)
  return null
})

const canDeleteThread = computed(() => {
  return Boolean(
    me.value
    && threadDetail.value
    && (me.value.role === 'admin' || me.value.id === threadDetail.value.user.id),
  )
})

function initialOf(username: string) {
  return (username || '?').slice(0, 1).toUpperCase()
}

function avatarStyle(username: string) {
  let hash = 0
  for (const ch of username || '?')
    hash = (hash * 31 + (ch.codePointAt(0) || 0)) >>> 0
  const hue = hash % 360
  const hue2 = (hue + 38) % 360
  return {
    background: `linear-gradient(135deg, hsl(${hue} 72% 56%), hsl(${hue2} 64% 46%))`,
  }
}

function formatTime(timestamp: number) {
  return new Date(timestamp * 1000).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function canDeleteReply(reply: ThreadReply) {
  return Boolean(
    me.value
    && !reply.deleted
    && (me.value.role === 'admin' || me.value.id === reply.user.id),
  )
}

async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  if (!apiBase)
    throw new ApiClientError('社区服务地址尚未配置。', 0)
  const headers = new Headers(init.headers || {})
  if (init.body && !headers.has('Content-Type'))
    headers.set('Content-Type', 'application/json')
  if (token.value)
    headers.set('Authorization', `Bearer ${token.value}`)
  let response: Response
  try {
    response = await fetch(apiBase + path, { ...init, headers })
  }
  catch {
    throw new ApiClientError('无法连接社区服务，请检查网络后再试。', 0)
  }
  let data: Record<string, any> = {}
  try {
    data = await response.json()
  }
  catch {
    data = {}
  }
  if (!response.ok)
    throw new ApiClientError(data.error || `请求失败（${response.status}）`, response.status)
  return data as T
}

function clearSession() {
  token.value = ''
  me.value = null
  showAnnouncementForm.value = false
  announcementError.value = ''
  try {
    localStorage.removeItem(tokenKey)
  }
  catch {}
}

function actionErrorText(error: unknown, fallback: string) {
  if (error instanceof ApiClientError && error.status === 401) {
    clearSession()
    return '登录已过期，请重新登录。'
  }
  return error instanceof Error ? error.message : fallback
}

async function restoreSession() {
  let saved = ''
  try {
    saved = localStorage.getItem(tokenKey) || ''
  }
  catch {}
  if (!saved)
    return
  token.value = saved
  try {
    const data = await api<{ user: CommunityUser }>('/api/auth/me')
    me.value = data.user
  }
  catch (error) {
    if (error instanceof ApiClientError && (error.status === 401 || error.status === 403))
      clearSession()
  }
}

async function loadOverview(showSpinner = true) {
  if (showSpinner)
    overviewLoading.value = true
  overviewError.value = ''
  try {
    const data = await api<{ announcements: Announcement[]; threads: ThreadSummary[]; stats: Stats }>('/api/community')
    announcements.value = data.announcements
    threads.value = data.threads
    stats.value = data.stats
  }
  catch (error) {
    overviewError.value = error instanceof Error ? error.message : '社区内容加载失败，请稍后再试。'
  }
  finally {
    if (showSpinner)
      overviewLoading.value = false
  }
}

async function loadThread(id: number, showSpinner = true) {
  const seq = ++threadSeq
  if (showSpinner)
    threadLoading.value = true
  threadLoadError.value = ''
  try {
    const data = await api<{ thread: ThreadDetail }>(`/api/community/threads/${id}`)
    if (seq !== threadSeq)
      return
    threadDetail.value = data.thread
  }
  catch (error) {
    if (seq !== threadSeq)
      return
    threadDetail.value = null
    threadLoadError.value = error instanceof Error ? error.message : '帖子加载失败，请稍后再试。'
  }
  finally {
    if (seq === threadSeq && showSpinner)
      threadLoading.value = false
  }
}

function switchAuth(mode: 'login' | 'register') {
  authMode.value = mode
  authError.value = ''
}

async function submitAuth() {
  authError.value = ''
  const username = formUsername.value.trim()
  if (username.length < 2 || username.length > 24) {
    authError.value = '用户名需为 2–24 位中文、字母、数字、下划线或连字符。'
    return
  }
  if (formPassword.value.length < 8) {
    authError.value = '密码至少 8 位。'
    return
  }
  authBusy.value = true
  try {
    const data = await api<{ token: string; user: CommunityUser }>(
      authMode.value === 'login' ? '/api/auth/login' : '/api/auth/register',
      { method: 'POST', body: JSON.stringify({ username, password: formPassword.value }) },
    )
    token.value = data.token
    me.value = data.user
    try {
      localStorage.setItem(tokenKey, data.token)
    }
    catch {}
    formPassword.value = ''
    authError.value = ''
  }
  catch (error) {
    authError.value = error instanceof Error ? error.message : '操作失败，请稍后再试。'
  }
  finally {
    authBusy.value = false
  }
}

async function logout() {
  try {
    await api('/api/auth/logout', { method: 'POST' })
  }
  catch {}
  clearSession()
  replyError.value = ''
  threadError.value = ''
}

async function submitThread() {
  threadError.value = ''
  if (!me.value) {
    threadError.value = '请先登录后再发帖。'
    return
  }
  const title = threadTitle.value.trim()
  const content = threadContent.value.trim()
  if (title.length < 2 || title.length > 80) {
    threadError.value = '标题需为 2–80 个字符。'
    return
  }
  if (!content) {
    threadError.value = '帖子内容不能为空。'
    return
  }
  if (content.length > 5000) {
    threadError.value = '帖子内容最多 5000 个字符。'
    return
  }
  threadSubmitting.value = true
  try {
    const data = await api<{ thread: { id: number } }>('/api/community/threads', {
      method: 'POST',
      body: JSON.stringify({ title, content }),
    })
    threadTitle.value = ''
    threadContent.value = ''
    await loadOverview(false)
    await router.push({ path: route.path, query: { thread: String(data.thread.id) } })
    await nextTick()
    document.getElementById('discussions')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  catch (error) {
    threadError.value = actionErrorText(error, '发帖失败，请稍后再试。')
  }
  finally {
    threadSubmitting.value = false
  }
}

async function submitReply() {
  replyError.value = ''
  const id = selectedThreadId.value
  if (!me.value) {
    replyError.value = '请先登录后再回复。'
    return
  }
  if (!id)
    return
  const content = replyText.value.trim()
  if (!content) {
    replyError.value = '回复内容不能为空。'
    return
  }
  if (content.length > 2000) {
    replyError.value = '回复最多 2000 个字符。'
    return
  }
  replySubmitting.value = true
  try {
    await api(`/api/community/threads/${id}/replies`, {
      method: 'POST',
      body: JSON.stringify({ content }),
    })
    replyText.value = ''
    await Promise.all([loadThread(id, false), loadOverview(false)])
  }
  catch (error) {
    replyError.value = actionErrorText(error, '回复失败，请稍后再试。')
  }
  finally {
    replySubmitting.value = false
  }
}

async function deleteThread(threadId: number) {
  if (!window.confirm('确定删除这篇帖子吗？'))
    return
  deletingThread.value = true
  pageError.value = ''
  try {
    await api(`/api/community/threads/${threadId}`, { method: 'DELETE' })
    await loadOverview(false)
    await router.push({ path: route.path })
  }
  catch (error) {
    pageError.value = actionErrorText(error, '删除帖子失败，请稍后再试。')
  }
  finally {
    deletingThread.value = false
  }
}

async function deleteReply(reply: ThreadReply) {
  const threadId = selectedThreadId.value
  if (!threadId)
    return
  if (!window.confirm('确定删除这条回复吗？'))
    return
  deletingReplyId.value = reply.id
  replyError.value = ''
  try {
    await api(`/api/community/replies/${reply.id}`, { method: 'DELETE' })
    await Promise.all([loadThread(threadId, false), loadOverview(false)])
  }
  catch (error) {
    replyError.value = actionErrorText(error, '删除回复失败，请稍后再试。')
  }
  finally {
    deletingReplyId.value = null
  }
}

function openThread(id: number) {
  if (selectedThreadId.value === id)
    return
  router.push({ path: route.path, query: { thread: String(id) } })
}

function closeThread() {
  router.push({ path: route.path })
}

function toggleAnnouncementForm() {
  showAnnouncementForm.value = !showAnnouncementForm.value
  announcementError.value = ''
}

async function submitAnnouncement() {
  announcementError.value = ''
  if (!isAdmin.value) {
    announcementError.value = '只有管理员可以发布公告。'
    return
  }
  const title = announcementTitle.value.trim()
  const content = announcementContent.value.trim()
  if (title.length < 2 || title.length > 80) {
    announcementError.value = '公告标题需为 2–80 个字符。'
    return
  }
  if (!content) {
    announcementError.value = '公告内容不能为空。'
    return
  }
  if (content.length > 5000) {
    announcementError.value = '公告内容最多 5000 个字符。'
    return
  }
  announcementBusy.value = true
  try {
    await api('/api/community/announcements', {
      method: 'POST',
      body: JSON.stringify({
        title,
        content,
        pinned: announcementPinned.value,
      }),
    })
    announcementTitle.value = ''
    announcementContent.value = ''
    announcementPinned.value = false
    showAnnouncementForm.value = false
    await loadOverview(false)
  }
  catch (error) {
    announcementError.value = actionErrorText(error, '公告发布失败，请稍后再试。')
  }
  finally {
    announcementBusy.value = false
  }
}

async function deleteAnnouncement(announcement: Announcement) {
  if (!window.confirm('确定删除这条公告吗？'))
    return
  deletingAnnouncementId.value = announcement.id
  pageError.value = ''
  try {
    await api(`/api/community/announcements/${announcement.id}`, { method: 'DELETE' })
    await loadOverview(false)
  }
  catch (error) {
    pageError.value = actionErrorText(error, '删除公告失败，请稍后再试。')
  }
  finally {
    deletingAnnouncementId.value = null
  }
}

watch(selectedThreadId, (id) => {
  replyText.value = ''
  replyError.value = ''
  threadLoadError.value = ''
  if (id) {
    loadThread(id)
  }
  else {
    threadSeq++
    threadDetail.value = null
    threadLoading.value = false
  }
})

onMounted(async () => {
  await restoreSession()
  await loadOverview()
  if (selectedThreadId.value)
    await loadThread(selectedThreadId.value)
})
</script>

<template>
  <div class="cc-page">
    <header class="cc-hero">
      <div class="cc-hero-top">
        <p class="cc-eyebrow">
          WUSI321 COMMUNITY
        </p>
        <div v-if="me" class="cc-hero-user">
          <span class="cc-hero-avatar" :style="avatarStyle(me.username)" aria-hidden="true">
            {{ initialOf(me.username) }}
          </span>
          <span class="cc-hero-username">{{ me.username }}</span>
          <span v-if="me.role === 'admin'" class="cc-hero-badge">管理员</span>
          <button type="button" class="cc-hero-logout" @click="logout">
            退出
          </button>
        </div>
        <a v-else href="#compose" class="cc-hero-login">登录 / 注册 →</a>
      </div>

      <h1 class="cc-hero-title">
        社区<span class="cc-hero-dot">.</span>
      </h1>
      <p class="cc-hero-desc">
        发帖、讨论和技术交流都在这里。管理员公告会第一时间发布在下方。
      </p>

      <nav class="cc-jump" aria-label="社区分区">
        <a href="#announcements">管理员公告区</a>
        <a href="#compose">发帖区</a>
        <a href="#discussions">讨论区</a>
      </nav>

      <div class="cc-stats" aria-label="社区统计">
        <div class="cc-stat">
          <span class="cc-stat-label">帖子</span>
          <strong>{{ stats.threads }}</strong>
        </div>
        <div class="cc-stat">
          <span class="cc-stat-label">回复</span>
          <strong>{{ stats.replies }}</strong>
        </div>
        <div class="cc-stat">
          <span class="cc-stat-label">公告</span>
          <strong>{{ stats.announcements }}</strong>
        </div>
      </div>
    </header>

    <div v-if="overviewError" class="cc-banner cc-banner--error" role="alert">
      <span>{{ overviewError }}</span>
      <button type="button" class="cc-text-btn" @click="loadOverview()">
        重试
      </button>
    </div>

    <div v-if="pageError" class="cc-banner cc-banner--error" role="alert">
      <span>{{ pageError }}</span>
      <button type="button" class="cc-banner-close" aria-label="关闭提示" @click="pageError = ''">
        ×
      </button>
    </div>

    <YunCard w="full" p="5" class="cc-card">
      <section id="announcements" class="cc-section" aria-labelledby="cc-announcements-title">
        <header class="cc-section-head">
          <div>
            <p class="cc-kicker">
              NOTICE
            </p>
            <h2 id="cc-announcements-title" class="cc-title">
              管理员公告区
            </h2>
            <p class="cc-subtitle">
              站点动态和管理员说明。
            </p>
          </div>
          <button v-if="isAdmin" type="button" class="cc-btn" @click="toggleAnnouncementForm">
            {{ showAnnouncementForm ? '收起' : '发布公告' }}
          </button>
        </header>

        <form
          v-if="isAdmin && showAnnouncementForm"
          class="cc-form cc-announcement-form"
          @submit.prevent="submitAnnouncement"
        >
          <label class="cc-field">
            <span>公告标题</span>
            <input
              v-model="announcementTitle"
              type="text"
              maxlength="80"
              placeholder="例如：欢迎来到 WUSI321 社区"
              required
            >
          </label>
          <label class="cc-field">
            <span>公告内容</span>
            <textarea
              v-model="announcementContent"
              rows="4"
              maxlength="5000"
              placeholder="写下要告诉大家的事情…"
              required
            />
          </label>
          <div class="cc-form-foot">
            <label class="cc-check">
              <input v-model="announcementPinned" type="checkbox">
              <span>置顶</span>
            </label>
            <button type="submit" class="cc-btn cc-btn-primary" :disabled="announcementBusy">
              {{ announcementBusy ? '发布中…' : '发布公告' }}
            </button>
          </div>
          <p v-if="announcementError" class="cc-alert" role="alert">
            {{ announcementError }}
          </p>
        </form>

        <p v-if="overviewLoading" class="cc-state">
          公告加载中…
        </p>
        <p v-else-if="!overviewError && !announcements.length" class="cc-state">
          暂时没有公告。
        </p>
        <div v-else-if="!overviewError" class="cc-announcement-list">
          <article
            v-for="a in announcements"
            :key="a.id"
            class="cc-announcement"
            :class="{ 'is-pinned': a.pinned }"
          >
            <header class="cc-announcement-head">
              <span v-if="a.pinned" class="cc-pin">置顶</span>
              <h3 class="cc-announcement-title">
                {{ a.title }}
              </h3>
              <button
                v-if="isAdmin"
                type="button"
                class="cc-text-btn cc-text-btn--danger"
                :disabled="deletingAnnouncementId === a.id"
                @click="deleteAnnouncement(a)"
              >
                {{ deletingAnnouncementId === a.id ? '删除中…' : '删除' }}
              </button>
            </header>
            <p class="cc-announcement-text">
              {{ a.content }}
            </p>
            <footer class="cc-announcement-foot">
              <span>{{ a.user.username }}</span>
              <time :datetime="new Date(a.created_at * 1000).toISOString()">{{ formatTime(a.created_at) }}</time>
            </footer>
          </article>
        </div>
      </section>
    </YunCard>

    <YunCard w="full" p="5" class="cc-card">
      <section id="compose" class="cc-section" aria-labelledby="cc-compose-title">
        <header class="cc-section-head">
          <div>
            <p class="cc-kicker">
              NEW POST
            </p>
            <h2 id="cc-compose-title" class="cc-title">
              发帖区
            </h2>
            <p class="cc-subtitle">
              有想法、有问题，都可以开一个新帖。
            </p>
          </div>
          <span class="cc-section-mark" aria-hidden="true">✎</span>
        </header>

        <form v-if="me" class="cc-form" @submit.prevent="submitThread">
          <label class="cc-field">
            <span>标题</span>
            <input
              v-model="threadTitle"
              type="text"
              maxlength="80"
              placeholder="给帖子起一个标题（2–80 字）"
              required
            >
          </label>
          <label class="cc-field">
            <span>正文</span>
            <textarea
              v-model="threadContent"
              rows="6"
              maxlength="5000"
              placeholder="写下你的想法、问题或经验…"
              required
            />
          </label>
          <div class="cc-form-foot">
            <span class="cc-count">{{ threadContent.length }} / 5000</span>
            <button type="submit" class="cc-btn cc-btn-primary" :disabled="threadSubmitting">
              {{ threadSubmitting ? '发布中…' : '发布帖子' }}
            </button>
          </div>
          <p v-if="threadError" class="cc-alert" role="alert">
            {{ threadError }}
          </p>
        </form>

        <div v-else class="cc-auth-wrap">
          <p class="cc-gate-text">
            登录后即可发帖和回复。没有账号可以用用户名和密码直接注册。
          </p>
          <div class="cc-tabs" role="tablist" aria-label="登录或注册">
            <button
              type="button"
              role="tab"
              class="cc-tab"
              :class="{ active: authMode === 'login' }"
              :aria-selected="authMode === 'login'"
              @click="switchAuth('login')"
            >
              登录
            </button>
            <button
              type="button"
              role="tab"
              class="cc-tab"
              :class="{ active: authMode === 'register' }"
              :aria-selected="authMode === 'register'"
              @click="switchAuth('register')"
            >
              注册
            </button>
          </div>
          <form class="cc-auth-form" @submit.prevent="submitAuth">
            <label class="cc-field">
              <span>用户名</span>
              <input
                v-model="formUsername"
                type="text"
                autocomplete="username"
                maxlength="24"
                placeholder="2–24 位中文 / 字母 / 数字"
                required
              >
            </label>
            <label class="cc-field">
              <span>密码</span>
              <input
                v-model="formPassword"
                type="password"
                :autocomplete="authMode === 'login' ? 'current-password' : 'new-password'"
                minlength="8"
                maxlength="128"
                placeholder="至少 8 位"
                required
              >
            </label>
            <button type="submit" class="cc-btn cc-btn-primary" :disabled="authBusy">
              {{ authBusy ? '请稍候…' : (authMode === 'login' ? '登录' : '注册并登录') }}
            </button>
          </form>
          <p class="cc-note">
            {{ authMode === 'login'
              ? '还没有账号？切换到「注册」，只需要用户名和密码。'
              : '注册后即可发帖、回复；不需要邮箱。' }}
          </p>
          <p v-if="authError" class="cc-alert" role="alert">
            {{ authError }}
          </p>
        </div>
      </section>
    </YunCard>

    <YunCard w="full" p="5" class="cc-card">
      <section id="discussions" class="cc-section" aria-labelledby="cc-discussions-title">
        <header class="cc-section-head">
          <div>
            <p class="cc-kicker">
              DISCUSSIONS
            </p>
            <h2 id="cc-discussions-title" class="cc-title">
              讨论区
            </h2>
            <p class="cc-subtitle">
              看看大家最近在聊什么。
            </p>
          </div>
          <span class="cc-section-mark cc-section-mark--count">{{ stats.threads }} 帖</span>
        </header>

        <div v-if="selectedThreadId" class="cc-detail-wrap">
          <button type="button" class="cc-back" @click="closeThread">
            ← 返回讨论区
          </button>

          <p v-if="threadLoading" class="cc-state">
            帖子加载中…
          </p>
          <div v-else-if="threadLoadError" class="cc-state cc-state--error">
            <p>{{ threadLoadError }}</p>
            <div class="cc-state-actions">
              <button type="button" class="cc-text-btn" @click="loadThread(selectedThreadId)">
                重试
              </button>
              <button type="button" class="cc-text-btn" @click="closeThread">
                返回讨论区
              </button>
            </div>
          </div>

          <article v-else-if="threadDetail" class="cc-detail">
            <header class="cc-detail-head">
              <div>
                <h3 class="cc-detail-title">
                  {{ threadDetail.title }}
                </h3>
                <div class="cc-meta">
                  <span class="cc-avatar cc-avatar--small" :style="avatarStyle(threadDetail.user.username)" aria-hidden="true">
                    {{ initialOf(threadDetail.user.username) }}
                  </span>
                  <strong>{{ threadDetail.user.username }}</strong>
                  <span v-if="threadDetail.user.role === 'admin'" class="cc-badge">管理员</span>
                  <time :datetime="new Date(threadDetail.created_at * 1000).toISOString()">{{ formatTime(threadDetail.created_at) }}</time>
                </div>
              </div>
              <button
                v-if="canDeleteThread"
                type="button"
                class="cc-text-btn cc-text-btn--danger"
                :disabled="deletingThread"
                @click="deleteThread(threadDetail.id)"
              >
                {{ deletingThread ? '删除中…' : '删除帖子' }}
              </button>
            </header>

            <p class="cc-detail-content">
              {{ threadDetail.content }}
            </p>

            <div class="cc-divider" />

            <div class="cc-replies-head">
              <h4>讨论 <span class="cc-small-count">{{ threadDetail.reply_count }}</span></h4>
            </div>

            <div v-if="threadDetail.replies.length" class="cc-reply-list">
              <article
                v-for="reply in threadDetail.replies"
                :key="reply.id"
                class="cc-reply"
                :class="{ 'is-deleted': reply.deleted }"
              >
                <span class="cc-avatar" :style="avatarStyle(reply.user.username)" aria-hidden="true">
                  {{ initialOf(reply.user.username) }}
                </span>
                <div class="cc-reply-body">
                  <header class="cc-reply-meta">
                    <strong>{{ reply.user.username }}</strong>
                    <span v-if="reply.user.role === 'admin'" class="cc-badge">管理员</span>
                    <time :datetime="new Date(reply.created_at * 1000).toISOString()">{{ formatTime(reply.created_at) }}</time>
                  </header>
                  <p class="cc-reply-text">
                    {{ reply.deleted ? '该回复已删除' : reply.content }}
                  </p>
                  <div v-if="canDeleteReply(reply)" class="cc-reply-actions">
                    <button
                      type="button"
                      class="cc-text-btn cc-text-btn--danger"
                      :disabled="deletingReplyId === reply.id"
                      @click="deleteReply(reply)"
                    >
                      {{ deletingReplyId === reply.id ? '删除中…' : '删除' }}
                    </button>
                  </div>
                </div>
              </article>
            </div>
            <p v-else class="cc-state cc-state--left">
              还没有回复，来聊第一句吧。
            </p>

            <form v-if="me" class="cc-form cc-reply-form" @submit.prevent="submitReply">
              <label class="cc-field">
                <span>回复</span>
                <textarea
                  v-model="replyText"
                  rows="3"
                  maxlength="2000"
                  placeholder="写下你的回复…"
                  required
                />
              </label>
              <div class="cc-form-foot">
                <span class="cc-count">{{ replyText.length }} / 2000</span>
                <button type="submit" class="cc-btn cc-btn-primary" :disabled="replySubmitting">
                  {{ replySubmitting ? '发送中…' : '发表回复' }}
                </button>
              </div>
              <p v-if="replyError" class="cc-alert" role="alert">
                {{ replyError }}
              </p>
            </form>
            <p v-else class="cc-gate-text">
              登录后即可参与回复。<a href="#compose">去登录 / 注册 →</a>
            </p>
            <p v-if="!me && replyError" class="cc-alert" role="alert">
              {{ replyError }}
            </p>
          </article>
        </div>

        <template v-else>
          <p v-if="overviewLoading" class="cc-state">
            讨论加载中…
          </p>
          <div v-else-if="!overviewError && !threads.length" class="cc-empty">
            <span class="cc-empty-emoji" aria-hidden="true">💬</span>
            <p>还没有帖子，来发第一帖吧。</p>
            <a href="#compose" class="cc-text-link">去发帖 →</a>
          </div>
          <div v-else-if="!overviewError" class="cc-thread-list">
            <a
              v-for="t in threads"
              :key="t.id"
              class="cc-thread"
              :href="'/community?thread=' + t.id"
              @click.prevent="openThread(t.id)"
            >
              <span class="cc-avatar cc-avatar--thread" :style="avatarStyle(t.user.username)" aria-hidden="true">
                {{ initialOf(t.user.username) }}
              </span>
              <div class="cc-thread-body">
                <div class="cc-thread-top">
                  <h3 class="cc-thread-title">
                    {{ t.title }}
                  </h3>
                  <span class="cc-thread-replies">💬 {{ t.reply_count }}</span>
                </div>
                <p class="cc-thread-excerpt">
                  {{ t.excerpt }}
                </p>
                <div class="cc-thread-meta">
                  <strong>{{ t.user.username }}</strong>
                  <span v-if="t.user.role === 'admin'" class="cc-badge">管理员</span>
                  <time :datetime="new Date(t.updated_at * 1000).toISOString()">{{ formatTime(t.updated_at) }}</time>
                </div>
              </div>
            </a>
          </div>
        </template>
      </section>
    </YunCard>
  </div>
</template>

<style scoped>
.cc-page {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  width: 100%;
}

.cc-hero {
  position: relative;
  overflow: hidden;
  padding: 1.5rem 1.6rem 1.55rem;
  border-radius: 24px;
  color: #e2e8f0;
  background:
    radial-gradient(650px 280px at 96% -10%, rgb(96 165 250 / 38%), transparent 65%),
    radial-gradient(520px 260px at 0% 110%, rgb(168 85 247 / 34%), transparent 65%),
    linear-gradient(135deg, #0b1220 0%, #151d3c 55%, #1e1848 100%);
  box-shadow: 0 18px 45px rgb(15 23 42 / 22%);
}

.cc-hero::after {
  content: '';
  position: absolute;
  right: 1.4rem;
  bottom: -3rem;
  width: 9rem;
  height: 9rem;
  border: 1px solid rgb(255 255 255 / 16%);
  border-radius: 50%;
  box-shadow: 0 0 0 1.4rem rgb(255 255 255 / 3%), 0 0 0 2.8rem rgb(255 255 255 / 2%);
  pointer-events: none;
}

.cc-hero-top {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.cc-eyebrow {
  margin: 0;
  color: #a5b4fc;
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.18em;
}

.cc-hero-user {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  max-width: 100%;
  padding: 0.25rem 0.55rem 0.25rem 0.3rem;
  border: 1px solid rgb(255 255 255 / 18%);
  border-radius: 999px;
  background: rgb(15 23 42 / 35%);
  font-size: 0.74rem;
}

.cc-hero-avatar {
  display: grid;
  place-items: center;
  width: 1.75rem;
  height: 1.75rem;
  border-radius: 50%;
  color: #fff;
  font-size: 0.72rem;
  font-weight: 800;
}

.cc-hero-username {
  max-width: 10rem;
  overflow: hidden;
  color: #f8fafc;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cc-hero-badge {
  padding: 0.05rem 0.35rem;
  border-radius: 999px;
  color: #ddd6fe;
  background: rgb(139 92 246 / 35%);
  font-size: 0.58rem;
  font-weight: 700;
}

.cc-hero-logout,
.cc-hero-login {
  border: 0;
  background: none;
  color: #cbd5e1;
  font-size: 0.72rem;
  text-decoration: none;
  cursor: pointer;
}

.cc-hero-logout {
  padding: 0 0.2rem;
}

.cc-hero-logout:hover,
.cc-hero-login:hover {
  color: #fff;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.cc-hero-title {
  position: relative;
  z-index: 1;
  margin: 0.55rem 0 0;
  color: #fff;
  font-family: var(--va-font-serif, Georgia, serif);
  font-size: clamp(2.3rem, 5vw, 3.4rem);
  font-weight: 800;
  line-height: 1.1;
}

.cc-hero-dot {
  color: #a78bfa;
}

.cc-hero-desc {
  position: relative;
  z-index: 1;
  max-width: 36rem;
  margin: 0.6rem 0 0;
  color: #cbd5e1;
  font-size: 0.86rem;
  line-height: 1.7;
}

.cc-jump {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.95rem;
}

.cc-jump a {
  padding: 0.35rem 0.7rem;
  border: 1px solid rgb(255 255 255 / 15%);
  border-radius: 999px;
  color: #e2e8f0;
  background: rgb(255 255 255 / 6%);
  font-size: 0.72rem;
  text-decoration: none;
  transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
}

.cc-jump a:hover {
  border-color: rgb(165 180 252 / 70%);
  color: #fff;
  background: rgb(99 102 241 / 30%);
}

.cc-stats {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem;
  margin-top: 1.25rem;
}

.cc-stat {
  display: flex;
  flex: 0 0 auto;
  flex-direction: column-reverse;
  min-width: 4.2rem;
  padding: 0.55rem 0.85rem;
  border: 1px solid rgb(255 255 255 / 13%);
  border-radius: 14px;
  background: rgb(255 255 255 / 6%);
}

.cc-stat strong {
  color: #fff;
  font-family: var(--va-font-serif, Georgia, serif);
  font-size: 1.35rem;
  line-height: 1.15;
}

.cc-stat-label {
  color: #a5b4fc;
  font-size: 0.64rem;
  letter-spacing: 0.08em;
}

.cc-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.6rem 0.85rem;
  border-radius: 12px;
  font-size: 0.78rem;
}

.cc-banner--error {
  color: #b91c1c;
  background: rgb(239 68 68 / 10%);
}

:global(.dark) .cc-banner--error {
  color: #fca5a5;
}

.cc-banner-close {
  flex: 0 0 auto;
  padding: 0 0.2rem;
  border: 0;
  background: none;
  color: inherit;
  font-size: 1rem;
  line-height: 1;
  cursor: pointer;
}

.cc-card {
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 16%));
  border-radius: 20px;
  overflow: hidden;
}

.cc-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  width: 100%;
  scroll-margin-top: 5rem;
}

.cc-section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
}

.cc-kicker {
  margin: 0 0 0.2rem;
  color: var(--va-c-primary, #2563eb);
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.18em;
}

.cc-title {
  margin: 0;
  color: var(--va-c-text, inherit);
  font-family: var(--va-font-serif, Georgia, serif);
  font-size: 1.65rem;
  font-weight: 800;
  line-height: 1.2;
}

.cc-subtitle {
  margin: 0.35rem 0 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.78rem;
  line-height: 1.6;
}

.cc-section-mark {
  display: grid;
  place-items: center;
  width: 2.5rem;
  height: 2.5rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 16%));
  border-radius: 12px;
  color: var(--va-c-primary, #2563eb);
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
  font-size: 1.1rem;
}

.cc-section-mark--count {
  width: auto;
  height: auto;
  padding: 0.35rem 0.7rem;
  border-radius: 999px;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.7rem;
  white-space: nowrap;
}

.cc-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.55rem 0.9rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 10px;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-size: 0.78rem;
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, opacity 0.2s ease;
}

.cc-btn-primary {
  border-color: transparent;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  box-shadow: 0 6px 16px rgb(79 70 229 / 22%);
}

.cc-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 10px 22px rgb(79 70 229 / 26%);
}

.cc-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.cc-text-btn {
  padding: 0;
  border: 0;
  background: none;
  color: var(--va-c-primary, #2563eb);
  font-size: 0.72rem;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.cc-text-btn--danger {
  color: #dc2626;
}

.cc-text-btn:disabled {
  opacity: 0.5;
  cursor: default;
}

.cc-text-link {
  color: var(--va-c-primary, #2563eb);
  font-size: 0.76rem;
  text-decoration: none;
}

.cc-text-link:hover {
  text-decoration: underline;
  text-underline-offset: 2px;
}

.cc-state {
  margin: 0;
  padding: 1rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.8rem;
  text-align: center;
}

.cc-state--left {
  text-align: left;
}

.cc-state--error {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.4rem;
}

.cc-state--error p {
  margin: 0;
}

.cc-state-actions {
  display: flex;
  gap: 0.75rem;
}

.cc-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.4rem;
  padding: 1.5rem 1rem;
  border: 1px dashed var(--va-c-divider, rgb(127 127 127 / 22%));
  border-radius: 14px;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.8rem;
  text-align: center;
}

.cc-empty p {
  margin: 0;
}

.cc-empty-emoji {
  font-size: 1.4rem;
}

.cc-form {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.cc-field {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  min-width: 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.72rem;
}

.cc-field input,
.cc-field textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 0.62rem 0.75rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 10px;
  outline: none;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-family: inherit;
  font-size: 0.84rem;
  line-height: 1.6;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.cc-field textarea {
  min-height: 5rem;
  resize: vertical;
}

.cc-field input:focus,
.cc-field textarea:focus {
  border-color: var(--va-c-primary, #2563eb);
  box-shadow: 0 0 0 3px rgb(37 99 235 / 15%);
}

.cc-form-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.6rem;
}

.cc-count {
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.66rem;
}

.cc-check {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.72rem;
  cursor: pointer;
}

.cc-check input {
  accent-color: #6366f1;
}

.cc-alert {
  margin: 0;
  padding: 0.55rem 0.75rem;
  border-radius: 10px;
  color: #dc2626;
  background: rgb(239 68 68 / 10%);
  font-size: 0.76rem;
}

:global(.dark) .cc-alert {
  color: #fca5a5;
}

.cc-announcement-form {
  padding: 0.9rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 14px;
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
}

.cc-announcement-list {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}

.cc-announcement {
  padding: 0.9rem 1rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 14px;
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
}

.cc-announcement.is-pinned {
  border-color: rgb(99 102 241 / 34%);
  background:
    linear-gradient(135deg, rgb(37 99 235 / 8%), rgb(124 58 237 / 8%)),
    var(--va-c-bg-soft, rgb(127 127 127 / 8%));
}

.cc-announcement-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.cc-pin {
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  font-size: 0.6rem;
  font-weight: 700;
}

.cc-announcement-title {
  flex: 1;
  min-width: 0;
  margin: 0;
  color: var(--va-c-text, inherit);
  font-size: 0.96rem;
  font-weight: 700;
  line-height: 1.5;
}

.cc-announcement-text {
  margin: 0.45rem 0;
  color: var(--va-c-text, inherit);
  font-size: 0.84rem;
  line-height: 1.75;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.cc-announcement-foot {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.4rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.66rem;
}

.cc-auth-wrap {
  padding: 0.95rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 14px;
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
}

.cc-gate-text {
  margin: 0 0 0.8rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.78rem;
  line-height: 1.65;
}

.cc-gate-text a {
  color: var(--va-c-primary, #2563eb);
  text-decoration: none;
}

.cc-gate-text a:hover {
  text-decoration: underline;
  text-underline-offset: 2px;
}

.cc-tabs {
  display: inline-flex;
  gap: 0.2rem;
  margin-bottom: 0.8rem;
  padding: 0.2rem;
  border-radius: 999px;
  background: var(--va-c-bg-mute, rgb(127 127 127 / 12%));
}

.cc-tab {
  padding: 0.35rem 0.9rem;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.76rem;
  cursor: pointer;
  transition: color 0.2s ease, background-color 0.2s ease;
}

.cc-tab.active {
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
}

.cc-auth-form {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) auto;
  gap: 0.6rem;
  align-items: end;
}

.cc-note {
  margin: 0.65rem 0 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.7rem;
}

.cc-thread-list {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.cc-thread {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 14px;
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
  color: inherit;
  text-decoration: none;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.cc-thread:hover {
  border-color: rgb(99 102 241 / 45%);
  transform: translateY(-1px);
  box-shadow: 0 10px 24px rgb(15 23 42 / 8%);
}

.cc-thread:focus-visible {
  outline: 2px solid var(--va-c-primary, #2563eb);
  outline-offset: 2px;
}

.cc-avatar {
  display: grid;
  flex: 0 0 2.2rem;
  place-items: center;
  width: 2.2rem;
  height: 2.2rem;
  border-radius: 50%;
  color: #fff;
  font-size: 0.82rem;
  font-weight: 800;
  box-shadow: 0 2px 8px rgb(15 23 42 / 12%);
  user-select: none;
}

.cc-avatar--thread {
  flex-basis: 2.35rem;
  width: 2.35rem;
  height: 2.35rem;
  font-size: 0.86rem;
}

.cc-avatar--small {
  flex-basis: 1.8rem;
  width: 1.8rem;
  height: 1.8rem;
  font-size: 0.72rem;
}

.cc-thread-body {
  flex: 1;
  min-width: 0;
}

.cc-thread-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.7rem;
}

.cc-thread-title {
  margin: 0;
  color: var(--va-c-text, inherit);
  font-size: 0.94rem;
  font-weight: 700;
  line-height: 1.45;
}

.cc-thread-replies {
  flex: 0 0 auto;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.68rem;
  white-space: nowrap;
}

.cc-thread-excerpt {
  display: -webkit-box;
  margin: 0.3rem 0;
  overflow: hidden;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.8rem;
  line-height: 1.6;
  overflow-wrap: anywhere;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.cc-thread-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.67rem;
}

.cc-thread-meta strong {
  color: var(--va-c-text, inherit);
  font-weight: 600;
}

.cc-thread-meta time {
  margin-left: auto;
}

.cc-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.05rem 0.4rem;
  border-radius: 999px;
  color: #6d28d9;
  background: rgb(124 58 237 / 12%);
  font-size: 0.6rem;
  font-weight: 700;
  line-height: 1.5;
}

:global(.dark) .cc-badge {
  color: #c4b5fd;
}

.cc-detail-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.cc-back {
  align-self: flex-start;
  padding: 0;
  border: 0;
  background: none;
  color: var(--va-c-primary, #2563eb);
  font-size: 0.74rem;
  cursor: pointer;
}

.cc-back:hover {
  text-decoration: underline;
  text-underline-offset: 2px;
}

.cc-detail-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.cc-detail-title {
  margin: 0 0 0.5rem;
  color: var(--va-c-text, inherit);
  font-family: var(--va-font-serif, Georgia, serif);
  font-size: 1.45rem;
  font-weight: 800;
  line-height: 1.45;
}

.cc-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.7rem;
}

.cc-meta strong {
  color: var(--va-c-text, inherit);
  font-weight: 600;
}

.cc-meta time {
  margin-left: 0.2rem;
}

.cc-detail-content {
  margin: 0.95rem 0 0;
  color: var(--va-c-text, inherit);
  font-size: 0.9rem;
  line-height: 1.85;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.cc-divider {
  height: 1px;
  margin: 1.1rem 0;
  background: var(--va-c-divider, rgb(127 127 127 / 18%));
}

.cc-replies-head {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.7rem;
}

.cc-replies-head h4 {
  margin: 0;
  color: var(--va-c-text, inherit);
  font-size: 1rem;
  font-weight: 700;
}

.cc-small-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.5rem;
  height: 1.5rem;
  margin-left: 0.15rem;
  padding: 0 0.4rem;
  border-radius: 999px;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  font-size: 0.66rem;
  font-weight: 700;
}

.cc-reply-list {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  margin-bottom: 0.85rem;
}

.cc-reply {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  padding: 0.75rem 0.8rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 12px;
  background: var(--va-c-bg-soft, rgb(127 127 127 / 8%));
}

.cc-reply-body {
  flex: 1;
  min-width: 0;
}

.cc-reply-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.68rem;
}

.cc-reply-meta strong {
  color: var(--va-c-text, inherit);
  font-weight: 600;
}

.cc-reply-meta time {
  margin-left: auto;
}

.cc-reply-text {
  margin: 0.35rem 0 0;
  color: var(--va-c-text, inherit);
  font-size: 0.83rem;
  line-height: 1.7;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.cc-reply.is-deleted .cc-reply-text {
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-style: italic;
}

.cc-reply-actions {
  margin-top: 0.3rem;
}

.cc-reply-form {
  margin-top: 0.8rem;
  padding-top: 0.85rem;
  border-top: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
}

@media (max-width: 640px) {
  .cc-hero {
    padding: 1.15rem 1rem 1.2rem;
    border-radius: 18px;
  }

  .cc-hero::after {
    display: none;
  }

  .cc-hero-title {
    font-size: 2.25rem;
  }

  .cc-title {
    font-size: 1.45rem;
  }

  .cc-auth-form {
    grid-template-columns: 1fr;
  }

  .cc-auth-form .cc-btn {
    width: 100%;
  }

  .cc-thread {
    padding: 0.75rem;
  }

  .cc-thread-meta time,
  .cc-reply-meta time {
    margin-left: 0;
    width: 100%;
  }

  .cc-reply {
    padding: 0.65rem;
  }

  .cc-avatar--thread {
    flex-basis: 2rem;
    width: 2rem;
    height: 2rem;
    font-size: 0.78rem;
  }

  .cc-detail-title {
    font-size: 1.2rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .cc-btn,
  .cc-jump a,
  .cc-tab,
  .cc-field input,
  .cc-field textarea,
  .cc-thread {
    transition: none;
  }
}
</style>
