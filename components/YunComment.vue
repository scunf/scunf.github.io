<script setup lang="ts">
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { BLOG_API_BASE } from '../data/blog-api'

interface CommentUser {
  id: number
  username: string
  role: string
}

interface CommentItem {
  id: number
  parent_id: number | null
  content: string
  status: string
  deleted: boolean
  created_at: number
  updated_at: number
  user: CommentUser
}

interface CommentNode extends CommentItem {
  replies: CommentNode[]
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

const mounted = ref(false)
const loading = ref(true)
const loadError = ref('')
const actionError = ref('')
const comments = ref<CommentItem[]>([])
const commentCount = ref(0)
const me = ref<CommentUser | null>(null)
const token = ref('')
const authMode = ref<'login' | 'register'>('login')
const authBusy = ref(false)
const formUsername = ref('')
const formPassword = ref('')
const commentText = ref('')
const submitting = ref(false)
const replyTo = ref<CommentNode | null>(null)
const deletingId = ref<number | null>(null)
const textareaRef = ref<HTMLTextAreaElement | null>(null)

const pagePath = computed(() => {
  const path = route.path || '/'
  const normalized = path.replace(/\/+$/, '')
  return normalized || '/'
})

const commentTree = computed<CommentNode[]>(() => {
  const map = new Map<number, CommentNode>()
  for (const item of comments.value)
    map.set(item.id, { ...item, replies: [] })
  const roots: CommentNode[] = []
  for (const node of map.values()) {
    if (node.parent_id && map.has(node.parent_id))
      map.get(node.parent_id)!.replies.push(node)
    else
      roots.push(node)
  }
  const sortNodes = (nodes: CommentNode[]) => {
    nodes.sort((a, b) => a.created_at - b.created_at || a.id - b.id)
    for (const node of nodes)
      sortNodes(node.replies)
  }
  sortNodes(roots)
  return roots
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

async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  if (!apiBase)
    throw new ApiClientError('评论服务地址尚未配置。', 0)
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
    throw new ApiClientError('无法连接评论服务，请检查网络后再试。', 0)
  }
  let data: { error?: string; user?: CommentUser; token?: string; comments?: CommentItem[]; count?: number } = {}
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
  try {
    localStorage.removeItem(tokenKey)
  }
  catch {}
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
    const data = await api<{ user: CommentUser }>('/api/auth/me')
    me.value = data.user
  }
  catch (error) {
    if (error instanceof ApiClientError && (error.status === 401 || error.status === 403))
      clearSession()
  }
}

async function refreshComments(showSpinner = true) {
  if (showSpinner)
    loading.value = true
  try {
    const data = await api<{ comments: CommentItem[]; count: number }>(
      `/api/comments?path=${encodeURIComponent(pagePath.value)}`,
    )
    comments.value = data.comments
    commentCount.value = data.count
    loadError.value = ''
  }
  catch (error) {
    loadError.value = error instanceof Error ? error.message : '评论加载失败，请稍后再试。'
  }
  finally {
    if (showSpinner)
      loading.value = false
  }
}

function switchAuth(mode: 'login' | 'register') {
  authMode.value = mode
  actionError.value = ''
}

