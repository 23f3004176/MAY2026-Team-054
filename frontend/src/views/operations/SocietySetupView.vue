<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useDataStore } from '@/stores/data'
import { ROLES } from '@/config/roles'
import PageHeader from '@/components/PageHeader.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const societyForm = ref({ name: '', registration_no: '', address: '', total_blocks: 1 })
const flatForm = ref({ flat_number: '', block_name: '', floor_no: '', occupancy_status: 'vacant' })
const userForm = ref({ name: '', email: '', phone: '', role: ROLES.RESIDENT, flat_id: '', ownership_type: 'owner' })
const notice = ref('')
const error = ref('')
const busy = ref('')

const vacantFlats = computed(() => data.admin.flats.filter((flat) => flat.occupancy_status !== 'occupied'))
const activeUsers = computed(() => data.admin.users.filter((user) => user.status === 'active').length)

watch(
  () => data.admin.society,
  (society) => {
    if (!society) return
    societyForm.value = {
      name: society.name || '',
      registration_no: society.registration_no || '',
      address: society.address || '',
      total_blocks: society.total_blocks || 1,
    }
  },
  { immediate: true },
)

async function saveSociety() {
  error.value = ''
  busy.value = 'society'
  try {
    await data.updateSociety(societyForm.value)
    notice.value = 'Society details saved.'
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = ''
  }
}

async function addFlat() {
  error.value = ''
  if (!flatForm.value.flat_number.trim()) {
    error.value = 'Flat number is required.'
    return
  }
  busy.value = 'flat'
  try {
    await data.addFlat({
      ...flatForm.value,
      flat_number: flatForm.value.flat_number.trim(),
      block_name: flatForm.value.block_name.trim(),
    })
    notice.value = 'Flat added.'
    flatForm.value = { flat_number: '', block_name: '', floor_no: '', occupancy_status: 'vacant' }
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = ''
  }
}

async function addUser() {
  error.value = ''
  if (!userForm.value.name.trim() || !userForm.value.email.trim()) {
    error.value = 'Name and email are required.'
    return
  }
  if (userForm.value.role === ROLES.RESIDENT && !userForm.value.flat_id) {
    error.value = 'Choose a flat for resident accounts.'
    return
  }
  busy.value = 'user'
  try {
    const result = await data.addUser({
      ...userForm.value,
      name: userForm.value.name.trim(),
      email: userForm.value.email.trim(),
      phone: userForm.value.phone.trim(),
    })
    notice.value = `User created. Temporary password: ${result.temporary_password}`
    userForm.value = { name: '', email: '', phone: '', role: ROLES.RESIDENT, flat_id: '', ownership_type: 'owner' }
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = ''
  }
}

async function toggleUser(user) {
  const nextStatus = user.status === 'active' ? 'suspended' : 'active'
  await data.updateUserStatus(user.user_id, nextStatus)
  notice.value = `${user.name} is ${nextStatus}.`
}

onMounted(() => {
  data.loadOperations().catch(() => {})
})
</script>

