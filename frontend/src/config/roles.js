// User roles identified in the Habitia requirements (Milestone 1)
export const ROLES = {
  SECRETARY: 'secretary',
  TREASURER: 'treasurer',
  SECURITY: 'security',
  RESIDENT: 'resident',
  COMMITTEE: 'committee',
}

export const ROLE_META = {
  [ROLES.SECRETARY]: { label: 'Society Secretary', icon: 'secretary', desc: 'Administration & governance', name: 'Shantanu Koirala', flat: 'Office' },
  [ROLES.TREASURER]: { label: 'Cashier / Treasurer', icon: 'treasurer', desc: 'Financial operations', name: 'Meera Nair', flat: 'Office' },
  [ROLES.SECURITY]: { label: 'Security Guard', icon: 'guard', desc: 'Access & visitor control', name: 'Ramesh Yadav', flat: 'Gate 1' },
  [ROLES.RESIDENT]: { label: 'Resident', icon: 'resident', desc: 'Maintenance, complaints & visitors', name: 'Anita Sharma', flat: 'B-1204' },
  [ROLES.COMMITTEE]: { label: 'Committee Member', icon: 'committee', desc: 'Decision-making & oversight', name: 'Rajesh Gupta', flat: 'A-0902' },
}

// Navigation items. `roles` = which roles can see the item.
export const NAV_ITEMS = [
  { key: 'dashboard', to: '/dashboard', label: 'Home', icon: 'home', roles: 'all', primary: true },

  // Epic 1 — Financial Management
  { key: 'finance', to: '/finance', label: 'Finances', icon: 'finance', roles: [ROLES.SECRETARY, ROLES.TREASURER, ROLES.COMMITTEE], primary: true, group: 'Finance' },
  { key: 'expenses', to: '/expenses', label: 'Expenses', icon: 'expense', roles: [ROLES.TREASURER, ROLES.SECRETARY], group: 'Finance' },
  { key: 'pay', to: '/pay', label: 'Pay Bills', icon: 'payment', roles: [ROLES.RESIDENT], primary: true, group: 'Finance' },

  // Epic 2 — Security & Visitor Management
  { key: 'visitors', to: '/visitors', label: 'Visitors', icon: 'security', roles: [ROLES.SECURITY], primary: true, group: 'Security' },
  { key: 'courier', to: '/courier', label: 'Couriers', icon: 'courier', roles: [ROLES.SECURITY], group: 'Security' },
  { key: 'preapprove', to: '/preapprove', label: 'My Visitors', icon: 'visitor', roles: [ROLES.RESIDENT], primary: true, group: 'Security' },

  // Epic 3 — Complaint Management
  { key: 'complaints', to: '/complaints', label: 'Complaints', icon: 'complaint', roles: [ROLES.RESIDENT, ROLES.SECRETARY, ROLES.COMMITTEE], primary: true, group: 'Community' },

  // Epic 4 — Community Communication
  { key: 'announcements', to: '/announcements', label: 'Announcements', icon: 'announcement', roles: 'all', group: 'Community' },
  { key: 'documents', to: '/documents', label: 'Documents', icon: 'folder', roles: 'all', group: 'Community' },
  { key: 'polls', to: '/polls', label: 'Polls & Voting', icon: 'poll', roles: 'all', group: 'Community' },

  // Epic 5 — Society Operations
  { key: 'staff', to: '/staff', label: 'Staff', icon: 'staff', roles: [ROLES.SECRETARY], group: 'Operations' },
  { key: 'utility', to: '/utility', label: 'Utility Meters', icon: 'utility', roles: [ROLES.SECRETARY], group: 'Operations' },
  { key: 'work', to: '/work', label: 'Work Tracking', icon: 'work', roles: [ROLES.SECRETARY, ROLES.COMMITTEE], group: 'Operations' },
  { key: 'society-setup', to: '/society-setup', label: 'Society Setup', icon: 'building', roles: [ROLES.SECRETARY], group: 'Operations' },

  // Epic 6 — AI-Powered Features
  { key: 'chatbot', to: '/ai/chatbot', label: 'AI Assistant', icon: 'assistant', roles: 'all', primary: true, group: 'AI' },
  { key: 'receipt', to: '/ai/receipt', label: 'Receipt Scanner', icon: 'receipt', roles: [ROLES.TREASURER, ROLES.SECRETARY], group: 'AI' },
  { key: 'forecast', to: '/ai/forecast', label: 'Cash Forecast', icon: 'forecast', roles: [ROLES.TREASURER, ROLES.SECRETARY, ROLES.COMMITTEE], group: 'AI' },
  { key: 'reports', to: '/ai/reports', label: 'Reports & MoM', icon: 'document', roles: [ROLES.SECRETARY, ROLES.COMMITTEE], group: 'AI' },
]

export function navForRole(role) {
  return NAV_ITEMS.filter((i) => i.roles === 'all' || i.roles.includes(role))
}