async function submitAuth() {
  actionError.value = ''
  const username = formUsername.value.trim()
  if (username.length < 2 || username.length > 24) {
    actionError.value = '用户名需为 2–24 位中文、字母、数字、下划线或连字符。'
    return
  }
  if (formPassword.value.length < 8) {
    actionError.value = '密码至少 8 位。'
    return
  }
  authBusy.value = true
  try {
    const data = await api<{ token: string; user: CommentUser }>(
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
    actionError.value = ''
  }
  catch (error) {
    actionError.value = error instanceof Error ? error.message : '操作失败，请稍后再试。'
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
  replyTo.value = null
  commentText.value = ''
  actionError.value = ''
}

async function submitComment() {
  if (!me.value)
    return
  const content = commentText.value.trim()
  if (!content) {
    actionError.value = '评论内容不能为空。'
    return
  }
  if (content.length > 2000) {
    actionError.value = '评论最多 2000 个字符。'
    return
  }
  submitting.value = true
  actionError.value = ''
  try {
    await api('/api/comments', {
      method: 'POST',
      body: JSON.stringify({
        path: pagePath.value,
        content,
        parent_id: replyTo.value?.id ?? null,
      }),
    })
    commentText.value = ''
    replyTo.value = null
    await refreshComments(false)
  }
  catch (error) {
    if (error instanceof ApiClientError && error.status === 401) {
      clearSession()
      actionError.value = '登录已过期，请重新登录。'
    }
    else {
      actionError.value = error instanceof Error ? error.message : '评论发布失败，请稍后再试。'
    }
  }
  finally {
    submitting.value = false
  }
}

async function deleteComment(comment: CommentNode) {
  if (!window.confirm('确定删除这条评论吗？'))
    return
  deletingId.value = comment.id
  actionError.value = ''
  try {
    await api(`/api/comments/${comment.id}`, { method: 'DELETE' })
    if (replyTo.value?.id === comment.id)
      replyTo.value = null
    await refreshComments(false)
  }
  catch (error) {
    if (error instanceof ApiClientError && error.status === 401) {
      clearSession()
      actionError.value = '登录已过期，请重新登录。'
    }
    else {
      actionError.value = error instanceof Error ? error.message : '删除失败，请稍后再试。'
    }
  }
  finally {
    deletingId.value = null
  }
}

function startReply(comment: CommentNode) {
  replyTo.value = comment
  nextTick(() => textareaRef.value?.focus())
}

watch(pagePath, () => {
  commentText.value = ''
  replyTo.value = null
  actionError.value = ''
  refreshComments()
})

onMounted(async () => {
  mounted.value = true
  await restoreSession()
  await refreshComments()
})
</script>

<template>
  <YunCard
    v-if="mounted"
    w="full"
    p="4"
    class="comment yun-comment wc-card sm:p-6 lg:px-12 xl:px-16"
  >
    <section class="wc-comments" aria-label="评论区">
      <header class="wc-header">
        <div>
          <p class="wc-eyebrow">
            DISCUSSION
          </p>
          <h2 class="wc-title">
            评论
            <span class="wc-count">{{ commentCount }}</span>
          </h2>
          <p class="wc-lead">
            登录后参与讨论。评论只保存在本站自己的服务器上。
          </p>
        </div>
        <div v-if="me" class="wc-me">
          <span class="wc-me-avatar" :style="avatarStyle(me.username)" aria-hidden="true">
            {{ initialOf(me.username) }}
          </span>
          <span class="wc-me-name">
            {{ me.username }}
            <span v-if="me.role === 'admin'" class="wc-admin">管理员</span>
          </span>
          <button type="button" class="wc-textbtn" @click="logout">
            退出
          </button>
        </div>
      </header>

      <div v-if="!me" class="wc-auth">
        <div class="wc-tabs" role="tablist" aria-label="登录或注册">
          <button
            type="button"
            role="tab"
            class="wc-tab"
            :class="{ active: authMode === 'login' }"
            :aria-selected="authMode === 'login'"
            @click="switchAuth('login')"
          >
            登录
          </button>
          <button
            type="button"
            role="tab"
            class="wc-tab"
            :class="{ active: authMode === 'register' }"
            :aria-selected="authMode === 'register'"
            @click="switchAuth('register')"
          >
            注册
          </button>
        </div>

        <form class="wc-auth-form" @submit.prevent="submitAuth">
          <label class="wc-field">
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
          <label class="wc-field">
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
          <button type="submit" class="wc-btn wc-btn-primary" :disabled="authBusy">
            {{ authBusy ? '请稍候…' : (authMode === 'login' ? '登录' : '注册并登录') }}
          </button>
        </form>

        <p class="wc-note">
          {{ authMode === 'login'
            ? '还没有账号？切换到「注册」，只需要用户名和密码。'
            : '注册后即可评论；不需要邮箱，请使用 8 位以上密码。' }}
        </p>
      </div>

      <div v-else class="wc-compose">
        <div v-if="replyTo" class="wc-reply-bar">
          <span>回复 <strong>@{{ replyTo.user.username }}</strong></span>
          <button type="button" class="wc-textbtn" @click="replyTo = null">
            取消
          </button>
        </div>
        <textarea
          ref="textareaRef"
          v-model="commentText"
          class="wc-textarea"
          rows="4"
          maxlength="2000"
          placeholder="写下你的想法…"
          aria-label="评论内容"
        />
        <div class="wc-compose-foot">
          <span class="wc-char-count">{{ commentText.length }} / 2000</span>
          <button
            type="button"
            class="wc-btn wc-btn-primary"
            :disabled="submitting || !commentText.trim()"
            @click="submitComment"
          >
            {{ submitting ? '发布中…' : '发布评论' }}
          </button>
        </div>
      </div>

      <p v-if="actionError" class="wc-alert" role="alert">
        {{ actionError }}
      </p>

      <div class="wc-list" aria-live="polite">
        <p v-if="loading" class="wc-state">
          评论加载中…
        </p>
        <div v-else-if="loadError" class="wc-state wc-state--error">
          <p>{{ loadError }}</p>
          <button type="button" class="wc-textbtn" @click="refreshComments()">
            重新加载
          </button>
        </div>
        <p v-else-if="!commentTree.length" class="wc-state">
          还没有评论，来写下第一条吧。
        </p>
        <div v-else class="wc-thread">
          <BlogCommentNode
            v-for="node in commentTree"
            :key="node.id"
            :comment="node"
            :current-user="me"
            :deleting-id="deletingId"
            :depth="0"
            @reply="startReply"
            @delete="deleteComment"
          />
        </div>
      </div>

      <p class="wc-footnote">
        评论仅代表个人观点，请友善交流。登录状态仅保存在本机浏览器。
      </p>
    </section>
  </YunCard>
</template>

<style scoped>
.wc-card {
  margin-top: 0.25rem;
}

.wc-comments {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.wc-header {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.wc-eyebrow {
  margin: 0 0 0.25rem;
  color: var(--va-c-primary, #2563eb);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.18em;
}

.wc-title {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  margin: 0;
  color: var(--va-c-text, inherit);
  font-family: var(--va-font-serif, serif);
  font-size: 1.7rem;
  font-weight: 800;
  line-height: 1.2;
}

.wc-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.8rem;
  height: 1.8rem;
  padding: 0 0.45rem;
  border-radius: 999px;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  font-family: var(--va-font-sans, sans-serif);
  font-size: 0.78rem;
  font-weight: 700;
}

.wc-lead {
  margin: 0.4rem 0 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.82rem;
  line-height: 1.6;
}

.wc-me {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  max-width: 100%;
  padding: 0.35rem 0.7rem 0.35rem 0.4rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 999px;
  background: var(--va-c-bg-soft, #f7f7f8);
  font-size: 0.78rem;
}

.wc-me-avatar {
  display: grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  color: #fff;
  font-size: 0.8rem;
  font-weight: 800;
}

.wc-me-name {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
  color: var(--va-c-text, inherit);
  font-weight: 600;
}

.wc-admin {
  padding: 0.05rem 0.4rem;
  border-radius: 999px;
  color: #6d28d9;
  background: rgb(124 58 237 / 12%);
  font-size: 0.62rem;
  font-weight: 700;
}

:global(.dark) .wc-admin {
  color: #c4b5fd;
}

.wc-auth {
  padding: 1rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 16px;
  background: var(--va-c-bg-soft, #f7f7f8);
}

.wc-tabs {
  display: inline-flex;
  gap: 0.2rem;
  margin-bottom: 0.85rem;
  padding: 0.2rem;
  border-radius: 999px;
  background: var(--va-c-bg-mute, #f1f1f1);
}

.wc-tab {
  padding: 0.35rem 0.9rem;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.78rem;
  cursor: pointer;
  transition: color 0.2s ease, background-color 0.2s ease;
}

.wc-tab.active {
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
}

.wc-auth-form {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) auto;
  gap: 0.6rem;
  align-items: end;
}

.wc-field {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.72rem;
}

.wc-field input {
  width: 100%;
  box-sizing: border-box;
  padding: 0.6rem 0.75rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 10px;
  outline: none;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-size: 0.82rem;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.wc-field input:focus {
  border-color: var(--va-c-primary, #2563eb);
  box-shadow: 0 0 0 3px rgb(37 99 235 / 15%);
}

.wc-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.6rem 0.95rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 10px;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-size: 0.8rem;
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease, opacity 0.2s ease;
}

.wc-btn-primary {
  border-color: transparent;
  color: #fff;
  background: linear-gradient(120deg, #2563eb, #7c3aed);
  box-shadow: 0 6px 16px rgb(79 70 229 / 22%);
}

.wc-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 10px 22px rgb(79 70 229 / 28%);
}

.wc-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.wc-textbtn {
  padding: 0;
  border: 0;
  background: none;
  color: var(--va-c-primary, #2563eb);
  font-size: 0.75rem;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.wc-note {
  margin: 0.75rem 0 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.72rem;
}

.wc-compose {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.wc-reply-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.35rem 0.65rem;
  border-radius: 999px;
  background: rgb(37 99 235 / 8%);
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.74rem;
}

.wc-textarea {
  width: 100%;
  box-sizing: border-box;
  min-height: 6.5rem;
  padding: 0.8rem 0.9rem;
  border: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
  border-radius: 12px;
  outline: none;
  background: var(--va-c-bg, #fff);
  color: var(--va-c-text, inherit);
  font-family: inherit;
  font-size: 0.86rem;
  line-height: 1.6;
  resize: vertical;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.wc-textarea:focus {
  border-color: var(--va-c-primary, #2563eb);
  box-shadow: 0 0 0 3px rgb(37 99 235 / 15%);
}

.wc-compose-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
}

.wc-char-count {
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.7rem;
}

.wc-alert {
  margin: 0;
  padding: 0.55rem 0.75rem;
  border-radius: 10px;
  color: #dc2626;
  background: rgb(239 68 68 / 10%);
  font-size: 0.78rem;
}

.wc-list {
  min-height: 2rem;
}

.wc-thread {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

.wc-state {
  margin: 0;
  padding: 1rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.82rem;
  text-align: center;
}

.wc-state--error {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.35rem;
}

.wc-state--error p {
  margin: 0;
}

.wc-footnote {
  margin: 0;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.68rem;
  text-align: center;
}

@media (max-width: 640px) {
  .wc-title {
    font-size: 1.45rem;
  }

  .wc-auth-form {
    grid-template-columns: 1fr;
  }

  .wc-auth-form .wc-btn {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  .wc-tab,
  .wc-btn,
  .wc-field input,
  .wc-textarea {
    transition: none;
  }
}
</style>
