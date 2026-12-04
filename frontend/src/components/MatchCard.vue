<script setup lang="ts">
import { computed } from 'vue'

import type { components } from '../api/schema'
import { leadingSide } from '../lib/bracket'

type Match = components['schemas']['MatchOut']
export type MatchField = 'name_a' | 'name_a2' | 'score_a' | 'name_b' | 'name_b2' | 'score_b'

const props = defineProps<{ match: Match; editable: boolean; doubles: boolean }>()
const emit = defineEmits<{ change: [field: MatchField, value: string]; advance: [] }>()

const leader = computed(() => leadingSide(props.match.score_a, props.match.score_b))

const sides = computed(() =>
  (['a', 'b'] as const).map((side) => ({
    side,
    names: (props.doubles ? [`name_${side}`, `name_${side}2`] : [`name_${side}`]) as MatchField[],
    score: `score_${side}` as MatchField,
  })),
)

const nameBox = 'h-8 min-w-0 w-full rounded-md px-2 text-sm'
const inputBox =
  'bb-no-pan border border-default bg-elevated/50 text-highlighted outline-none placeholder:text-dimmed focus:border-primary'
</script>

<template>
  <div
    class="relative flex h-full flex-col justify-center gap-1.5 rounded-lg border border-default bg-default p-2 shadow-sm"
  >
    <div
      v-for="row in sides"
      :key="row.side"
      class="flex items-stretch gap-1.5"
      :data-side="row.side"
    >
      <div class="flex min-w-0 flex-1 flex-col gap-1">
        <template v-for="field in row.names" :key="field">
          <input
            v-if="editable"
            :value="match[field]"
            maxlength="60"
            placeholder="Name"
            aria-label="Name"
            :class="[nameBox, inputBox, leader === row.side && 'font-semibold']"
            @input="emit('change', field, ($event.target as HTMLInputElement).value)"
          />
          <div
            v-else
            class="flex items-center truncate bg-elevated/50"
            :class="[
              nameBox,
              match[field] ? 'text-highlighted' : 'text-dimmed',
              leader === row.side && 'font-semibold',
            ]"
          >
            {{ match[field] || 'TBD' }}
          </div>
        </template>
      </div>
      <input
        v-if="editable"
        :value="match[row.score]"
        maxlength="10"
        placeholder="–"
        aria-label="Score"
        class="w-11 rounded-md text-center text-sm font-semibold tabular-nums"
        :class="inputBox"
        @input="emit('change', row.score, ($event.target as HTMLInputElement).value)"
      />
      <div
        v-else
        class="flex w-11 items-center justify-center rounded-md text-sm font-semibold tabular-nums"
        :class="leader === row.side ? 'bg-primary text-inverted' : 'bg-elevated text-toned'"
      >
        {{ match[row.score] || '–' }}
      </div>
    </div>

    <UButton
      v-if="editable && leader"
      icon="i-lucide-arrow-right"
      size="xs"
      class="bb-no-pan absolute top-1/2 -right-3.5 -translate-y-1/2 rounded-full"
      aria-label="Move the winner to the next round"
      title="Move the winner to the next round"
      @click="emit('advance')"
    />
  </div>
</template>
