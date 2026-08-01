import { defineStore } from 'pinia'
import { apiDownload, apiRequest } from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/config/roles'

let _id = 1000
const uid = () => ++_id
const today = '2026-06-30'

export const useDataStore = defineStore('data', {
  state: () => ({
    society: { name: 'Green Valley Heights', flats: 240, occupied: 228 },

    // ----- Epic 1: Finance -----
    expenses: [
      { id: uid(), date: '2026-06-26', title: 'Lift annual maintenance', category: 'Maintenance', vendor: 'OtisCare', amount: 18500, aiCategorized: true },
      { id: uid(), date: '2026-06-22', title: 'Security staff salaries', category: 'Salaries', vendor: 'SecureForce', amount: 96000, aiCategorized: true },
      { id: uid(), date: '2026-06-18', title: 'Common-area electricity', category: 'Utilities', vendor: 'State Power', amount: 42300, aiCategorized: true },
      { id: uid(), date: '2026-06-12', title: 'Diwali decoration & event', category: 'Events', vendor: 'EventCo', amount: 27000, aiCategorized: false },
      { id: uid(), date: '2026-06-05', title: 'Plumbing repairs Block C', category: 'Repairs', vendor: 'FixIt Plumbers', amount: 8200, aiCategorized: true, flagged: true },
    ],
    // resident maintenance dues
    dues: [
      { id: uid(), month: 'Jun 2026', amount: 4500, status: 'pending', dueDate: '2026-07-05' },
      { id: uid(), month: 'May 2026', amount: 4500, status: 'paid', paidOn: '2026-05-03', method: 'UPI' },
      { id: uid(), month: 'Apr 2026', amount: 4500, status: 'paid', paidOn: '2026-04-04', method: 'Card' },
    ],
    collectionStats: { collected: 982500, expected: 1080000, defaulters: 18 },
    expenseCategories: [],
    financeDashboard: null,
    loading: {},
    errors: {},

    // ----- Epic 2: Security & Visitors -----
    visitors: [
      { id: uid(), name: 'Amazon Delivery', flat: 'B-1204', purpose: 'Delivery', otp: '4821', status: 'awaiting', time: '10:42 AM', preApproved: true },
      { id: uid(), name: 'Suresh (Plumber)', flat: 'A-0902', purpose: 'Service', otp: '7390', status: 'verified', time: '09:15 AM', preApproved: true },
      { id: uid(), name: 'Guest — Mr. Khanna', flat: 'B-1204', purpose: 'Personal', otp: '1156', status: 'inside', time: '08:50 AM', preApproved: false },
    ],
    preApprovals: [
      { id: uid(), name: 'House Help — Lakshmi', purpose: 'Daily help', validUntil: '2026-12-31', recurring: true, code: 'GV-2291' },
      { id: uid(), name: 'Birthday Guests (6)', purpose: 'Personal', validUntil: '2026-07-02', recurring: false, code: 'GV-8830' },
    ],
    couriers: [
      { id: uid(), company: 'Flipkart', flat: 'A-0902', status: 'collected', time: 'Yesterday 6:10 PM' },
      { id: uid(), company: 'Blue Dart', flat: 'B-1204', status: 'at-gate', time: 'Today 10:40 AM' },
    ],

    // ----- Epic 3: Complaints -----
    complaints: [
      { id: uid(), title: 'Water leakage in basement parking', category: 'Plumbing', flat: 'B-1204', status: 'in-progress', priority: 'high', created: '2026-06-27', assignee: 'FixIt Plumbers', remarks: 'Technician scheduled for tomorrow.', aiRouted: true },
      { id: uid(), title: 'Corridor light not working — 12th floor', category: 'Electrical', flat: 'B-1204', status: 'resolved', priority: 'medium', created: '2026-06-20', assignee: 'BrightSpark Electricals', remarks: 'Replaced LED fixture.', aiRouted: true },
      { id: uid(), title: 'Noise complaint — late night', category: 'Other', flat: 'A-0902', status: 'open', priority: 'low', created: '2026-06-29', assignee: null, remarks: '', aiRouted: false },
    ],
    complaintCategories: ['Plumbing', 'Electrical', 'Housekeeping', 'Security', 'Lift', 'Other'],
    complaintCategoryLookups: [],

    // ----- Epic 4: Community -----
    announcements: [
      { id: uid(), title: 'Water supply maintenance', body: 'Water supply will be interrupted on 2 July from 10 AM to 1 PM for tank cleaning.', date: '2026-06-29', pinned: true, author: 'Society Secretary' },
      { id: uid(), title: 'AGM scheduled', body: 'The Annual General Meeting is on 14 July at 6 PM in the clubhouse. Agenda attached in Documents.', date: '2026-06-25', pinned: false, author: 'Society Secretary' },
      { id: uid(), title: 'New gym equipment installed', body: 'The clubhouse gym now has new treadmills and free weights. Open 5 AM–10 PM.', date: '2026-06-18', pinned: false, author: 'Committee' },
    ],
    documents: [
      { id: uid(), name: 'Society Bye-laws 2026.pdf', type: 'PDF', size: '2.1 MB', date: '2026-01-10', category: 'Legal' },
      { id: uid(), name: 'AGM Agenda — Jul 2026.pdf', type: 'PDF', size: '480 KB', date: '2026-06-25', category: 'Meetings' },
      { id: uid(), name: 'May 2026 Financial Report.pdf', type: 'PDF', size: '1.2 MB', date: '2026-06-02', category: 'Finance' },
      { id: uid(), name: 'Fire Safety Guidelines.pdf', type: 'PDF', size: '900 KB', date: '2026-03-15', category: 'Safety' },
    ],
    polls: [
      {
        id: uid(), question: 'Should we install EV charging points in the parking?', closes: '2026-07-10', status: 'open',
        options: [{ text: 'Yes, fund from corpus', votes: 86 }, { text: 'Yes, pay-per-use', votes: 54 }, { text: 'No', votes: 12 }],
        voted: false,
      },
      {
        id: uid(), question: 'Preferred vendor for annual painting?', closes: '2026-06-20', status: 'closed',
        options: [{ text: 'ColorPro', votes: 120 }, { text: 'PaintMasters', votes: 64 }],
        voted: true,
      },
    ],

    // ----- Epic 5: Operations -----
    vendors: [],
    staff: [
      { id: uid(), name: 'Lakshmi Devi', role: 'Housekeeping', shift: 'Morning', present: true, phone: '98xxxx1023' },
      { id: uid(), name: 'Ganesh Rao', role: 'Gardener', shift: 'Morning', present: true, phone: '98xxxx7741' },
      { id: uid(), name: 'Ramesh Yadav', role: 'Security', shift: 'Day', present: true, phone: '98xxxx5562' },
      { id: uid(), name: 'Sunil Kumar', role: 'Electrician', shift: 'On-call', present: false, phone: '98xxxx9098' },
    ],
    meters: [
      { id: uid(), block: 'Block A — Water', unit: 'kL', prev: 1420, curr: 1512, month: 'Jun 2026' },
      { id: uid(), block: 'Block A — Electricity', unit: 'kWh', prev: 28400, curr: 30210, month: 'Jun 2026' },
      { id: uid(), block: 'Block B — Water', unit: 'kL', prev: 1180, curr: 1265, month: 'Jun 2026' },
    ],
    workItems: [
      { id: uid(), title: 'Repaint Block C exterior', vendor: 'ColorPro', progress: 60, due: '2026-07-15', status: 'in-progress' },
      { id: uid(), title: 'Lift modernization — Tower B', vendor: 'OtisCare', progress: 25, due: '2026-08-30', status: 'in-progress' },
      { id: uid(), title: 'Garden landscaping', vendor: 'GreenThumb', progress: 100, due: '2026-06-10', status: 'done' },
    ],
    admin: {
      society: null,
      flats: [],
      users: [],
    },
  }),

  getters: {
    totalExpenses: (s) => s.expenses.reduce((a, e) => a + e.amount, 0),
    pendingDues: (s) => s.dues.filter((d) => d.status === 'pending'),
    pendingDuesTotal() { return this.pendingDues.reduce((a, d) => a + d.amount, 0) },
    openComplaints: (s) => s.complaints.filter((c) => c.status !== 'resolved'),
    visitorsAwaiting: (s) => s.visitors.filter((v) => v.status === 'awaiting'),
    expenseByCategory: (s) => {
      if (s.financeDashboard?.expense_by_category?.length) {
        return [...s.financeDashboard.expense_by_category].sort((a, b) => b.amount - a.amount)
      }
      const m = {}
      s.expenses.forEach((e) => { m[e.category] = (m[e.category] || 0) + e.amount })
      return Object.entries(m).map(([category, amount]) => ({ category, amount })).sort((a, b) => b.amount - a.amount)
    },
  },

  actions: {
    setLoading(key, value) {
      this.loading[key] = value
    },
    setError(key, error) {
      this.errors[key] = error?.message || ''
    },
    clearError(key) {
      this.errors[key] = ''
    },
    async loadFinance() {
      const auth = useAuthStore()
      this.setLoading('finance', true)
      this.clearError('finance')
      try {
        const categoryResult = await apiRequest('/meta/expense-categories')
        this.expenseCategories = categoryResult.data

        if ([ROLES.SECRETARY, ROLES.TREASURER, ROLES.COMMITTEE].includes(auth.role)) {
          const [dashboardResult, expensesResult] = await Promise.all([
            apiRequest('/finance/dashboard'),
            apiRequest('/expenses?per_page=100'),
          ])
          this.financeDashboard = dashboardResult.data
          this.collectionStats = {
            collected: dashboardResult.data.total_collected,
            expected: dashboardResult.data.total_expected,
            defaulters: dashboardResult.data.pending_bill_count,
          }
          this.expenses = expensesResult.data.map(mapExpense)
        }

        if (auth.role === ROLES.RESIDENT) {
          const billsResult = await apiRequest('/bills/my')
          this.dues = billsResult.data.map(mapBill)
        }
      } catch (error) {
        this.setError('finance', error)
        throw error
      } finally {
        this.setLoading('finance', false)
      }
    },
    async loadSecurity() {
      const auth = useAuthStore()
      if (![ROLES.RESIDENT, ROLES.SECURITY].includes(auth.role)) return
      this.setLoading('security', true)
      this.clearError('security')
      try {
        const [passesResult, couriersResult] = await Promise.all([
          apiRequest('/visitor-passes'),
          apiRequest('/couriers'),
        ])
        const passes = passesResult.data.map(mapVisitorPass)
        this.visitors = passes
        if (auth.role === ROLES.RESIDENT) {
          this.preApprovals = passes.map(mapPreApproval)
        }
        this.couriers = couriersResult.data.map(mapCourier)
      } catch (error) {
        this.setError('security', error)
        throw error
      } finally {
        this.setLoading('security', false)
      }
    },
    async loadComplaints() {
      const auth = useAuthStore()
      if (![ROLES.RESIDENT, ROLES.SECRETARY, ROLES.COMMITTEE].includes(auth.role)) return
      this.setLoading('complaints', true)
      this.clearError('complaints')
      try {
        const [categoriesResult, complaintsResult] = await Promise.all([
          apiRequest('/meta/complaint-categories'),
          apiRequest('/complaints'),
        ])
        this.complaintCategoryLookups = categoriesResult.data
        this.complaintCategories = categoriesResult.data.map((category) => category.name)
        this.complaints = complaintsResult.data.map(mapComplaint)
      } catch (error) {
        this.setError('complaints', error)
        throw error
      } finally {
        this.setLoading('complaints', false)
      }
    },
    async loadCommunity() {
      const auth = useAuthStore()
      if (!auth.isAuthenticated) return
      this.setLoading('community', true)
      this.clearError('community')
      try {
        const [announcementsResult, documentsResult, pollsResult] = await Promise.all([
          apiRequest('/announcements'),
          apiRequest('/documents'),
          apiRequest('/polls'),
        ])
        this.announcements = announcementsResult.data.map(mapAnnouncement)
        this.documents = documentsResult.data.map(mapDocument)
        this.polls = pollsResult.data.map(mapPoll)
      } catch (error) {
        this.setError('community', error)
        throw error
      } finally {
        this.setLoading('community', false)
      }
    },
    async loadOperations() {
      const auth = useAuthStore()
      if (![ROLES.SECRETARY, ROLES.COMMITTEE].includes(auth.role)) return
      this.setLoading('operations', true)
      this.clearError('operations')
      try {
        if (auth.role === ROLES.COMMITTEE) {
          const workResult = await apiRequest('/work-items')
          this.workItems = workResult.data.map(mapWorkItem)
          return
        }

        const [staffResult, readingsResult, workResult, vendorsResult, societyResult, flatsResult, usersResult] = await Promise.all([
          apiRequest('/staff'),
          apiRequest('/utility-readings'),
          apiRequest('/work-items'),
          apiRequest('/vendors'),
          apiRequest('/society'),
          apiRequest('/flats'),
          apiRequest('/users'),
        ])
        this.staff = staffResult.data.map(mapStaff)
        this.meters = readingsResult.data.map(mapMeter)
        this.workItems = workResult.data.map(mapWorkItem)
        this.vendors = vendorsResult.data.map(mapVendor)
        this.admin = {
          society: societyResult.data,
          flats: flatsResult.data,
          users: usersResult.data,
        }
        this.society = {
          name: societyResult.data?.name || this.society.name,
          flats: flatsResult.data.length,
          occupied: flatsResult.data.filter((flat) => flat.occupancy_status === 'occupied').length,
        }
      } catch (error) {
        this.setError('operations', error)
        throw error
      } finally {
        this.setLoading('operations', false)
      }
    },
    // Finance
    async addExpense(payload) {
      const category = this.expenseCategories.find((item) => item.name === payload.category)
      if (!category) throw new Error(`Unknown expense category: ${payload.category}`)

      const result = await apiRequest('/expenses', {
        method: 'POST',
        body: {
          category_id: category.id,
          amount: Number(payload.amount),
          description: payload.title,
          vendor: payload.vendor || null,
          expense_date: payload.date || today,
          ai_categorized: !!payload.aiCategorized,
        },
      })
      this.expenses.unshift(mapExpense(result.data))
      await this.loadFinance()
      return result.data
    },
    async payDue(id, method) {
      const d = this.dues.find((x) => x.id === id)
      if (!d) return null
      const paymentMethod = normalizePaymentMethod(method)
      const result = await apiRequest(`/bills/${id}/pay`, {
        method: 'POST',
        body: {
          payment_method: paymentMethod,
          transaction_ref: `HAB-${Date.now()}-${id}`,
        },
      })
      d.status = 'paid'
      d.paidOn = today
      d.method = method
      this.collectionStats.collected += d.amount
      await this.loadFinance()
      return result.data
    },

    // Visitors
    async verifyVisitor(id, otp) {
      const v = this.visitors.find((x) => x.id === id)
      if (!v) return false
      try {
        const result = await apiRequest(`/visitor-passes/${id}/verify-otp`, {
          method: 'POST',
          body: { otp_code: otp },
        })
        Object.assign(v, mapVisitorPass(result.data))
        return true
      } catch (error) {
        this.setError('security', error)
        return false
      }
    },
    async visitorInside(id) {
      const v = this.visitors.find((x) => x.id === id)
      if (!v) return
      const result = await apiRequest(`/visitor-passes/${id}/mark-inside`, { method: 'PATCH' })
      Object.assign(v, mapVisitorPass(result.data))
    },
    async addVisitor(payload) {
      const result = await apiRequest('/visitor-passes/walk-in', {
        method: 'POST',
        body: {
          flat_number: payload.flat,
          visitor_name: payload.name,
          purpose: payload.purpose,
        },
      })
      this.visitors.unshift(mapVisitorPass(result.data))
      return result.data
    },
    async addPreApproval(payload) {
      const result = await apiRequest('/visitor-passes', {
        method: 'POST',
        body: {
          visitor_name: payload.name,
          purpose: payload.purpose,
          recurring: !!payload.recurring,
          visit_date: payload.recurring ? undefined : `${payload.validUntil}T10:00:00`,
          valid_until: payload.recurring ? payload.validUntil : undefined,
        },
      })
      const visitor = mapVisitorPass(result.data)
      this.visitors.unshift(visitor)
      this.preApprovals.unshift(mapPreApproval(visitor))
      return result.data
    },
    async addCourier(payload) {
      const result = await apiRequest('/couriers', {
        method: 'POST',
        body: {
          flat_number: payload.flat,
          courier_partner: payload.company,
        },
      })
      this.couriers.unshift(mapCourier(result.data))
      return result.data
    },
    async collectCourier(id) {
      const c = this.couriers.find((x) => x.id === id)
      if (!c) return
      const result = await apiRequest(`/couriers/${id}/collect`, { method: 'PATCH' })
      Object.assign(c, mapCourier(result.data))
    },

    // Complaints
    async addComplaint(payload) {
      const category = this.complaintCategoryLookups.find((item) => item.name === payload.category)
      if (!category) throw new Error(`Unknown complaint category: ${payload.category}`)
      const result = await apiRequest('/complaints', {
        method: 'POST',
        body: {
          category_id: category.id,
          title: payload.title,
          description: payload.description || '',
          priority: payload.priority || 'medium',
        },
      })
      this.complaints.unshift(mapComplaint(result.data))
      return result.data
    },
    async updateComplaint(id, { status, remarks }) {
      const c = this.complaints.find((x) => x.id === id)
      if (!c) return
      const result = await apiRequest(`/complaints/${id}`, {
        method: 'PATCH',
        body: { status, remarks },
      })
      Object.assign(c, mapComplaint(result.data))
    },

    // Community
    async addAnnouncement(payload) {
      const result = await apiRequest('/announcements', {
        method: 'POST',
        body: {
          title: payload.title,
          body: payload.body,
          pinned: !!payload.pinned,
        },
      })
      this.announcements.unshift(mapAnnouncement(result.data))
      return result.data
    },
    async updateAnnouncement(id, payload) {
      const item = this.announcements.find((announcement) => announcement.id === id)
      if (!item) return null
      const result = await apiRequest(`/announcements/${id}`, {
        method: 'PATCH',
        body: payload,
      })
      Object.assign(item, mapAnnouncement(result.data))
      return result.data
    },
    async deleteAnnouncement(id) {
      await apiRequest(`/announcements/${id}`, { method: 'DELETE' })
      this.announcements = this.announcements.filter((announcement) => announcement.id !== id)
    },
    async uploadDocument({ file, category }) {
      const form = new FormData()
      form.append('category', category)
      form.append('file', file)
      const result = await apiRequest('/documents', { method: 'POST', body: form })
      this.documents.unshift(mapDocument(result.data))
      return result.data
    },
    async downloadDocument(document) {
      return apiDownload(`/documents/${document.id}/download`)
    },
    async votePoll(pollId, optionId) {
      const p = this.polls.find((x) => x.id === pollId)
      if (!p || p.voted || p.status !== 'open') return null
      const result = await apiRequest(`/polls/${pollId}/vote`, {
        method: 'POST',
        body: { option_id: optionId },
      })
      Object.assign(p, mapPoll(result.data))
      return result.data
    },
    async addPoll(payload) {
      const result = await apiRequest('/polls', {
        method: 'POST',
        body: {
          question: payload.question,
          closes_on: payload.closes,
          options: payload.options,
        },
      })
      this.polls.unshift(mapPoll(result.data))
      return result.data
    },
    async closePoll(id) {
      const p = this.polls.find((poll) => poll.id === id)
      if (!p) return null
      const yesterday = new Date(Date.now() - 86400000).toISOString().slice(0, 10)
      const result = await apiRequest(`/polls/${id}`, {
        method: 'PATCH',
        body: { closes_on: yesterday },
      })
      Object.assign(p, mapPoll(result.data))
      return result.data
    },

    // Operations
    async toggleStaffPresent(id) {
      const m = this.staff.find((x) => x.id === id)
      if (!m) return null
      const result = await apiRequest(`/staff/${id}/toggle-present`, { method: 'PATCH' })
      Object.assign(m, mapStaff(result.data))
      return result.data
    },
    async addStaff(payload) {
      const result = await apiRequest('/staff', {
        method: 'POST',
        body: {
          name: payload.name,
          designation: payload.role,
          shift: payload.shift,
          phone: payload.phone || null,
        },
      })
      this.staff.push(mapStaff(result.data))
      return result.data
    },
    async updateMeter(id, curr) {
      const m = this.meters.find((x) => x.id === id)
      if (!m) return null
      const result = await apiRequest(`/utility-readings/${id}`, {
        method: 'PATCH',
        body: { current_reading: Number(curr) },
      })
      Object.assign(m, mapMeter(result.data))
      return result.data
    },
    async updateWorkProgress(id, progress) {
      const w = this.workItems.find((x) => x.id === id)
      if (!w) return null
      const result = await apiRequest(`/work-items/${id}/progress`, {
        method: 'PATCH',
        body: { progress_percent: Number(progress) },
      })
      Object.assign(w, mapWorkItem(result.data))
      return result.data
    },
    async updateSociety(payload) {
      const result = await apiRequest('/society', {
        method: 'PATCH',
        body: {
          name: payload.name,
          registration_no: payload.registration_no || null,
          address: payload.address || null,
          total_blocks: Number(payload.total_blocks || 1),
        },
      })
      this.admin.society = result.data
      this.society.name = result.data.name
      return result.data
    },
    async addFlat(payload) {
      const result = await apiRequest('/flats', {
        method: 'POST',
        body: {
          flat_number: payload.flat_number,
          block_name: payload.block_name || null,
          floor_no: payload.floor_no ? Number(payload.floor_no) : null,
          occupancy_status: payload.occupancy_status || 'vacant',
        },
      })
      this.admin.flats.push(result.data)
      this.society.flats = this.admin.flats.length
      this.society.occupied = this.admin.flats.filter((flat) => flat.occupancy_status === 'occupied').length
      return result.data
    },
    async addUser(payload) {
      const result = await apiRequest('/users', {
        method: 'POST',
        body: {
          name: payload.name,
          email: payload.email,
          phone: payload.phone || null,
          role: payload.role,
          flat_id: payload.role === ROLES.RESIDENT ? Number(payload.flat_id) : null,
          ownership_type: payload.ownership_type || 'owner',
        },
      })
      this.admin.users.push(result.data)
      await this.loadOperations()
      return result.data
    },
    async updateUserStatus(id, status) {
      const user = this.admin.users.find((item) => item.user_id === id)
      if (!user) return null
      const result = await apiRequest(`/users/${id}`, {
        method: 'PATCH',
        body: { status },
      })
      Object.assign(user, result.data)
      return result.data
    },
  },
})

