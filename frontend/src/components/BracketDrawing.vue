<script setup lang="ts">
import { computed } from 'vue'

import type { components } from '../api/schema'
import {
  CARD_WIDTH,
  CHAMPION_WIDTH,
  canvasSize,
  columnX,
  connectorPath,
  layoutFor,
  matchCenterY,
  roundCount,
  roundName,
} from '../lib/bracket'
import MatchCard, { type MatchField } from './MatchCard.vue'

type Competition = components['schemas']['CompetitionDetail']
type Match = components['schemas']['MatchOut']

/** The bracket itself, at full size. Used by the pan/zoom canvas and by the image export. */
const props = defineProps<{ competition: Competition; editable: boolean }>()
const emit = defineEmits<{
  'change-match': [matchId: number, field: MatchField, value: string]
  'change-champion': [field: 'champion' | 'champion2', value: string]
  advance: [match: Match]
}>()

const layout = computed(() => layoutFor(props.competition.doubles))
const rounds = computed(() => roundCount(props.competition.size))
const size = computed(() => canvasSize(props.competition.size, layout.value))
const finalY = computed(() => matchCenterY(rounds.value - 1, 0, layout.value))
const championFields = computed(() =>
  props.competition.doubles ? (['champion', 'champion2'] as const) : (['champion'] as const),
)
</script>

<template>
  <div class="relative" :style="{ width: `${size.width}px`, height: `${size.height}px` }">
    <div
      v-for="round in rounds"
      :key="`label-${round}`"
      class="absolute top-0 text-center text-xs font-semibold tracking-wide text-muted uppercase"
      :style="{ left: `${columnX(round - 1)}px`, width: `${CARD_WIDTH}px` }"
    >
      {{ roundName(round - 1, rounds) }}
    </div>

    <!-- Plain SVG attributes (not CSS classes) so the lines survive the image export. -->
    <svg
      class="absolute inset-0 overflow-visible text-(--ui-border-accented)"
      :width="size.width"
      :height="size.height"
      aria-hidden="true"
    >
      <path
        v-for="match in competition.matches"
        :key="`line-${match.id}`"
        :d="connectorPath(match.round, match.position, rounds, layout)"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      />
    </svg>

    <div
      v-for="match in competition.matches"
      :key="match.id"
      class="absolute"
      :style="{
        left: `${columnX(match.round)}px`,
        top: `${matchCenterY(match.round, match.position, layout) - layout.cardHeight / 2}px`,
        width: `${CARD_WIDTH}px`,
        height: `${layout.cardHeight}px`,
      }"
    >
      <MatchCard
        :match="match"
        :editable="editable"
        :doubles="competition.doubles"
        @change="(field, value) => emit('change-match', match.id, field, value)"
        @advance="emit('advance', match)"
      />
    </div>

    <div
      class="absolute flex flex-col items-center gap-2 rounded-lg border-2 border-primary bg-default p-3 shadow-sm"
      data-testid="champion"
      :style="{
        left: `${columnX(rounds)}px`,
        top: `${finalY}px`,
        transform: 'translateY(-50%)',
        width: `${CHAMPION_WIDTH}px`,
      }"
    >
      <div
        class="flex items-center gap-1.5 text-xs font-semibold tracking-wide text-primary uppercase"
      >
        <UIcon name="i-lucide-trophy" class="size-4" />
        Champion
      </div>
      <template v-for="field in championFields" :key="field">
        <input
          v-if="editable"
          :value="competition[field]"
          maxlength="60"
          placeholder="Name"
          aria-label="Champion"
          class="bb-no-pan h-9 w-full rounded-md border border-default bg-elevated/50 px-2 text-center font-semibold text-highlighted outline-none placeholder:text-dimmed focus:border-primary"
          @input="emit('change-champion', field, ($event.target as HTMLInputElement).value)"
        />
        <div
          v-else
          class="flex h-7 max-w-full items-center truncate font-semibold"
          :class="competition[field] ? 'text-highlighted' : 'text-dimmed'"
        >
          {{ competition[field] || 'TBD' }}
        </div>
      </template>
    </div>
  </div>
</template>
