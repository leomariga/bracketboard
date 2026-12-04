<script setup lang="ts">
import Panzoom, { type PanzoomObject } from '@panzoom/panzoom'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

import type { components } from '../api/schema'
import { canvasSize, layoutFor } from '../lib/bracket'
import BracketDrawing from './BracketDrawing.vue'
import type { MatchField } from './MatchCard.vue'

type Competition = components['schemas']['CompetitionDetail']
type Match = components['schemas']['MatchOut']

const props = defineProps<{ competition: Competition; editable: boolean }>()
const emit = defineEmits<{
  'change-match': [matchId: number, field: MatchField, value: string]
  'change-champion': [field: 'champion' | 'champion2', value: string]
  advance: [match: Match]
}>()

const viewport = ref<HTMLElement>()
const canvas = ref<HTMLElement>()
let panzoom: PanzoomObject | undefined

const size = computed(() =>
  canvasSize(props.competition.size, layoutFor(props.competition.doubles)),
)

/**
 * Scale and offset that fit the bracket in the viewport, centered. Big brackets keep a
 * readable minimum scale and start at the top; the rest is reached by dragging.
 */
function fitView() {
  const margin = 32
  const { clientWidth: width, clientHeight: height } = viewport.value!
  const fitted = Math.min(
    (width - 2 * margin) / size.value.width,
    (height - 2 * margin) / size.value.height,
    1,
  )
  const scale = Math.max(fitted, 0.4)
  // With origin 0 0 the translation is in unscaled pixels.
  const x = Math.max(margin, (width - size.value.width * scale) / 2) / scale
  const y = Math.max(margin, (height - size.value.height * scale) / 2) / scale
  return { scale, x, y }
}

function fit() {
  const { scale, x, y } = fitView()
  panzoom?.zoom(scale, { animate: true })
  panzoom?.pan(x, y, { animate: true, force: true })
}

onMounted(() => {
  // Panzoom applies its start position after creation, so the fitted view is passed here.
  const { scale, x, y } = fitView()
  panzoom = Panzoom(canvas.value!, {
    canvas: true,
    origin: '0 0',
    startScale: scale,
    startX: x,
    startY: y,
    minScale: 0.1,
    maxScale: 2.5,
    step: 0.2,
    excludeClass: 'bb-no-pan',
    cursor: 'grab',
  })
  viewport.value!.addEventListener('wheel', panzoom.zoomWithWheel)
})

onBeforeUnmount(() => {
  viewport.value?.removeEventListener('wheel', panzoom!.zoomWithWheel)
  panzoom?.destroy()
})
</script>

<template>
  <div ref="viewport" class="relative h-full overflow-hidden bg-muted" data-testid="bracket">
    <div ref="canvas" class="w-fit">
      <BracketDrawing
        :competition="competition"
        :editable="editable"
        @change-match="(...args) => emit('change-match', ...args)"
        @change-champion="(...args) => emit('change-champion', ...args)"
        @advance="(match) => emit('advance', match)"
      />
    </div>

    <div
      class="absolute right-4 bottom-4 flex gap-1 rounded-lg border border-default bg-default p-1 shadow-sm"
    >
      <UButton
        icon="i-lucide-zoom-out"
        color="neutral"
        variant="ghost"
        aria-label="Zoom out"
        @click="panzoom?.zoomOut()"
      />
      <UButton
        icon="i-lucide-zoom-in"
        color="neutral"
        variant="ghost"
        aria-label="Zoom in"
        @click="panzoom?.zoomIn()"
      />
      <UButton
        icon="i-lucide-maximize"
        color="neutral"
        variant="ghost"
        aria-label="Fit to screen"
        @click="fit"
      />
    </div>
  </div>
</template>
