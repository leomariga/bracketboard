<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'

import { api } from '../api/client'
import type { components } from '../api/schema'
import AppLogo from '../components/AppLogo.vue'
import { timeAgo } from '../lib/time'

type Summary = components['schemas']['CompetitionSummary']

// The admin password is kept for this browser tab only.
const STORAGE_KEY = 'bracketboard:admin'
const CONFIRM_TEXT = 'DELETE ALL'

const toast = useToast()

const enabled = ref<boolean>()
const password = ref<string | null>(sessionStorage.getItem(STORAGE_KEY))
const login = reactive({ password: '' })
const loginForm = ref()
const competitions = ref<Summary[]>([])
const search = ref('')
const toDelete = ref<Summary | null>(null)
const deletingAll = ref(false)
const confirmation = ref('')

const auth = () => ({ 'X-Admin-Password': password.value ?? '' })

const filtered = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return competitions.value
  return competitions.value.filter(
    (c) => c.title.toLowerCase().includes(query) || c.public_id.toLowerCase().includes(query),
  )
})

async function load() {
  const { data, response } = await api.GET('/api/admin/competitions', {
    params: { header: auth() },
  })
  if (response.status === 403) return logout()
  competitions.value = data ?? []
}

async function submitLogin() {
  const { response } = await api.POST('/api/admin/login', {
    body: { password: login.password },
  })
  if (response.status !== 204) {
    loginForm.value?.setErrors([{ name: 'password', message: 'Wrong password' }])
    return
  }
  password.value = login.password
  sessionStorage.setItem(STORAGE_KEY, login.password)
  login.password = ''
  await load()
}

function logout() {
  password.value = null
  sessionStorage.removeItem(STORAGE_KEY)
  competitions.value = []
}

async function deleteOne() {
  const competition = toDelete.value!
  const { response } = await api.DELETE('/api/admin/competitions/{public_id}', {
    params: { path: { public_id: competition.public_id }, header: auth() },
  })
  toDelete.value = null
  if (!response.ok) {
    toast.add({ title: 'Could not delete the competition', color: 'error' })
    return
  }
  toast.add({ title: `Deleted “${competition.title}”` })
  await load()
}

async function deleteAll() {
  const { data, response } = await api.DELETE('/api/admin/competitions', {
    params: { header: auth() },
  })
  deletingAll.value = false
  confirmation.value = ''
  if (!response.ok) {
    toast.add({ title: 'Could not delete the competitions', color: 'error' })
    return
  }
  toast.add({ title: `Deleted ${data?.deleted ?? 0} competitions` })
  await load()
}

onMounted(async () => {
  const { data } = await api.GET('/api/admin')
  enabled.value = data?.enabled ?? false
  if (enabled.value && password.value) await load()
})
</script>

<template>
  <div class="flex min-h-dvh flex-col">
    <header class="border-b border-default">
      <UContainer class="flex h-14 items-center justify-between">
        <div class="flex items-center gap-3">
          <AppLogo />
          <UBadge color="neutral" variant="subtle" label="Admin" icon="i-lucide-shield" />
        </div>
        <div class="flex items-center gap-1">
          <UButton
            v-if="password"
            color="neutral"
            variant="ghost"
            icon="i-lucide-log-out"
            label="Log out"
            @click="logout"
          />
          <UColorModeButton />
        </div>
      </UContainer>
    </header>

    <main class="flex-1">
      <UContainer class="py-12">
        <div v-if="enabled === false" class="mx-auto max-w-md text-center">
          <h1 class="text-xl font-semibold text-highlighted">The admin page is disabled</h1>
          <p class="mt-2 text-muted">
            Set <code>ADMIN_PASSWORD</code> in the <code>.env</code> file and restart the app to
            enable it.
          </p>
        </div>

        <div v-else-if="enabled && !password" class="mx-auto max-w-sm">
          <h1 class="mb-6 text-xl font-semibold text-highlighted">Admin</h1>
          <UForm ref="loginForm" :state="login" class="space-y-4" @submit="submitLogin">
            <UFormField label="Admin password" name="password">
              <UInput v-model="login.password" type="password" class="w-full" autofocus />
            </UFormField>
            <UButton type="submit" label="Log in" block />
          </UForm>
        </div>

        <div v-else-if="enabled">
          <div class="mb-6 flex flex-wrap items-center justify-between gap-4">
            <h1 class="text-xl font-semibold text-highlighted">
              Competitions
              <span class="ml-1 text-base font-normal text-muted">{{ competitions.length }}</span>
            </h1>
            <UInput
              v-model="search"
              icon="i-lucide-search"
              placeholder="Search by name or ID"
              class="w-full sm:w-72"
            />
          </div>

          <div class="divide-y divide-default rounded-lg border border-default">
            <div
              v-for="competition in filtered"
              :key="competition.public_id"
              class="flex items-center gap-4 px-4 py-3"
              data-testid="admin-row"
            >
              <div class="min-w-0 flex-1">
                <RouterLink
                  :to="`/c/${competition.public_id}`"
                  class="block truncate font-medium text-highlighted hover:text-primary"
                >
                  {{ competition.title }}
                </RouterLink>
                <p class="text-sm text-muted">
                  <code>{{ competition.public_id }}</code> · {{ competition.size }}
                  {{ competition.doubles ? 'pairs' : 'participants' }} · updated
                  {{ timeAgo(new Date(competition.updated_at)) }}
                </p>
              </div>
              <UButton
                icon="i-lucide-trash-2"
                color="error"
                variant="ghost"
                :aria-label="`Delete ${competition.title}`"
                @click="toDelete = competition"
              />
            </div>
            <p v-if="!filtered.length" class="px-4 py-8 text-center text-muted">
              {{ competitions.length ? 'No competitions match the search.' : 'No competitions.' }}
            </p>
          </div>

          <div
            class="mt-12 flex flex-wrap items-center justify-between gap-4 rounded-lg border border-error/40 p-4"
          >
            <div>
              <h2 class="font-semibold text-highlighted">Delete all competitions</h2>
              <p class="text-sm text-muted">Removes every competition and result. No undo.</p>
            </div>
            <UButton
              color="error"
              variant="outline"
              label="Delete all"
              :disabled="!competitions.length"
              @click="deletingAll = true"
            />
          </div>
        </div>
      </UContainer>
    </main>

    <UModal
      :open="toDelete !== null"
      :title="`Delete “${toDelete?.title}”?`"
      description="The bracket and its results are removed for everyone. This cannot be undone."
      @update:open="(open) => !open && (toDelete = null)"
    >
      <template #footer>
        <div class="flex w-full justify-end gap-2">
          <UButton color="neutral" variant="ghost" label="Cancel" @click="toDelete = null" />
          <UButton color="error" label="Delete" @click="deleteOne" />
        </div>
      </template>
    </UModal>

    <UModal
      v-model:open="deletingAll"
      title="Delete all competitions?"
      :description="`All ${competitions.length} competitions are removed for everyone. This cannot be undone.`"
    >
      <template #body>
        <UFormField :label="`Type ${CONFIRM_TEXT} to confirm`">
          <UInput v-model="confirmation" class="w-full" aria-label="Confirmation" />
        </UFormField>
      </template>
      <template #footer>
        <div class="flex w-full justify-end gap-2">
          <UButton color="neutral" variant="ghost" label="Cancel" @click="deletingAll = false" />
          <UButton
            color="error"
            label="Delete all"
            :disabled="confirmation !== CONFIRM_TEXT"
            @click="deleteAll"
          />
        </div>
      </template>
    </UModal>
  </div>
</template>
