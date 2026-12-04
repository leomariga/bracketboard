import { expect, it } from 'vitest'

import { slugify } from './image'

it.each([
  ['Summer Cup 2027!', 'summer-cup-2027'],
  ['Copa São João', 'copa-sao-joao'],
  ['***', 'bracket'],
])('%s → %s', (title, expected) => {
  expect(slugify(title)).toBe(expected)
})
