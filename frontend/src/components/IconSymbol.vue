<script setup>
import { computed } from 'vue'
import {
  BadgeIndianRupee,
  Banknote,
  Bell,
  Bot,
  BrushCleaning,
  Building2,
  Camera,
  ChartColumn,
  ChartNoAxesColumn,
  ChevronRight,
  Circle,
  CircleCheck,
  ClipboardList,
  CreditCard,
  DoorOpen,
  Ellipsis,
  FileText,
  Folder,
  Hammer,
  HardHat,
  House,
  IndianRupee,
  Landmark,
  LayoutDashboard,
  Leaf,
  Megaphone,
  Menu,
  MessageCircle,
  NotebookPen,
  Package,
  Pin,
  ReceiptText,
  ScanLine,
  Send,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  User,
  UserRoundCheck,
  Users,
  Vote,
  WalletCards,
  Wrench,
  X,
  Zap,
} from '@lucide/vue'

const ICONS = {
  ai: Bot,
  announcement: Megaphone,
  assistant: Bot,
  bank: Landmark,
  bell: Bell,
  building: Building2,
  camera: Camera,
  chart: ChartNoAxesColumn,
  chat: MessageCircle,
  check: CircleCheck,
  chevron: ChevronRight,
  cleaning: BrushCleaning,
  close: X,
  committee: Landmark,
  complaint: Wrench,
  courier: Package,
  dashboard: LayoutDashboard,
  document: FileText,
  ellipsis: Ellipsis,
  expense: ReceiptText,
  finance: ChartColumn,
  folder: Folder,
  forecast: TrendingUp,
  guard: ShieldCheck,
  home: House,
  leaf: Leaf,
  maintenance: Hammer,
  menu: Menu,
  payment: CreditCard,
  pin: Pin,
  poll: Vote,
  receipt: ScanLine,
  resident: House,
  rupee: IndianRupee,
  secretary: ClipboardList,
  security: DoorOpen,
  send: Send,
  spark: Sparkles,
  staff: HardHat,
  success: CircleCheck,
  treasurer: BadgeIndianRupee,
  userCheck: UserRoundCheck,
  utility: Zap,
  visitor: User,
  visitors: Users,
  wallet: WalletCards,
  work: NotebookPen,
  cash: Banknote,
}

const props = defineProps({
  name: { type: String, default: 'circle' },
  size: { type: [Number, String], default: 20 },
  strokeWidth: { type: [Number, String], default: 2 },
  title: { type: String, default: '' },
})

const iconComponent = computed(() => ICONS[props.name] || Circle)
</script>

<template>
  <component
    :is="iconComponent"
    :size="size"
    :stroke-width="strokeWidth"
    :aria-hidden="title ? undefined : 'true'"
    :aria-label="title || undefined"
    focusable="false"
  />
</template>
