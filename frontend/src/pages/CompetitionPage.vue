<script setup lang="ts">
import type { DropdownMenuItem } from '@nuxt/ui'
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { api } from '../api/client'
import type { components } from '../api/schema'
import BracketCanvas from '../components/BracketCanvas.vue'
import BracketPicture from '../components/BracketPicture.vue'
import type { MatchField } from '../components/MatchCard.vue'
import RulesModal from '../components/RulesModal.vue'
import UnlockModal from '../components/UnlockModal.vue'
import { track } from '../lib/analytics'
import { nextSlot, leadingSide, roundCount } from '../lib/bracket'
import { downloadBlob, elementToPng, slugify } from '../lib/image'
import { forgetPassphrase, savePassphrase, savedPassphrase } from '../lib/passphrase'

type Competition = components['schemas']['CompetitionDetail']
type Match = components['schemas']['MatchOut']
type CompetitionField = 'title' | 'rules' | 'champion' | 'champion2'

const props = defineProps<{ publicId: string }>()

const router = useRouter()
const toast = useToast()

const competition = ref<Competition>()
const notFound = ref(false)
const passphrase = ref<string | null>(null)
const editing = computed(() => passphrase.value !== null)
const unlocking = ref(false)
const showingRules = ref(false)
const confirmingDelete = ref(false)
const pending = ref(0)
const failed = ref(false)

async function load() {
  const { data, response } = await api.GET('/api/competitions/{public_id}', {
    params: { path: { public_id: props.publicId } },
  })
  if (response.status === 404) notFound.value = true
  if (data) competition.value = data
}

// --- Saving: each box is saved on its own, shortly after the user stops typing. ---

const timers = new Map<string, ReturnType<typeof setTimeout>>()

function later(key: string, save: () => Promise<{ response: Response }>, delay = 500) {
  clearTimeout(timers.get(key))
  timers.set(
    key,
    setTimeout(async () => {
      timers.delete(key)
      pending.value++
      const { response } = await save()
      pending.value--
      failed.value = !response.ok
      if (response.status === 403) lock('The passphrase was changed or is no longer valid.')
    }, delay),
  )
}

const auth = () => ({ 'X-Passphrase': passphrase.value ?? '' })

function changeMatch(matchId: number, field: MatchField, value: string, delay?: number) {
  const match = competition.value?.matches.find((m) => m.id === matchId)
  if (!match) return
  match[field] = value
  later(
    `match-${matchId}-${field}`,
    () =>
      api.PATCH('/api/competitions/{public_id}/matches/{match_id}', {
        params: { path: { public_id: props.publicId, match_id: matchId }, header: auth() },
        body: { [field]: value },
      }),
    delay,
  )
}

function changeCompetition(field: CompetitionField, value: string, delay?: number) {
  if (!competition.value) return
  competition.value[field] = value
  if (field === 'title' && !value.trim()) return
  later(
    `competition-${field}`,
    () =>
      api.PATCH('/api/competitions/{public_id}', {
        params: { path: { public_id: props.publicId }, header: auth() },
        body: { [field]: value },
      }),
    delay,
  )
}

/** Copy the winner's name(s) into their place in the next round, or into the champion box. */
function advance(match: Match) {
  const c = competition.value
  const winner = leadingSide(match.score_a, match.score_b)
  if (!c || !winner) return
  const names = [match[`name_${winner}`], match[`name_${winner}2`]]
  const slot = nextSlot(match.round, match.position, roundCount(c.size))
  if (slot.kind === 'champion') {
    changeCompetition('champion', names[0], 0)
    if (c.doubles) changeCompetition('champion2', names[1], 0)
    return
  }
  const next = c.matches.find((m) => m.round === slot.round && m.position === slot.position)
  if (!next) return
  changeMatch(next.id, `name_${slot.side}`, names[0], 0)
  if (c.doubles) changeMatch(next.id, `name_${slot.side}2`, names[1], 0)
}

// --- Editing access ---

function unlocked(value: string) {
  passphrase.value = value
  savePassphrase(props.publicId, value)
}

function lock(message?: string) {
  passphrase.value = null
  forgetPassphrase(props.publicId)
  if (message) toast.add({ title: message, color: 'warning' })
}

async function restoreAccess() {
  const saved = savedPassphrase(props.publicId)
  if (!saved) return
  const { response } = await api.POST('/api/competitions/{public_id}/unlock', {
    params: { path: { public_id: props.publicId } },
    body: { passphrase: saved },
  })
  if (response.status === 204) passphrase.value = saved
  else forgetPassphrase(props.publicId)
}

// --- Sharing ---

async function share() {
  const url = `${location.origin}/c/${props.publicId}`
  await navigator.clipboard.writeText(url)
  track('link_shared')
  toast.add({ title: 'Link copied', description: url, icon: 'i-lucide-check', color: 'success' })
}

// The image is taken from an off-screen copy of the bracket at full size.
const exporting = ref(false)
const picture = ref<HTMLElement>()

async function renderImage(): Promise<Blob> {
  exporting.value = true
  try {
    await nextTick()
    return await elementToPng(picture.value!)
  } finally {
    exporting.value = false
  }
}

async function downloadImage() {
  try {
    downloadBlob(await renderImage(), `${slugify(competition.value!.title)}.png`)
    track('image_downloaded')
  } catch {
    toast.add({ title: 'Could not create the image', color: 'error' })
  }
}

