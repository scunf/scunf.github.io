<script setup lang="ts">
import { computed } from 'vue'

interface CommentUser {
  id: number
  username: string
  role: string
}

interface CommentNode {
  id: number
  parent_id: number | null
  content: string
  status: string
  deleted: boolean
  created_at: number
  updated_at: number
  user: CommentUser
  replies: CommentNode[]
}

defineOptions({ name: 'BlogCommentNode' })

const props = withDefaults(defineProps<{
  comment: CommentNode
  currentUser: CommentUser | null
  deletingId?: number | null
  depth?: number
}>(), {
  deletingId: null,
  depth: 0,
})

const emit = defineEmits<{
  (e: 'reply', comment: CommentNode): void
  (e: 'delete', comment: CommentNode): void
}>()

const canDelete = computed(() => {
  return Boolean(
    props.currentUser
    && !props.comment.deleted
    && (props.currentUser.role === 'admin' || props.currentUser.id === props.comment.user.id),
  )
})

const isAdmin = computed(() => props.comment.user.role === 'admin')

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
</script>

<template>
  <article class="wc-item" :class="{ 'wc-item--reply': depth > 0, 'wc-item--deleted': comment.deleted }">
    <div class="wc-avatar" :style="avatarStyle(comment.user.username)" aria-hidden="true">
      {{ initialOf(comment.user.username) }}
    </div>
    <div class="wc-body">
      <header class="wc-meta">
        <strong class="wc-author">{{ comment.user.username }}</strong>
        <span v-if="isAdmin" class="wc-badge wc-badge--admin">管理员</span>
        <time class="wc-time" :datetime="new Date(comment.created_at * 1000).toISOString()">
          {{ formatTime(comment.created_at) }}
        </time>
      </header>

      <p class="wc-text">{{ comment.deleted ? '该评论已删除' : comment.content }}</p>

      <div v-if="currentUser" class="wc-actions">
        <button
          v-if="!comment.deleted && depth === 0"
          type="button"
          class="wc-action"
          @click="emit('reply', comment)"
        >
          回复
        </button>
        <button
          v-if="canDelete"
          type="button"
          class="wc-action wc-action--danger"
          :disabled="deletingId === comment.id"
          @click="emit('delete', comment)"
        >
          {{ deletingId === comment.id ? '删除中…' : '删除' }}
        </button>
      </div>

      <div v-if="comment.replies.length" class="wc-replies">
        <BlogCommentNode
          v-for="reply in comment.replies"
          :key="reply.id"
          :comment="reply"
          :current-user="currentUser"
          :deleting-id="deletingId"
          :depth="depth + 1"
          @reply="emit('reply', $event)"
          @delete="emit('delete', $event)"
        />
      </div>
    </div>
  </article>
</template>

<style scoped>
.wc-item {
  display: flex;
  gap: 0.65rem;
  padding-top: 0.85rem;
  border-top: 1px solid var(--va-c-divider, rgb(127 127 127 / 18%));
}

.wc-item:first-child {
  padding-top: 0;
  border-top: none;
}

.wc-item--reply {
  margin-top: 0.6rem;
  padding-top: 0.6rem;
}

.wc-avatar {
  display: grid;
  place-items: center;
  flex: 0 0 2.2rem;
  width: 2.2rem;
  height: 2.2rem;
  border-radius: 50%;
  color: #fff;
  font-size: 0.85rem;
  font-weight: 800;
  letter-spacing: 0.02em;
  box-shadow: 0 2px 8px rgb(15 23 42 / 12%);
  user-select: none;
}

.wc-body {
  flex: 1;
  min-width: 0;
}

.wc-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.78rem;
}

.wc-author {
  font-weight: 700;
  color: var(--va-c-text, inherit);
}

.wc-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.05rem 0.4rem;
  border-radius: 999px;
  font-size: 0.62rem;
  font-weight: 700;
  line-height: 1.5;
}

.wc-badge--admin {
  color: #6d28d9;
  background: rgb(124 58 237 / 12%);
}

:global(.dark) .wc-badge--admin {
  color: #c4b5fd;
}

.wc-time {
  margin-left: auto;
  font-size: 0.68rem;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  white-space: nowrap;
}

.wc-text {
  margin: 0.35rem 0;
  color: var(--va-c-text, inherit);
  font-size: 0.86rem;
  line-height: 1.65;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.wc-item--deleted .wc-text {
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-style: italic;
}

.wc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 0.15rem;
}

.wc-action {
  padding: 0;
  border: 0;
  background: none;
  color: var(--va-c-text-2, rgb(127 127 127 / 85%));
  font-size: 0.72rem;
  cursor: pointer;
  transition: color 0.2s ease;
}

.wc-action:hover {
  color: var(--va-c-primary, #2563eb);
}

.wc-action--danger:hover {
  color: #dc2626;
}

.wc-action:disabled {
  opacity: 0.5;
  cursor: default;
}

.wc-replies {
  margin-top: 0.5rem;
  padding-left: 0.9rem;
  border-left: 2px solid var(--va-c-divider, rgb(127 127 127 / 18%));
}

@media (max-width: 640px) {
  .wc-avatar {
    flex-basis: 1.9rem;
    width: 1.9rem;
    height: 1.9rem;
    font-size: 0.78rem;
  }

  .wc-time {
    margin-left: 0;
    width: 100%;
  }

  .wc-replies {
    padding-left: 0.6rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .wc-action {
    transition: none;
  }
}
</style>
