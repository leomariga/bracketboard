<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { api } from '../api/client'
import type { components } from '../api/schema'
import AppLogo from '../components/AppLogo.vue'
import HeroBracket from '../components/HeroBracket.vue'
import NewCompetitionModal from '../components/NewCompetitionModal.vue'
import { timeAgo } from '../lib/time'

type Summary = components['schemas']['CompetitionSummary']

const REPO_URL = 'https://github.com/leomariga/bracketboard'

const competitions = ref<Summary[]>()
const creating = ref(false)
const adminEnabled = ref(false)

onMounted(async () => {
  const [{ data }, { data: admin }] = await Promise.all([
    api.GET('/api/competitions'),
    api.GET('/api/admin'),
  ])
  competitions.value = data ?? []
  adminEnabled.value = admin?.enabled ?? false
})
</script>

<template>
  <div class="flex min-h-dvh flex-col">
    <header class="border-b border-default">
      <UContainer class="flex h-14 items-center justify-between">
        <AppLogo />
        <div class="flex items-center gap-1">
          <UButton :to="REPO_URL" target="_blank" color="neutral" variant="ghost" label="GitHub" />
          <UButton
            v-if="adminEnabled"
            to="/admin"
            icon="i-lucide-shield"
            color="neutral"
            variant="ghost"
            aria-label="Admin"
            title="Admin"
          />
          <UColorModeButton />
        </div>
      </UContainer>
    </header>

    <main class="flex-1">
      <UContainer class="grid items-center gap-12 py-16 sm:py-24 lg:grid-cols-[1fr_auto]">
        <div class="max-w-2xl">
          <UBadge color="neutral" variant="outline" label="Open source · Self-hostable" />
          <h1 class="mt-4 text-4xl font-bold tracking-tight text-highlighted sm:text-5xl">
            Knockout brackets, made simple.
          </h1>
          <p class="mt-4 text-lg text-muted">
            Create a bracket, fill in the names and scores, and share the link. Anyone can follow
            along; only people with the passphrase can edit.
          </p>
          <div class="mt-8 flex flex-wrap gap-3">
            <UButton
              size="lg"
              icon="i-lucide-plus"
              label="New competition"
              @click="creating = true"
            />
            <UButton
              size="lg"
              color="neutral"
              variant="outline"
              label="Host your own"
              :to="REPO_URL"
              target="_blank"
            />
          </div>
        </div>
        <HeroBracket class="hidden lg:block" />
      </UContainer>

      <UContainer class="pb-24">
        <div class="mb-4 flex items-baseline justify-between">
          <h2 class="text-lg font-semibold text-highlighted">Competitions</h2>
          <span v-if="competitions?.length" class="text-sm text-muted">
            {{ competitions.length }}
          </span>
        </div>

        <div v-if="!competitions" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <USkeleton v-for="n in 3" :key="n" class="h-28" />
        </div>

        <div
          v-else-if="!competitions.length"
          class="rounded-lg border border-dashed border-default px-6 py-12 text-center"
        >
          <p class="text-muted">No competitions yet.</p>
          <UButton
            class="mt-4"
            variant="soft"
            label="Create the first one"
            @click="creating = true"
          />
        </div>

        <div v-else class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" data-testid="competition-list">
          <RouterLink
            v-for="competition in competitions"
            :key="competition.public_id"
            :to="`/c/${competition.public_id}`"
            class="group rounded-lg border border-default bg-default p-5 transition hover:border-primary"
          >
            <h3 class="truncate font-semibold text-highlighted group-hover:text-primary">
              {{ competition.title }}
            </h3>
            <p class="mt-1 flex items-center gap-1.5 text-sm text-muted">
              <UIcon name="i-lucide-users" class="size-4" />
              {{ competition.size }} {{ competition.doubles ? 'pairs' : 'participants' }} · updated
              {{ timeAgo(new Date(competition.updated_at)) }}
            </p>
            <p class="mt-4 flex items-center gap-1.5 text-sm">
              <template v-if="competition.champion">
                <UIcon name="i-lucide-trophy" class="size-4 text-primary" />
                <span class="truncate font-medium text-highlighted">{{
                  competition.champion
                }}</span>
              </template>
              <span v-else class="text-dimmed">In progress</span>
            </p>
          </RouterLink>
        </div>
      </UContainer>
    </main>

    <footer class="border-t border-default">
      <UContainer class="flex h-14 items-center justify-between text-sm text-muted">
        <span>bracketboard · MIT License</span>
        <div class="flex gap-4">
          <a :href="REPO_URL" target="_blank" class="hover:text-highlighted">Source code</a>
        </div>
      </UContainer>
    </footer>

    <NewCompetitionModal v-model:open="creating" />
  </div>
</template>
