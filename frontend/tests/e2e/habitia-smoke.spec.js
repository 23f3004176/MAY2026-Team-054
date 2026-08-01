import { expect, test } from '@playwright/test'

const password = 'Habitia@123'
const accounts = {
  resident: 'resident@habitia.test',
  secretary: 'secretary@habitia.test',
  treasurer: 'treasurer@habitia.test',
  security: 'security@habitia.test',
  committee: 'committee@habitia.test',
}
const apiBaseUrl = process.env.VITE_API_BASE_URL || 'http://127.0.0.1:5001/api/v1'

async function login(page, role) {
  await page.goto('/login')
  await page.getByLabel('Email').fill(accounts[role])
  await page.getByLabel('Password').fill(password)
  await page.getByRole('button', { name: /Sign in as/i }).click()
  await expect(page).toHaveURL(/\/dashboard/)
}

async function logout(page) {
  await page.evaluate(() => window.localStorage.clear())
  await page.goto('/login')
  await expect(page).toHaveURL(/\/login/)
}

async function loginForApi(request, role) {
  const response = await request.post(`${apiBaseUrl}/auth/login`, {
    data: { email: accounts[role], password },
  })
  expect(response.ok()).toBeTruthy()
  const body = await response.json()
  return body.data.access_token
}

async function createOpenPoll(request) {
  const token = await loginForApi(request, 'secretary')
  const question = `E2E parking poll ${Date.now()}`
  const response = await request.post(`${apiBaseUrl}/polls`, {
    headers: { Authorization: `Bearer ${token}` },
    data: {
      question,
      closes_on: '2026-12-31',
      options: ['Approve weekend trial', 'Keep current rules'],
    },
  })
  expect(response.ok()).toBeTruthy()
  return question
}

test('all seeded roles can sign in', async ({ page }) => {
  for (const role of Object.keys(accounts)) {
    await login(page, role)
    await expect(page.locator('#main-content')).toBeVisible()
    await logout(page)
  }
})

test('resident payment, complaint, visitor, poll, and AI fallback smoke', async ({ page, request }) => {
  const pollQuestion = await createOpenPoll(request)

  await login(page, 'resident')

  await page.goto('/pay')
  await expect(page.getByRole('heading', { name: /Maintenance Bills/i })).toBeVisible()
  const payButtons = page.getByRole('button', { name: /Pay now/i })
  if (test.info().project.name === 'desktop-chromium' && await payButtons.count()) {
    await payButtons.first().click()
    await page.getByRole('button', { name: /Confirm .* payment/i }).click()
    await expect(page.getByRole('heading', { name: /Payment successful/i })).toBeVisible()
  }

  await page.goto('/complaints')
  await page.getByRole('button', { name: /Raise complaint/i }).click()
  await page.getByLabel('What is the issue?').fill(`E2E corridor light ${Date.now()}`)
  await page.getByRole('button', { name: /Submit complaint/i }).click()
  await expect(page.getByText(/Complaint submitted/i)).toBeVisible()

  await page.goto('/preapprove')
  await page.getByRole('button', { name: /Pre-approve/i }).click()
  await page.getByLabel('Visitor or group name').fill(`E2E Guest ${Date.now()}`)
  await page.getByLabel('Purpose').selectOption('Personal')
  await page.getByLabel('Valid until').fill('2026-12-31')
  await page.getByRole('button', { name: /Generate entry pass/i }).click()
  await expect(page.getByRole('status').filter({ hasText: /backend entry pass/i })).toBeVisible()

  await page.goto('/polls')
  const pollCard = page.locator('.poll-card').filter({ hasText: pollQuestion })
  await expect(pollCard).toBeVisible()
  await pollCard.locator('.poll-option:not([disabled])').first().click()
  await expect(pollCard.getByText(/You voted/i)).toBeVisible()

  await page.goto('/ai/chatbot')
  await page.getByLabel('Ask Habi').fill('What are my pending dues?')
  await page.getByRole('button', { name: /Send message/i }).click()
  await expect(page.locator('.msg.bot .bubble').filter({ hasText: /AI unavailable|pending maintenance|pending dues/i }).last()).toBeVisible()
})

test('treasurer records expense and secretary updates complaint/community/operations', async ({ page }) => {
  await login(page, 'treasurer')
  await page.goto('/expenses')
  await page.getByRole('button', { name: /Add expense|Record expense/i }).click()
  await page.getByLabel('Title').fill(`E2E diesel refill ${Date.now()}`)
  await page.getByLabel('Vendor').fill('IndianOil')
  await page.getByLabel('Amount').fill('1200')
  await page.getByRole('button', { name: /Save expense|Record expense/i }).click()
  await expect(page.getByRole('heading', { name: /Expense saved/i })).toBeVisible()
  await logout(page)

  await login(page, 'secretary')
  await page.goto('/announcements')
  await page.getByRole('button', { name: /Post/i }).click()
  await page.getByLabel('Title').fill(`E2E Notice ${Date.now()}`)
  await page.getByLabel('Message').fill('Smoke-test announcement published through the backend API.')
  await page.getByRole('button', { name: /Publish to residents/i }).click()
  await expect(page.getByRole('status').filter({ hasText: /Announcement published/i })).toBeVisible()

  await page.goto('/staff')
  if (!(await page.getByRole('button', { name: /Present|Absent/i }).first().isVisible().catch(() => false))) {
    await page.getByRole('button', { name: /Add staff/i }).click()
    await page.getByLabel('Name').fill(`E2E Staff ${Date.now()}`)
    await page.getByLabel('Phone').fill('9811100099')
    await page.getByRole('button', { name: /Add to roster/i }).click()
    await expect(page.getByRole('status').filter({ hasText: /added to the roster/i })).toBeVisible()
    await page.goto('/staff')
  }
  await page.waitForLoadState('networkidle')
  const attendanceButtons = page.getByRole('button', { name: /Present|Absent/i })
  if (await attendanceButtons.count()) {
    await attendanceButtons.first().click()
    await expect(page.getByText(/marked present|marked absent/i)).toBeVisible()
  }

  await page.goto('/utility')
  await page.waitForLoadState('networkidle')
  const updateButtons = page.getByRole('button', { name: /Update reading/i })
  if (await updateButtons.count()) {
    await updateButtons.first().click()
    const current = page.locator('input[type="number"]').first()
    const value = Number(await current.inputValue()) + 1
    await current.fill(String(value))
    await page.getByRole('button', { name: /Save/i }).click()
    await expect(page.getByText(/updated to/i)).toBeVisible()
  }
})

test('security verifies visitor queue and AI forecast loads without Gemini', async ({ page }) => {
  await login(page, 'security')
  await page.goto('/visitors')
  await expect(page.getByRole('heading', { name: /Visitor Verification/i })).toBeVisible()
  await logout(page)

  await login(page, 'committee')
  await page.goto('/ai/forecast')
  await expect(page.getByRole('heading', { name: /AI Cash Flow Forecast/i })).toBeVisible()
  await expect(page.getByRole('heading', { name: /projected closing/i })).toBeVisible()
})
