/**
 * Optional Umami analytics, configured at build time. Without VITE_UMAMI_WEBSITE_ID
 * (the default for self-hosted instances) nothing is loaded or tracked.
 */

declare global {
  interface Window {
    umami?: { track: (event: string, data?: Record<string, unknown>) => void }
  }
}

export function loadAnalytics(): void {
  const websiteId = import.meta.env.VITE_UMAMI_WEBSITE_ID
  const src = import.meta.env.VITE_UMAMI_SCRIPT_URL
  if (!websiteId || !src) return
  const script = document.createElement('script')
  script.defer = true
  script.src = src
  script.dataset.websiteId = websiteId
  const domains = import.meta.env.VITE_UMAMI_DOMAINS
  if (domains) script.dataset.domains = domains
  document.head.appendChild(script)
}

export function track(event: string, data?: Record<string, unknown>): void {
  window.umami?.track(event, data)
}
