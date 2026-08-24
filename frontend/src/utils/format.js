export function inr(n) {
  return '₹' + Number(n || 0).toLocaleString('en-IN')
}
export function inrShort(n) {
  n = Number(n || 0)
  if (n >= 10000000) return '₹' + (n / 10000000).toFixed(2) + ' Cr'
  if (n >= 100000) return '₹' + (n / 100000).toFixed(2) + ' L'
  if (n >= 1000) return '₹' + (n / 1000).toFixed(1) + 'K'
  return '₹' + n
}

/** "August 2026" for the given date (default: today). Screens used to hardcode
 *  a month, which silently went stale — the reports and finance headers now
 *  follow the calendar. */
export function monthLabel(date = new Date()) {
  return date.toLocaleString('en-IN', { month: 'long', year: 'numeric' })
}
