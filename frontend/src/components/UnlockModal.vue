<script setup lang="ts">
import type { FormSubmitEvent } from '@nuxt/ui'
import { reactive, ref } from 'vue'

import { api } from '../api/client'

const props = defineProps<{ publicId: string }>()
const emit = defineEmits<{ unlocked: [passphrase: string] }>()
const open = defineModel<boolean>('open', { default: false })

const state = reactive({ passphrase: '' })
const form = ref()
const checking = ref(false)

async function submit(event: FormSubmitEvent<typeof state>) {
  checking.value = true
  const { response } = await api.POST('/api/competitions/{public_id}/unlock', {
    params: { path: { public_id: props.publicId } },
    body: { passphrase: event.data.passphrase },
  })
  checking.value = false
  if (response.status !== 204) {
    form.value?.setErrors([{ name: 'passphrase', message: 'Wrong passphrase' }])
    return
  }
  emit('unlocked', event.data.passphrase)
  state.passphrase = ''
  open.value = false
}
</script>

<template>
  <UModal
    v-model:open="open"
    title="Edit competition"
    description="Enter the passphrase chosen when it was created."
  >
    <template #body>
      <UForm id="unlock" ref="form" :state="state" @submit="submit">
        <UFormField label="Passphrase" name="passphrase">
          <UInput v-model="state.passphrase" type="password" class="w-full" autofocus />
        </UFormField>
      </UForm>
    </template>
    <template #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton color="neutral" variant="ghost" label="Cancel" @click="open = false" />
        <UButton
          type="submit"
          form="unlock"
          label="Unlock"
          icon="i-lucide-lock-open"
          :loading="checking"
        />
      </div>
    </template>
  </UModal>
</template>
