<script setup>
import { computed, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useDataStore } from '@/stores/data'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const auth = useAuthStore()
const pageRef = ref(null)
const filter = ref('All')
const downloadNotice = ref('')
const uploadNotice = ref('')
const uploadError = ref('')
const uploadCategory = ref('General')
const uploadFile = ref(null)
const uploading = ref(false)
const canUpload = computed(() => auth.role === ROLES.SECRETARY)

const categories = computed(() => ['All', ...new Set(data.documents.map((document) => document.category))])
const counts = computed(() => categories.value.reduce((acc, category) => {
  acc[category] = category === 'All'
    ? data.documents.length
    : data.documents.filter((document) => document.category === category).length
  return acc
}, {}))
const list = computed(() =>
  filter.value === 'All' ? data.documents : data.documents.filter((document) => document.category === filter.value))
const latestDocument = computed(() => [...data.documents].sort((a, b) => b.date.localeCompare(a.date))[0])

async function download(document) {
  downloadNotice.value = ''
  const blob = await data.downloadDocument(document)
  const url = URL.createObjectURL(blob)
  const link = window.document.createElement('a')
  link.href = url
  link.download = document.name
  link.click()
  URL.revokeObjectURL(url)
  downloadNotice.value = `${document.name} downloaded.`
}

function onFileChange(event) {
  uploadFile.value = event.target.files?.[0] || null
  uploadNotice.value = ''
  uploadError.value = ''
}

async function upload() {
  uploadError.value = ''
  uploadNotice.value = ''
  if (!uploadFile.value) {
    uploadError.value = 'Choose a file to upload.'
    return
  }
  uploading.value = true
  try {
    await data.uploadDocument({ file: uploadFile.value, category: uploadCategory.value.trim() || 'General' })
    uploadNotice.value = `${uploadFile.value.name} uploaded.`
    uploadFile.value = null
  } catch (error) {
    uploadError.value = error.message
  } finally {
    uploading.value = false
  }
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
  <div class="documents-page" ref="pageRef">
    <PageHeader title="Documents" sub="Official society records, reports, and resident references." />

    <section class="document-hero" data-reveal>
      <div>
        <span class="document-pill">
          <IconSymbol name="document" :size="16" />
          Society repository
        </span>
        <h2>{{ data.documents.length }} documents across {{ categories.length - 1 }} categories</h2>
        <p>Files stay organized by purpose so residents and committee members can find current records quickly.</p>
      </div>
      <div class="document-stat">
        <span>Latest file</span>
        <strong>{{ latestDocument?.category || 'Records' }}</strong>
        <small>{{ latestDocument?.date || 'Today' }}</small>
      </div>
    </section>

    <div v-if="downloadNotice" class="notice-strip" role="status" data-reveal>
      <IconSymbol name="download" :size="18" />
      {{ downloadNotice }}
    </div>

    <div v-if="data.errors.community" class="notice-strip error" role="alert" data-reveal>
      <IconSymbol name="error" :size="18" />
      {{ data.errors.community }}
    </div>

    <section v-if="canUpload" class="upload-band" data-reveal>
      <label class="field compact" for="document-category">
        <span>Category</span>
        <input id="document-category" class="input" v-model="uploadCategory" />
      </label>
      <label class="field compact" for="document-file">
        <span>File</span>
        <input id="document-file" class="input" type="file" @change="onFileChange" />
      </label>
      <button class="btn btn-primary" type="button" :disabled="uploading" @click="upload">
        <IconSymbol name="upload" :size="15" />
        {{ uploading ? 'Uploading...' : 'Upload' }}
      </button>
      <span v-if="uploadNotice" class="inline-success">{{ uploadNotice }}</span>
      <span v-if="uploadError" class="field-error">{{ uploadError }}</span>
    </section>

    <section class="tabs document-tabs" data-reveal aria-label="Document category filter">
      <button
        v-for="category in categories"
        :key="category"
        class="tab"
        type="button"
        :class="{ active: filter === category }"
        :aria-pressed="filter === category"
        @click="filter = category"
      >
        {{ category }}
        <span>{{ counts[category] }}</span>
      </button>
    </section>

    <section v-if="list.length" class="card card-pad-0" data-reveal>
      <ul class="list">
        <li v-for="document in list" :key="document.id" class="list-row document-row">
          <span class="icon-circle">
            <IconSymbol name="document" :size="21" />
          </span>
          <div class="grow document-copy">
            <div class="document-title">{{ document.name }}</div>
            <div class="document-meta">
              <span class="badge badge-muted">{{ document.type }}</span>
              <span>{{ document.category }}</span>
              <span>{{ document.size }}</span>
              <span>{{ document.date }}</span>
            </div>
          </div>
          <button class="btn btn-sm" type="button" @click="download(document)">
            <IconSymbol name="download" :size="15" />
            Download
          </button>
        </li>
      </ul>
    </section>

    <div v-else class="empty-state" data-reveal>
      <IconSymbol name="document" :size="38" />
      <strong>No documents in {{ filter }}</strong>
      <span>Switch categories or upload official records when you have secretary access.</span>
    </div>
  </div>
</template>

<style scoped>
.documents-page {
  display: grid;
  gap: 16px;
}

.document-hero {
  display: grid;
  gap: 16px;
  border: 1px solid color-mix(in oklch, var(--c-primary), white 74%);
  border-radius: 16px;
  padding: 18px;
  background: linear-gradient(135deg, var(--c-primary-soft), #fff 72%);
}

.document-pill,
.notice-strip,
.document-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.document-pill {
  width: fit-content;
  color: var(--c-primary);
  font-size: 0.82rem;
  font-weight: 800;
}

.document-hero h2 {
  margin-top: 10px;
  font-size: 1.45rem;
}

.document-hero p,
.document-stat span,
.document-stat small,
.document-meta,
.empty-state span {
  margin: 0;
  color: var(--c-text-soft);
}

.document-hero p {
  margin-top: 6px;
  max-width: 58ch;
}

.document-stat {
  min-height: 92px;
  border-radius: 14px;
  padding: 14px;
  background: rgb(255 255 255 / 0.72);
}

.document-stat span,
.document-stat small,
.document-meta {
  font-size: 0.84rem;
}

.document-stat strong {
  display: block;
  margin-top: 12px;
  font-size: 1.15rem;
}

.notice-strip {
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-info-soft);
  color: var(--c-info);
  font-size: 0.86rem;
  font-weight: 700;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.upload-band {
  display: grid;
  gap: 10px;
  align-items: end;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  padding: 14px;
  background: var(--c-surface);
}

.field.compact {
  margin: 0;
}

.inline-success {
  color: var(--c-success);
  font-weight: 750;
  font-size: 0.86rem;
}

.document-tabs .tab {
  gap: 8px;
}

.document-tabs span {
  display: inline-grid;
  min-width: 22px;
  height: 22px;
  place-items: center;
  border-radius: 999px;
  background: color-mix(in oklch, currentColor, transparent 88%);
  font-size: 0.75rem;
}

.document-row {
  align-items: flex-start;
}

.document-title {
  font-weight: 750;
}

.document-meta {
  flex-wrap: wrap;
  margin-top: 7px;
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
  .document-hero {
    grid-template-columns: 1fr 260px;
    align-items: center;
  }

  .upload-band {
    grid-template-columns: minmax(160px, 220px) minmax(220px, 1fr) auto;
  }
}

@media (max-width: 640px) {
  .document-row {
    flex-wrap: wrap;
  }

  .document-row .btn {
    width: calc(100% - 54px);
    margin-left: 54px;
  }
}
</style>
