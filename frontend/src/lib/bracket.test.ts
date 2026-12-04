import { describe, expect, it } from 'vitest'

import {
  connectorPath,
  layoutFor,
  leadingSide,
  matchCenterY,
  nextSlot,
  roundCount,
  roundName,
} from './bracket'

const singles = layoutFor(false)

describe('roundName', () => {
  it('names the last rounds and counts the earlier ones', () => {
    const names = Array.from({ length: roundCount(32) }, (_, round) => roundName(round, 5))
    expect(names).toEqual(['Round of 32', 'Round of 16', 'Quarterfinals', 'Semifinals', 'Final'])
  })

  it('calls a two-player bracket a final', () => {
    expect(roundName(0, roundCount(2))).toBe('Final')
  })
})

describe('layout', () => {
  it.each([false, true])('centers each match between its feeders (doubles: %s)', (doubles) => {
    const layout = layoutFor(doubles)
    const feeders = (matchCenterY(0, 2, layout) + matchCenterY(0, 3, layout)) / 2
    expect(matchCenterY(1, 1, layout)).toBe(feeders)
  })

  it('gives doubles cards room for two names per side', () => {
    expect(layoutFor(true).cardHeight).toBeGreaterThan(layoutFor(false).cardHeight)
  })

  it('connects the final straight to the champion', () => {
    const path = connectorPath(2, 0, 3, singles)
    const y = String(matchCenterY(2, 0, singles))
    expect(path.split(' ').filter((_, i) => i === 2 || i === 6)).toEqual([y, y])
  })

  it('connects both feeder matches to the same point', () => {
    const end = (path: string) => path.split(' ').slice(-4).join(' ')
    expect(end(connectorPath(0, 0, 3, singles))).toBe(end(connectorPath(0, 1, 3, singles)))
  })
})

describe('leadingSide', () => {
  it.each([
    ['3', '1', 'a'],
    ['0', '2', 'b'],
    ['1 (4)', '1 (5)', 'b'],
    ['2 (3)', '1', 'a'],
    ['2', '2', null],
    ['1 (4)', '1 (4)', null],
    ['', '1', null],
    ['W', 'L', null],
  ])('%s vs %s → %s', (a, b, expected) => {
    expect(leadingSide(a, b)).toBe(expected)
  })
})

describe('nextSlot', () => {
  it('sends winners of a pair of matches to both sides of the same next match', () => {
    expect(nextSlot(0, 2, 3)).toEqual({ kind: 'match', round: 1, position: 1, side: 'a' })
    expect(nextSlot(0, 3, 3)).toEqual({ kind: 'match', round: 1, position: 1, side: 'b' })
  })

  it('sends the winner of the final to the champion', () => {
    expect(nextSlot(2, 0, 3)).toEqual({ kind: 'champion' })
  })
})