<template>
  <div class="setup-page">
    <PageHeader title="Society Setup" sub="Secretary controls for society profile, flats, and user onboarding." />

    <section class="setup-summary" data-reveal>
      <div>
        <span>Flats</span>
        <strong>{{ data.admin.flats.length }}</strong>
      </div>
      <div>
        <span>Vacant</span>
        <strong>{{ vacantFlats.length }}</strong>
      </div>
      <div>
        <span>Active users</span>
        <strong>{{ activeUsers }}</strong>
      </div>
    </section>

    <div v-if="notice" class="notice-strip" role="status">
      <IconSymbol name="success" :size="18" />
      {{ notice }}
    </div>
    <div v-if="error || data.errors.operations" class="notice-strip error" role="alert">
      <IconSymbol name="error" :size="18" />
      {{ error || data.errors.operations }}
    </div>

    <section class="setup-grid">
      <article class="card setup-card">
        <h2>Society Profile</h2>
        <label class="field" for="society-name">
          <span>Name</span>
          <input id="society-name" class="input" v-model="societyForm.name" />
        </label>
        <label class="field" for="society-registration">
          <span>Registration</span>
          <input id="society-registration" class="input" v-model="societyForm.registration_no" />
        </label>
        <label class="field" for="society-blocks">
          <span>Blocks</span>
          <input id="society-blocks" class="input" type="number" min="1" v-model="societyForm.total_blocks" />
        </label>
        <label class="field" for="society-address">
          <span>Address</span>
          <textarea id="society-address" class="textarea" v-model="societyForm.address"></textarea>
        </label>
        <button class="btn btn-primary btn-block" type="button" :disabled="busy === 'society'" @click="saveSociety">
          {{ busy === 'society' ? 'Saving...' : 'Save society' }}
        </button>
      </article>

      <article class="card setup-card">
        <h2>Add Flat</h2>
        <label class="field" for="flat-number">
          <span>Flat</span>
          <input id="flat-number" class="input" v-model="flatForm.flat_number" placeholder="B-1204" />
        </label>
        <div class="form-two">
          <label class="field" for="flat-block">
            <span>Block</span>
            <input id="flat-block" class="input" v-model="flatForm.block_name" />
          </label>
          <label class="field" for="flat-floor">
            <span>Floor</span>
            <input id="flat-floor" class="input" type="number" v-model="flatForm.floor_no" />
          </label>
        </div>
        <label class="field" for="flat-status">
          <span>Status</span>
          <select id="flat-status" class="select" v-model="flatForm.occupancy_status">
            <option value="vacant">Vacant</option>
            <option value="occupied">Occupied</option>
          </select>
        </label>
        <button class="btn btn-primary btn-block" type="button" :disabled="busy === 'flat'" @click="addFlat">
          {{ busy === 'flat' ? 'Adding...' : 'Add flat' }}
        </button>
      </article>

      <article class="card setup-card">
        <h2>Create User</h2>
        <label class="field" for="user-name">
          <span>Name</span>
          <input id="user-name" class="input" v-model="userForm.name" />
        </label>
        <label class="field" for="user-email">
          <span>Email</span>
          <input id="user-email" class="input" type="email" v-model="userForm.email" />
        </label>
        <label class="field" for="user-phone">
          <span>Phone</span>
          <input id="user-phone" class="input" v-model="userForm.phone" />
        </label>
        <div class="form-two">
          <label class="field" for="user-role">
            <span>Role</span>
            <select id="user-role" class="select" v-model="userForm.role">
              <option value="resident">Resident</option>
              <option value="secretary">Secretary</option>
              <option value="treasurer">Treasurer</option>
              <option value="security">Security</option>
              <option value="committee">Committee</option>
            </select>
          </label>
          <label v-if="userForm.role === ROLES.RESIDENT" class="field" for="user-flat">
            <span>Flat</span>
            <select id="user-flat" class="select" v-model="userForm.flat_id">
              <option value="">Choose</option>
              <option v-for="flat in vacantFlats" :key="flat.flat_id" :value="flat.flat_id">
                {{ flat.flat_number }}
              </option>
            </select>
          </label>
        </div>
        <button class="btn btn-primary btn-block" type="button" :disabled="busy === 'user'" @click="addUser">
          {{ busy === 'user' ? 'Creating...' : 'Create user' }}
        </button>
      </article>
    </section>

    <section class="card card-pad-0">
      <ul class="list">
        <li v-for="user in data.admin.users" :key="user.user_id" class="list-row user-row">
          <span class="icon-circle"><IconSymbol name="user" :size="20" /></span>
          <div class="grow">
            <strong>{{ user.name }}</strong>
            <div class="muted">{{ user.email }} · {{ user.role }}</div>
          </div>
          <span class="badge" :class="user.status === 'active' ? 'badge-success' : 'badge-muted'">
            {{ user.status }}
          </span>
          <button class="btn btn-ghost btn-sm" type="button" @click="toggleUser(user)">
            {{ user.status === 'active' ? 'Suspend' : 'Activate' }}
          </button>
        </li>
      </ul>
    </section>
  </div>
</template>

<style scoped>
.setup-page {
  display: grid;
  gap: 16px;
}

.setup-summary {
  display: grid;
  gap: 10px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.setup-summary div {
  min-height: 88px;
  border: 1px solid var(--c-border);
  border-radius: 14px;
  padding: 14px;
  background: var(--c-surface);
}

.setup-summary span,
.muted {
  color: var(--c-text-soft);
  font-size: 0.84rem;
}

.setup-summary strong {
  display: block;
  margin-top: 10px;
  font-size: 1.5rem;
}

.notice-strip {
  display: flex;
  align-items: center;
  gap: 8px;
  border-radius: 12px;
  padding: 11px 12px;
  background: var(--c-success-soft);
  color: var(--c-success);
  font-size: 0.86rem;
  font-weight: 700;
}

.notice-strip.error {
  background: var(--c-danger-soft);
  color: var(--c-danger);
}

.setup-grid {
  display: grid;
  gap: 14px;
}

.setup-card {
  padding: 16px;
}

.setup-card h2 {
  margin-bottom: 14px;
  font-size: 1.02rem;
}

.form-two {
  display: grid;
  gap: 10px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.user-row {
  align-items: center;
  flex-wrap: wrap;
}

@media (min-width: 980px) {
  .setup-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    align-items: start;
  }
}

@media (max-width: 620px) {
  .setup-summary,
  .form-two {
    grid-template-columns: 1fr;
  }
}
</style>
