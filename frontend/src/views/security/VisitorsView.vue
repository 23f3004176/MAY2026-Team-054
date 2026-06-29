<script setup>
import { ref } from 'vue'
import { useDataStore } from '@/stores/data'
import PageHeader from '@/components/PageHeader.vue'
import AppModal from '@/components/AppModal.vue'
import IconSymbol from '@/components/IconSymbol.vue'

const data = useDataStore()
const showAdd = ref(false)
const verifyTarget = ref(null)
const otpInput = ref('')
const error = ref('')
const form = ref({ name: '', flat: '', purpose: 'Delivery' })

const statusBadge = { awaiting: 'badge-warn', verified: 'badge-success', inside: 'badge-info' }
const purposeIcon = { Delivery: 'courier', Service: 'maintenance', Personal: 'visitor', Cab: 'visitor' }

function openVerify(v) { verifyTarget.value = v; otpInput.value = ''; error.value = '' }
function doVerify() {
  if (data.verifyVisitor(verifyTarget.value.id, otpInput.value.trim())) {
    verifyTarget.value = null
  } else {
    error.value = 'Incorrect OTP. Please ask the visitor for the code sent to the resident.'
  }
}
function addVisitor() {
  if (!form.value.name || !form.value.flat) return
  data.addVisitor({ ...form.value })
  form.value = { name: '', flat: '', purpose: 'Delivery' }
  showAdd.value = false
}
</script>

<template>
  <div>
    <PageHeader title="Visitor Verification" sub="Verify visitors with OTP before granting entry">
      <template #actions><button class="btn btn-primary" @click="showAdd = true">+ Log visitor</button></template>
    </PageHeader>

    <div class="card card-pad-0">
      <ul class="list">
        <li v-for="v in data.visitors" :key="v.id" class="list-row">
          <span class="icon-circle"><IconSymbol :name="purposeIcon[v.purpose] || 'visitor'" :size="21" /></span>
          <div class="grow">
            <div style="font-weight:600">{{ v.name }}</div>
            <div class="faint" style="font-size:0.78rem">
              Flat {{ v.flat }} · {{ v.purpose }} · {{ v.time }}
              <span v-if="v.preApproved" class="badge badge-info" style="margin-left:4px">Pre-approved</span>
            </div>
          </div>
          <div style="text-align:right">
            <span class="badge" :class="statusBadge[v.status]">{{ v.status }}</span>
            <div class="mt-8">
              <button v-if="v.status === 'awaiting'" class="btn btn-sm btn-primary" @click="openVerify(v)">Verify OTP</button>
              <button v-else-if="v.status === 'verified'" class="btn btn-sm btn-success" @click="data.visitorInside(v.id)">Allow in</button>
            </div>
          </div>
        </li>
      </ul>
    </div>

    <!-- Verify OTP modal -->
    <AppModal v-if="verifyTarget" title="Verify visitor OTP" @close="verifyTarget = null">
      <p class="muted mb-16">Enter the OTP shared with the resident of <strong>Flat {{ verifyTarget.flat }}</strong> for <strong>{{ verifyTarget.name }}</strong>.</p>
      <div class="field"><label>OTP</label><input class="input" v-model="otpInput" placeholder="4-digit code" maxlength="4" inputmode="numeric" style="letter-spacing:.3em;text-align:center;font-size:1.3rem" /></div>
      <p v-if="error" class="badge badge-danger mb-16" style="white-space:normal">{{ error }}</p>
      <button class="btn btn-primary btn-block" @click="doVerify">Verify</button>
      <p class="faint center mt-8" style="font-size:0.74rem">Demo OTP for this visitor: {{ verifyTarget.otp }}</p>
    </AppModal>

    <!-- Add visitor -->
    <AppModal v-if="showAdd" title="Log a walk-in visitor" @close="showAdd = false">
      <div class="field"><label>Visitor name</label><input class="input" v-model="form.name" /></div>
      <div class="field"><label>Flat to visit</label><input class="input" v-model="form.flat" placeholder="e.g. B-1204" /></div>
      <div class="field"><label>Purpose</label>
        <select class="select" v-model="form.purpose"><option>Delivery</option><option>Service</option><option>Personal</option><option>Cab</option></select>
      </div>
      <p class="muted mb-16" style="font-size:0.84rem">An OTP will be generated and sent to the resident for approval.</p>
      <button class="btn btn-primary btn-block" @click="addVisitor">Generate OTP & notify resident</button>
    </AppModal>
  </div>
</template>
