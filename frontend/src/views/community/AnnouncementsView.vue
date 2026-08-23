<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const pageRef = ref(null)
const canPost = computed(() => [ROLES.SECRETARY, ROLES.COMMITTEE].includes(auth.role))
const showAdd = ref(false)
const form = ref({ title: '', body: '', pinned: false })
const touched = ref({ title: false, body: false })
const success = ref('')
const busy = ref(false)
const editing = ref(null)

const sorted = computed(() =>
  [...data.announcements].sort((a, b) => Number(b.pinned) - Number(a.pinned) || b.date.localeCompare(a.date)))
const pinnedCount = computed(() => data.announcements.filter((item) => item.pinned).length)
const formErrors = computed(() => ({
  title: touched.value.title && !form.value.title.trim() ? 'Announcement title is required.' : '',
  body: touched.value.body && !form.value.body.trim() ? 'Message is required.' : '',
}))
const hasErrors = computed(() => Object.values(formErrors.value).some(Boolean))

function openPost() {
  form.value = { title: '', body: '', pinned: false }
  touched.value = { title: false, body: false }
  success.value = ''
  editing.value = null
  showAdd.value = true
}

function openEdit(item) {
  form.value = { title: item.title, body: item.body, pinned: item.pinned || false }
  touched.value = { title: false, body: false }
  success.value = ''
  editing.value = item
  showAdd.value = true
}

async function post() {
  touched.value = { title: true, body: true }
  if (hasErrors.value) return

  busy.value = true
  try {
    const payload = { 
      title: form.value.title.trim(), 
      body: form.value.body.trim(),
      pinned: form.value.pinned
    }
    if (editing.value) {
      await data.updateAnnouncement(editing.value.id, payload)
      success.value = 'Announcement updated for residents.'
    } else {
      await data.addAnnouncement(payload)
      success.value = 'Announcement published for residents.'
    }
    form.value = { title: '', body: '', pinned: false }
    touched.value = { title: false, body: false }
    editing.value = null
  } finally {
    busy.value = false
  }
}

async function remove(item) {
  if (!window.confirm(`Delete "${item.title}"?`)) return
  await data.deleteAnnouncement(item.id)
}

onMounted(async () => {
  await data.loadCommunity().catch(() => {})
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  gsap.from(pageRef.value?.querySelectorAll('[data-reveal]') || [], {
    y: 8,
    opacity: 0,
    duration: 0.2,
    ease: 'power2.out',
    stagger: 0.025,
  })
})
</script>

<template>
  <div class="announcements-page" ref="pageRef">
    <PageHeader title="Announcements" sub="Society-wide updates, pinned notices, and resident communication.">
      <template #actions>
        <button v-if="canPost" class="btn btn-primary" type="button" @click="openPost">
          <IconSymbol name="announcement" :size="17" />
          Post
        </button>
      </template>
    </PageHeader>

    <section class="announce-hero" data-reveal>
      <div>
        <span class="announce-pill">
          <IconSymbol name="pin" :size="16" />
          Community board
        </span>
        <h2>{{ pinnedCount }} pinned, {{ data.announcements.length }} total notices</h2>
        <p>Residents can scan the latest official updates without digging through message groups.</p>
      </div>
      <div class="announce-stat">
        <span>Latest update</span>
        <strong>{{ sorted[0]?.date || 'Today' }}</strong>
        <small>{{ sorted[0]?.author || 'Society office' }}</small>
      </div>
    </section>

    <div v-if="data.errors.community" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.community }}
    </div>

    <section v-if="sorted.length" class="announcement-list" data-reveal>
      <article v-for="item in sorted" :key="item.id" class="announcement-card" :class="{ pinned: item.pinned }">
        <div class="announcement-top">
          <span class="icon-circle" :class="{ pinned: item.pinned }">
            <IconSymbol :name="item.pinned ? 'pin' : 'announcement'" :size="20" />
          </span>
          <div class="grow">
            <div class="announcement-title-row">
              <h3>{{ item.title }}</h3>
              <span v-if="item.pinned" class="badge badge-warn">
                <IconSymbol name="pin" :size="13" />
                Pinned
              </span>
            </div>
            <div class="announcement-meta">
              <span>{{ item.date }}</span>
              <span>{{ item.author }}</span>
            </div>
          </div>
        </div>
        <p>{{ item.body }}</p>
        <div v-if="canPost" class="announcement-actions">
          <button class="btn btn-ghost btn-sm" type="button" @click="openEdit(item)">Edit</button>
          <button class="btn btn-ghost btn-sm" type="button" @click="remove(item)">Delete</button>
        </div>
      </article>
    </section>

    <div v-else class="empty-state" data-reveal>
      <IconSymbol name="announcement" :size="38" />
      <strong>No announcements yet</strong>
      <span>Official society updates will appear here once posted.</span>
    </div>

    <AppModal v-if="showAdd" :title="editing ? 'Edit announcement' : 'Post announcement'" @close="showAdd = false">
      <div v-if="success" class="success-strip" role="status">
        <IconSymbol name="success" :size="18" />
        {{ success }}
      </div>

      <label class="field" for="announcement-title">
        <span>Title</span>
        <input
          id="announcement-title"
          class="input"
          v-model="form.title"
          placeholder="e.g. Water supply maintenance"
          :aria-invalid="!!formErrors.title"
          aria-describedby="announcement-title-error"
          @blur="touched.title = true"
        />
      </label>
      <p id="announcement-title-error" v-if="formErrors.title" class="field-error">{{ formErrors.title }}</p>

      <label class="field" for="announcement-body">
        <span>Message</span>
        <textarea
          id="announcement-body"
          class="textarea"
          v-model="form.body"
          placeholder="Write the resident-facing notice"
          :aria-invalid="!!formErrors.body"
          aria-describedby="announcement-body-error"
          @blur="touched.body = true"
        ></textarea>
      </label>
      <p id="announcement-body-error" v-if="formErrors.body" class="field-error">{{ formErrors.body }}</p>

      <label class="field-checkbox" style="margin-bottom: 20px;">
        <input type="checkbox" v-model="form.pinned" />
        <span>Pin to top of board</span>
      </label>

      <button class="btn btn-primary btn-block" type="button" :disabled="busy" @click="post">
        {{ busy ? 'Saving...' : editing ? 'Save announcement' : 'Publish to residents' }}
      </button>
    </AppModal>
  </div>
