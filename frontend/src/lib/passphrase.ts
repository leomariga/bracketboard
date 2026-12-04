/** Passphrases are remembered in this browser, per competition, after a successful unlock. */

const key = (publicId: string) => `bracketboard:passphrase:${publicId}`

export function savedPassphrase(publicId: string): string | null {
  return localStorage.getItem(key(publicId))
}

export function savePassphrase(publicId: string, passphrase: string): void {
  localStorage.setItem(key(publicId), passphrase)
}

export function forgetPassphrase(publicId: string): void {
  localStorage.removeItem(key(publicId))
}
