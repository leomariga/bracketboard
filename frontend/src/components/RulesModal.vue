<script setup lang="ts">
import { computed, ref, watch } from 'vue'

import { renderMarkdown } from '../lib/markdown'

const props = defineProps<{ rules: string; editable: boolean }>()
const emit = defineEmits<{ save: [rules: string] }>()
const open = defineModel<boolean>('open', { default: false })

const draft = ref('')
const preview = ref(false)
watch(open, (isOpen) => {
  if (isOpen) {
    draft.value = props.rules
    preview.value = !props.editable
  }
})

const html = computed(() => renderMarkdown(props.editable ? draft.value : props.rules))

function save() {
  emit('save', draft.value)
  open.value = false
}
</script>

<template>
  <UModal v-model:open="open" title="Rules" :ui="{ content: 'sm:max-w-2xl' }">
    <template #body>
      <div v-if="editable" class="mb-3 flex gap-1">
        <UButton
          label="Write"
          size="sm"
          :variant="preview ? 'ghost' : 'soft'"
          color="neutral"
          @click="preview = false"
        />
        <UButton
          label="Preview"
          size="sm"
          :variant="preview ? 'soft' : 'ghost'"
          color="neutral"
          @click="preview = true"
        />
      </div>
      <UTextarea
        v-if="editable && !preview"
        v-model="draft"
        :rows="14"
        autoresize
        :maxrows="24"
        maxlength="10000"
        class="w-full"
        aria-label="Rules"
        placeholder="Write the rules here, or paste a link to them.&#10;&#10;Markdown works: **bold**, - lists, # headings, [links](https://…)"
      />
      <div
        v-else-if="(editable ? draft : rules).trim()"
        class="prose prose-sm max-w-none dark:prose-invert"
        data-testid="rules"
        v-html="html"
      />
      <p v-else class="text-muted">No rules yet.</p>
    </template>
    <template v-if="editable" #footer>
      <div class="flex w-full justify-end gap-2">
        <UButton color="neutral" variant="ghost" label="Cancel" @click="open = false" />
        <UButton label="Save rules" @click="save" />
      </div>
    </template>
  </UModal>
</template>