</template>

<style scoped>
.announcements-page {
  display: grid;
  gap: 16px;
}

.announce-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.announce-pill,
.announcement-top,
.announcement-meta,
.announcement-actions,
.success-strip {
  display: flex;
  align-items: center;
  gap: 8px;
}

.announcement-actions {
  justify-content: flex-end;
  flex-wrap: wrap;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.announce-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.announce-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.announce-hero p,
.announce-stat span,
.announce-stat small,
.announcement-card p,
.announcement-meta,
.empty-state span {
  margin: 0;
  color: var(--c-text-soft);
}

.announce-hero p {
  margin-top: 6px;
  max-width: 58ch;
}

.announce-stat {
  min-height: 92px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.announce-stat span,
.announce-stat small,
.announcement-meta {
  font-size: 0.84rem;
}

.announce-stat strong {
  display: block;
  margin-top: 12px;
  font-size: 1.2rem;
}

.announcement-list {
  display: grid;
  gap: 12px;
}

.announcement-card {
  display: grid;
  gap: 12px;
  border: 1px solid var(--c-border);
  border-radius: 16px;
  padding: 16px;
  background: var(--c-surface);
  box-shadow: var(--shadow-sm);
}

.announcement-card.pinned {
  border-color: color-mix(in oklch, var(--c-warn), white 42%);
  background: linear-gradient(135deg, var(--c-warn-soft), #fff 76%);
}

.announcement-top {
  align-items: flex-start;
}

.announcement-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}

.announcement-title-row h3 {
  font-size: 1.02rem;
}

.announcement-meta {
  flex-wrap: wrap;
  margin-top: 6px;
}

.icon-circle.pinned {
  background: var(--c-warn-soft);
  color: var(--c-warn);
}

.field > span {
  display: block;
  margin-bottom: 6px;
  color: var(--c-text-soft);
  font-size: 0.82rem;
  font-weight: 700;
}

.field-error {
  margin: -8px 0 12px;
  color: var(--c-danger);
  font-size: 0.82rem;
  font-weight: 700;
}

.success-strip {
  margin-bottom: 14px;
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.field-checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: var(--c-text);
  font-size: 0.9rem;
  font-weight: 600;
}
.field-checkbox input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--c-primary);
  cursor: pointer;
}

.empty-state {
  display: grid;
  place-items: center;
  gap: 8px;
  border: 1px dashed var(--c-border);
  border-radius: 16px;
  padding: 36px 16px;
  color: var(--c-text-soft);
  text-align: center;
}

@media (min-width: 760px) {
  .announce-hero {
    grid-template-columns: 1fr 260px;
    align-items: center;
  }
}

@media (max-width: 640px) {
  .announcement-top,
  .announcement-title-row {
    flex-wrap: wrap;
  }
}
</style>