async function copyImage() {
  try {
    // The blob is passed as a promise so Safari keeps the click's clipboard permission.
    await navigator.clipboard.write([new ClipboardItem({ 'image/png': renderImage() })])
    track('image_copied')
    toast.add({ title: 'Image copied', icon: 'i-lucide-check', color: 'success' })
  } catch {
    toast.add({
      title: 'Could not copy the image',
      description: 'Your browser may not allow it. Try downloading it instead.',
      color: 'error',
    })
  }
}

const imageItems: DropdownMenuItem[] = [
  { label: 'Download PNG', icon: 'i-lucide-download', onSelect: downloadImage },
  { label: 'Copy image', icon: 'i-lucide-image', onSelect: copyImage },
]

async function remove() {
  const { response } = await api.DELETE('/api/competitions/{public_id}', {
    params: { path: { public_id: props.publicId }, header: auth() },
  })
  confirmingDelete.value = false
  if (!response.ok) {
    toast.add({ title: 'Could not delete the competition', color: 'error' })
    return
  }
  forgetPassphrase(props.publicId)
  toast.add({ title: 'Competition deleted' })
  router.push('/')
}

// Viewers see updates from the people editing without reloading.
let poll: ReturnType<typeof setInterval> | undefined

onMounted(async () => {
  await Promise.all([load(), restoreAccess()])
  poll = setInterval(() => !editing.value && !document.hidden && load(), 15000)
})

onBeforeUnmount(() => clearInterval(poll))
</script>

<template>
  <div class="flex h-dvh flex-col">
    <header class="flex h-14 shrink-0 items-center gap-2 border-b border-default px-3 sm:px-4">
      <UButton
        to="/"
        icon="i-lucide-arrow-left"
        color="neutral"
        variant="ghost"
        aria-label="All competitions"
      />

      <template v-if="competition">
        <input
          v-if="editing"
          :value="competition.title"
          maxlength="100"
          aria-label="Competition name"
          class="min-w-0 flex-1 rounded-md border border-transparent bg-transparent px-2 py-1 text-lg font-semibold text-highlighted outline-none hover:border-default focus:border-primary"
          @input="changeCompetition('title', ($event.target as HTMLInputElement).value)"
        />
        <h1 v-else class="min-w-0 flex-1 truncate px-2 text-lg font-semibold text-highlighted">
          {{ competition.title }}
        </h1>
        <UBadge
          color="neutral"
          variant="subtle"
          :label="`${competition.size} ${competition.doubles ? 'pairs' : 'participants'}`"
          class="hidden sm:inline-flex"
        />

        <span
          v-if="editing"
          class="hidden w-20 text-right text-xs text-muted sm:block"
          aria-live="polite"
        >
          <template v-if="pending">Saving…</template>
          <span v-else-if="failed" class="text-error">Not saved</span>
          <template v-else>Saved</template>
        </span>

        <UButton
          v-if="editing || competition.rules"
          icon="i-lucide-book-open"
          color="neutral"
          variant="ghost"
          aria-label="Rules"
          title="Rules"
          @click="showingRules = true"
        />
        <UDropdownMenu :items="imageItems">
          <UButton
            icon="i-lucide-image"
            color="neutral"
            variant="ghost"
            aria-label="Image"
            title="Save as image"
            :loading="exporting"
          />
        </UDropdownMenu>
        <UButton
          icon="i-lucide-link"
          color="neutral"
          variant="outline"
          aria-label="Share"
          @click="share"
        >
          <span class="hidden sm:inline">Share</span>
        </UButton>
        <template v-if="editing">
          <UButton
            icon="i-lucide-trash-2"
            color="error"
            variant="ghost"
            aria-label="Delete competition"
            @click="confirmingDelete = true"
          />
          <UButton icon="i-lucide-lock" label="Done" @click="lock()" />
        </template>
        <UButton v-else icon="i-lucide-pencil" label="Edit" @click="unlocking = true" />
      </template>
      <div v-else class="flex-1" />
      <UColorModeButton />
    </header>

    <main class="min-h-0 flex-1">
      <BracketCanvas
        v-if="competition"
        :competition="competition"
        :editable="editing"
        @change-match="changeMatch"
        @change-champion="changeCompetition"
        @advance="advance"
      />
      <div v-else-if="notFound" class="flex h-full flex-col items-center justify-center gap-4">
        <p class="text-muted">This competition does not exist or was deleted.</p>
        <UButton to="/" label="See all competitions" variant="soft" />
      </div>
    </main>

    <div v-if="exporting && competition" class="pointer-events-none fixed top-0 -left-[100000px]">
      <div ref="picture">
        <BracketPicture :competition="competition" />
      </div>
    </div>

    <UnlockModal v-model:open="unlocking" :public-id="publicId" @unlocked="unlocked" />

    <RulesModal
      v-if="competition"
      v-model:open="showingRules"
      :rules="competition.rules"
      :editable="editing"
      @save="(rules) => changeCompetition('rules', rules, 0)"
    />

    <UModal
      v-model:open="confirmingDelete"
      title="Delete this competition?"
      description="The bracket and all its results are removed for everyone. This cannot be undone."
    >
      <template #footer>
        <div class="flex w-full justify-end gap-2">
          <UButton
            color="neutral"
            variant="ghost"
            label="Cancel"
            @click="confirmingDelete = false"
          />
          <UButton color="error" label="Delete" @click="remove" />
        </div>
      </template>
    </UModal>
  </div>
</template>