function mapExpense(expense) {
  return {
    id: expense.expense_id,
    date: expense.expense_date,
    title: expense.description,
    category: expense.category_name,
    categoryId: expense.category_id,
    vendor: expense.vendor || 'Unspecified',
    amount: Number(expense.amount),
    aiCategorized: !!expense.ai_categorized,
    flagged: Number(expense.amount) > 50000,
  }
}

function mapBill(bill) {
  return {
    id: bill.bill_id,
    month: bill.bill_month,
    amount: Number(bill.amount),
    status: bill.status,
    dueDate: bill.due_date,
    paidOn: bill.paid_on,
    method: displayPaymentMethod(bill.payment_method),
  }
}

function normalizePaymentMethod(method) {
  return {
    UPI: 'upi',
    Card: 'card',
    'Net Banking': 'netbanking',
    Cash: 'cash',
  }[method] || 'upi'
}

function displayPaymentMethod(method) {
  return {
    upi: 'UPI',
    card: 'Card',
    netbanking: 'Net Banking',
    cash: 'Cash',
  }[method] || method
}

function mapVisitorPass(pass) {
  const code = pass.otp_code || pass.pass_code || ''
  return {
    id: pass.pass_id,
    name: pass.visitor_name,
    flat: pass.flat_number,
    purpose: pass.purpose || 'Personal',
    otp: code,
    code,
    status: pass.status,
    time: formatDateTime(pass.created_at),
    preApproved: pass.initiated_by_role !== 'security',
    recurring: pass.pass_type === 'recurring',
    validUntil: pass.valid_until,
  }
}

