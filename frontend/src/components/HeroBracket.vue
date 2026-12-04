<script setup lang="ts">
import type { components } from '../api/schema'
import { canvasSize, layoutFor } from '../lib/bracket'
import BracketDrawing from './BracketDrawing.vue'

type Competition = components['schemas']['CompetitionDetail']

/** A sample bracket for the home page, drawn by the real bracket component, scaled down. */
const SCALE = 0.48

const results: [string, string, string, string][] = [
  ['Lions', '3', 'Tigers', '1'],
  ['Eagles', '0', 'Sharks', '2'],
  ['Wolves', '2 (4)', 'Bears', '2 (5)'],
  ['Falcons', '4', 'Hawks', '1'],
  ['Lions', '2', 'Sharks', '1'],
  ['Bears', '0', 'Falcons', '1'],
  ['Lions', '3', 'Falcons', '2'],
]
const positions = [
  [0, 0],
  [0, 1],
  [0, 2],
  [0, 3],
  [1, 0],
  [1, 1],
  [2, 0],
]

const sample: Competition = {
  public_id: 'sample',
  title: 'Sample',
  size: 8,
  doubles: false,
  rules: '',
  champion: 'Lions',
  champion2: '',
  created_at: '',
  updated_at: '',
  matches: results.map(([name_a, score_a, name_b, score_b], i) => ({
    id: i,
    round: positions[i][0],
    position: positions[i][1],
    name_a,
    name_a2: '',
    score_a,
    name_b,
    name_b2: '',
    score_b,
  })),
}

const size = canvasSize(sample.size, layoutFor(false))
</script>

<template>
  <div
    class="pointer-events-none rounded-xl border border-default bg-muted p-6 select-none"
    aria-hidden="true"
  >
    <div :style="{ width: `${size.width * SCALE}px`, height: `${size.height * SCALE}px` }">
      <div class="origin-top-left" :style="{ transform: `scale(${SCALE})` }">
        <BracketDrawing :competition="sample" :editable="false" />
      </div>
    </div>
  </div>
</template>
