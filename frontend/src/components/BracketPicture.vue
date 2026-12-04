<script setup lang="ts">
import type { components } from '../api/schema'
import AppLogo from './AppLogo.vue'
import BracketDrawing from './BracketDrawing.vue'

type Competition = components['schemas']['CompetitionDetail']

/** What the image export captures: the title, the whole bracket and a small footer. */
defineProps<{ competition: Competition }>()
</script>

<template>
  <div class="w-fit bg-default p-12">
    <div class="mb-10">
      <h1 class="text-3xl font-bold text-highlighted">{{ competition.title }}</h1>
      <p class="mt-1 text-muted">
        {{ competition.size }} {{ competition.doubles ? 'pairs' : 'participants' }}
      </p>
    </div>
    <BracketDrawing :competition="competition" :editable="false" />
    <div class="mt-10 flex justify-end opacity-70">
      <AppLogo />
    </div>
  </div>
</template>