function mapPreApproval(pass) {
  return {
    id: pass.id,
    name: pass.name,
    purpose: pass.purpose,
    validUntil: pass.validUntil || pass.time,
    recurring: pass.recurring,
    code: pass.code || pass.otp || 'Shared after creation',
  }
}

function mapCourier(courier) {
  return {
    id: courier.courier_id,
    company: courier.courier_partner,
    flat: courier.flat_number,
    status: courier.status,
    time: formatDateTime(courier.received_at),
    trackingNumber: courier.tracking_number,
  }
}

function mapComplaint(complaint) {
  return {
    id: complaint.complaint_id,
    title: complaint.title,
    category: complaint.category_name,
    flat: complaint.flat_number,
    status: complaint.status,
    priority: complaint.priority,
    created: String(complaint.created_at || '').slice(0, 10),
    assignee: complaint.assigned_vendor,
    remarks: complaint.latest_remarks || '',
    aiRouted: !!complaint.ai_routed,
    description: complaint.description,
  }
}

function mapAnnouncement(announcement) {
  return {
    id: announcement.announcement_id,
    title: announcement.title,
    body: announcement.body,
    date: String(announcement.created_at || '').slice(0, 10),
    pinned: !!announcement.pinned,
    author: announcement.author || 'Society office',
  }
}

