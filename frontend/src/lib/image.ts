import { toBlob } from 'html-to-image'

/** A PNG of an element at its natural size (2x for sharp text), on the page background. */
export async function elementToPng(element: HTMLElement): Promise<Blob> {
  const background = getComputedStyle(document.body).backgroundColor
  const blob = await toBlob(element, { pixelRatio: 2, backgroundColor: background })
  if (!blob) throw new Error('Could not create the image')
  return blob
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

/** "Summer Cup 2027!" → "summer-cup-2027" */
export function slugify(text: string): string {
  return (
    text
      .normalize('NFKD')
      .replace(/[̀-ͯ]/g, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '') || 'bracket'
  )
}
