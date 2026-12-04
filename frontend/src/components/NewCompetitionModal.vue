<script setup lang="ts">
import type { FormError, FormSubmitEvent } from '@nuxt/ui'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { api } from '../api/client'
import { track } from '../lib/analytics'
import { SIZES } from '../lib/bracket'
import { savePassphrase } from '../lib/passphrase'

const open = defineModel<boolean>('open', { default: false })

const router = useRouter()
const toast = useToast()
const saving = ref(false)
const state = reactive({ title: '', size: 8, doubles: false, passphrase: '', rules: '' })
const sizeItems = SIZES.map((size) => ({ label: String(size), value: size }))
const formatItems = [
  { label: 'Singles', description: '1 vs 1', value: false },
  { label: 'Doubles', description: '2 vs 2', value: true },
]

function validate(s: typeof state): FormError[] {
  const errors: FormError[] = []
  if (!s.title.trim()) errors.push({ name: 'title', message: 'Give it a name' })
  if (s.passphrase.length < 4) errors.push({ name: 'passphrase', message: 'At least 4 characters' })
  return errors
}

async function submit(event: FormSubmitEvent<typeof state>) {
  saving.value = true
  const { data, error } = await api.POST('/api/competitions', { body: event.data })
  saving.value = false
  if (error || !data) {
    toast.add({ title: 'Could not create the competition', color: 'error' })
    return
  }
  savePassphrase(data.public_id, event.data.passphrase)
  track('competition_created', { size: data.size, doubles: data.doubles })
  open.value = false
  Object.assign(state, { title: '', size: 8, doubles: false, passphrase: '', rules: '' })
  router.push(`/c/${data.public_id}`)
}
</script>

<template>
  <UModal v-model:open="open" title="New competition" description="You can rename it later.">
    <template #body>
      <UForm
        id="new-competition"
        :state="state"
        :validate="validate"
        class="space-y-4"
        @submit="submit"
      >
        <UFormField label="Name" name="title">
          <UInput v-model="state.title" placeholder="Summer Cup 2027" class="w-full" autofocus />
        </UFormField>
        <div class="grid grid-cols-2 gap-4">
          <UFormField label="Format" name="doubles">
            <URadioGroup v-model="state.doubles" :items="formatItems" />
          </UFormField>
          <UFormField :label="state.doubles ? 'Pairs' : 'Participants'" name="size">
            <USelect v-model="state.size" :items="sizeItems" class="w-full" />
          </UFormField>
        </div>
        <UFormField
          label="Passphrase"
          name="passphrase"
          help="Anyone with the passphrase can edit. It cannot be recovered, so write it down."
        >
          <UInput v-model="state.passphrase" type="password" class="w-full" />
        </UFormField>
        <UFormField label="Rules" name="rules" hint="Optional" help="Text, a link, or Markdown.">
          <UTextarea
            v-model="state.rules"
            :rows="3"
            maxlength="10000"
            class="w-full"
            placeholder="Best of 3. Ties go to penalties."
          />
        </UFormField>
      </UForm>
    </template>
    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton color="neutral" variant="ghost" label="Cancel" @click="open = false" />
        <UButton type="submit" form="new-competition" label="Create" :loading="saving" />
      </div>
    </template>
  </UModal>
</template>
