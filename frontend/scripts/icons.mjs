// Writes src/icons.json with only the Lucide icons the app uses, so icons are bundled
// with the app instead of fetched from the Iconify API. Run `npm run icons` after adding one.
import { readFileSync, writeFileSync } from 'node:fs'

import { getIcons } from '@iconify/utils'

const names = [
  // Used by the app.
  'arrow-left',
  'check',
  'link',
  'lock',
  'lock-open',
  'maximize',
  'minus',
  'pencil',
  'plus',
  'trash-2',
  'trophy',
  'users',
  'zoom-in',
  'zoom-out',
  'loader-circle',
  // Defaults used by Nuxt UI components.
  'arrow-down',
  'arrow-up',
  'arrow-up-right',
  'check',
  'chevron-down',
  'chevron-left',
  'chevron-right',
  'chevron-up',
  'circle-alert',
  'circle-check',
  'circle-x',
  'copy',
  'copy-check',
  'ellipsis',
  'eye',
  'eye-off',
  'info',
  'moon',
  'search',
  'sun',
  'triangle-alert',
  'x',
]

const lucide = JSON.parse(
  readFileSync(new URL('../node_modules/@iconify-json/lucide/icons.json', import.meta.url)),
)
const missing = names.filter((name) => !lucide.icons[name] && !lucide.aliases?.[name])
if (missing.length) throw new Error(`Unknown Lucide icons: ${missing.join(', ')}`)
writeFileSync(
  new URL('../src/icons.json', import.meta.url),
  JSON.stringify(getIcons(lucide, [...new Set(names)])),
)
