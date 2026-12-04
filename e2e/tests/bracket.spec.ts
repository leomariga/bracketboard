import { expect, test, type Page } from '@playwright/test'

async function createCompetition(
  page: Page,
  title: string,
  { doubles = false, size = 8, rules = '' } = {},
) {
  await page.goto('/')
  await page.getByRole('button', { name: 'New competition' }).click()
  await page.getByLabel('Name').fill(title)
  if (doubles) await page.getByText('Doubles').click()
  if (size !== 8) {
    await page.getByRole('combobox').click()
    await page.getByRole('option', { name: String(size), exact: true }).click()
  }
  await page.getByLabel('Passphrase').fill('open sesame')
  if (rules) await page.getByLabel('Rules').fill(rules)
  await page.getByRole('button', { name: 'Create' }).click()
  await expect(page).toHaveURL(/\/c\/[\w-]+$/)
}

test('create a bracket, play a match and share it read-only', async ({ page, browser }) => {
  await createCompetition(page, 'Office Cup', { rules: '**Best of 3.** Ties go to penalties.' })

  const bracket = page.getByTestId('bracket')
  await expect(bracket.getByText('Quarterfinals')).toBeVisible()
  await expect(bracket.getByLabel('Name')).toHaveCount(14) // 7 matches × 2

  // Fill the first match; the arrow copies the winner into the semifinal.
  await bracket.getByLabel('Name').nth(0).fill('Lions')
  await bracket.getByLabel('Name').nth(1).fill('Tigers')
  await bracket.getByLabel('Score').nth(0).fill('1 (4)')
  await bracket.getByLabel('Score').nth(1).fill('1 (3)')
  await bracket.getByRole('button', { name: 'Move the winner to the next round' }).click()
  await expect(bracket.getByLabel('Name').nth(8)).toHaveValue('Lions')
  await expect(page.getByText('Saved')).toBeVisible()
  await page.waitForTimeout(800)

  // Someone opening the shared link sees the results and the rules, but cannot edit.
  const viewer = await (await browser.newContext()).newPage()
  await viewer.goto(page.url())
  const viewerBracket = viewer.getByTestId('bracket')
  await expect(viewerBracket.getByText('Lions')).toHaveCount(2)
  await expect(viewerBracket.getByLabel('Name')).toHaveCount(0)
  await viewer.getByRole('button', { name: 'Rules' }).click()
  await expect(viewer.getByTestId('rules').locator('strong')).toHaveText('Best of 3.')

  // The competition is listed on the home page.
  await viewer.goto('/')
  await expect(viewer.getByTestId('competition-list').getByText('Office Cup')).toBeVisible()
})

test('doubles: the winning pair becomes champion, and the bracket exports as PNG', async ({
  page,
}) => {
  await createCompetition(page, 'Padel Night', { doubles: true, size: 2 })

  const bracket = page.getByTestId('bracket')
  const names = bracket.getByLabel('Name')
  await expect(names).toHaveCount(4) // 1 match × 2 pairs × 2 names
  await names.nth(0).fill('Ana')
  await names.nth(1).fill('Bia')
  await names.nth(2).fill('Caio')
  await names.nth(3).fill('Duda')
  await bracket.getByLabel('Score').nth(0).fill('6')
  await bracket.getByLabel('Score').nth(1).fill('4')
  await bracket.getByRole('button', { name: 'Move the winner to the next round' }).click()

  const champion = page.getByTestId('champion').getByLabel('Champion')
  await expect(champion.nth(0)).toHaveValue('Ana')
  await expect(champion.nth(1)).toHaveValue('Bia')

  await page.getByRole('button', { name: 'Image' }).click()
  const download = page.waitForEvent('download')
  await page.getByRole('menuitem', { name: 'Download PNG' }).click()
  expect((await download).suggestedFilename()).toBe('padel-night.png')
})

test('editing needs the passphrase, and the admin can delete', async ({ page, browser }) => {
  await createCompetition(page, 'Chess Club')
  const url = page.url()

  const other = await (await browser.newContext()).newPage()
  await other.goto(url)
  await other.getByRole('button', { name: 'Edit' }).click()
  await other.getByLabel('Passphrase').fill('wrong guess')
  await other.getByRole('button', { name: 'Unlock' }).click()
  await expect(other.getByText('Wrong passphrase')).toBeVisible()
  await other.getByLabel('Passphrase').fill('open sesame')
  await other.getByRole('button', { name: 'Unlock' }).click()
  await expect(other.getByTestId('bracket').getByLabel('Name').first()).toBeEditable()

  await other.goto('/admin')
  await other.getByLabel('Admin password').fill('e2e-admin-password')
  await other.getByRole('button', { name: 'Log in' }).click()
  await other.getByPlaceholder('Search by name or ID').fill('Chess')
  await other.getByRole('button', { name: 'Delete Chess Club' }).click()
  await other.getByRole('button', { name: 'Delete', exact: true }).click()
  await expect(other.getByTestId('admin-row')).toHaveCount(0)

  await other.goto(url)
  await expect(other.getByText('This competition does not exist')).toBeVisible()
})