function mapDocument(document) {
  return {
    id: document.document_id,
    name: document.name,
    type: document.file_type,
    size: document.size_kb ? `${document.size_kb} KB` : 'Stored file',
    date: String(document.created_at || '').slice(0, 10),
    category: document.category,
  }
}

function mapPoll(poll) {
  return {
    id: poll.poll_id,
    question: poll.question,
    closes: poll.closes_on,
    status: poll.status,
    voted: !!poll.voted,
    options: (poll.options || []).map((option) => ({
      optionId: option.option_id,
      text: option.text,
      votes: option.votes || 0,
    })),
  }
}

function mapStaff(staff) {
  return {
    id: staff.staff_id,
    name: staff.name,
    role: staff.designation,
    shift: staff.shift,
    present: !!staff.present,
    phone: staff.phone || '',
  }
}

function mapMeter(meter) {
  return {
    id: meter.reading_id,
    block: meter.block_label,
    unit: meter.unit,
    prev: Number(meter.previous_reading),
    curr: Number(meter.current_reading),
    month: meter.reading_month,
    consumption: Number(meter.consumption),
  }
}

function mapWorkItem(item) {
  return {
    id: item.work_item_id,
    title: item.title,
    vendorId: item.vendor_id,
    vendor: item.vendor_name || 'Unassigned vendor',
    progress: Number(item.progress_percent),
    due: item.due_date,
    status: item.status,
  }
}

function mapVendor(vendor) {
  return {
    id: vendor.vendor_id,
    name: vendor.company_name,
    serviceType: vendor.service_type,
    phone: vendor.phone,
  }
}

function formatDateTime(value) {
  if (!value) return 'Just now'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  return date.toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}
