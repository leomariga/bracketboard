/** Bracket geometry, labels and rules. Positions are in canvas pixels, before zoom. */

export const CARD_WIDTH = 248
export const COLUMN_GAP = 64
export const HEADER_HEIGHT = 48 // round names above the columns
export const CHAMPION_WIDTH = 220

export const SIZES = [2, 4, 8, 16, 32, 64]

export type Layout = { cardHeight: number; slotHeight: number }

/** Doubles show two names per side, so their cards are taller. */
export function layoutFor(doubles: boolean): Layout {
  return doubles ? { cardHeight: 156, slotHeight: 180 } : { cardHeight: 84, slotHeight: 108 }
}

export function roundCount(size: number): number {
  return Math.log2(size)
}

/** "Final", "Semifinals", "Quarterfinals", then "Round of 16", "Round of 32"... */
export function roundName(round: number, rounds: number): string {
  const fromEnd = rounds - 1 - round
  if (fromEnd === 0) return 'Final'
  if (fromEnd === 1) return 'Semifinals'
  if (fromEnd === 2) return 'Quarterfinals'
  return `Round of ${2 ** (fromEnd + 1)}`
}

export function columnX(round: number): number {
  return round * (CARD_WIDTH + COLUMN_GAP)
}

/** Vertical center of a match: centered between the two matches that feed it. */
export function matchCenterY(round: number, position: number, layout: Layout): number {
  return HEADER_HEIGHT + layout.slotHeight * 2 ** round * (position + 0.5)
}

export function canvasSize(size: number, layout: Layout): { width: number; height: number } {
  return {
    width: columnX(roundCount(size)) + CHAMPION_WIDTH,
    height: HEADER_HEIGHT + layout.slotHeight * (size / 2),
  }
}

/** SVG path from a match to the match its winner plays next, or from the final to the champion. */
export function connectorPath(
  round: number,
  position: number,
  rounds: number,
  layout: Layout,
): string {
  const x1 = columnX(round) + CARD_WIDTH
  const y1 = matchCenterY(round, position, layout)
  const x2 = columnX(round + 1)
  const isFinal = round === rounds - 1
  const y2 = isFinal ? y1 : matchCenterY(round + 1, Math.floor(position / 2), layout)
  const xm = x1 + COLUMN_GAP / 2
  return `M ${x1} ${y1} H ${xm} V ${y2} H ${x2}`
}

/** The numbers in a score: "2" → [2], "1 (4)" → [1, 4] (a tiebreak in parentheses). */
function scoreParts(score: string): number[] | null {
  const parts = score.match(/\d+/g)
  return parts ? parts.map(Number) : null
}

/**
 * Which side leads, comparing the scores and then any tiebreak in parentheses
 * ("1 (4)" vs "1 (5)" → b). Null when a score is missing or it is a draw.
 */
export function leadingSide(scoreA: string, scoreB: string): 'a' | 'b' | null {
  const a = scoreParts(scoreA)
  const b = scoreParts(scoreB)
  if (!a || !b) return null
  for (let i = 0; i < Math.max(a.length, b.length); i++) {
    const x = a[i] ?? 0
    const y = b[i] ?? 0
    if (x !== y) return x > y ? 'a' : 'b'
  }
  return null
}

/** Where the winner of a match goes: a side of a next-round match, or the champion box. */
export type NextSlot =
  { kind: 'match'; round: number; position: number; side: 'a' | 'b' } | { kind: 'champion' }

export function nextSlot(round: number, position: number, rounds: number): NextSlot {
  if (round === rounds - 1) return { kind: 'champion' }
  return {
    kind: 'match',
    round: round + 1,
    position: Math.floor(position / 2),
    side: position % 2 === 0 ? 'a' : 'b',
  }
}
