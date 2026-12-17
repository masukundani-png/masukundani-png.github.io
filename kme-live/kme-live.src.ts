/**
 * Sign-in and server storage for the KME Accounting page (a single HTML file, so no build of its own).
 * Built into /kme-live.js with:
 *   npx esbuild kme-live/kme-live.src.ts --bundle --format=iife --global-name=KmeLive --minify --outfile=kme-live.js
 * (run where @supabase/supabase-js is installed, for example inside the CRM repo).
 *
 * With /kme-config.js left empty it falls back to the demo sign-in in /kme-suite.js and nothing leaves the browser.
 * With a Supabase URL and anon (public) key in /kme-config.js it uses real accounts. Never put a service_role key there.
 */
import { createClient } from '@supabase/supabase-js'

interface User { email: string; name: string; role: string }
interface Suite {
  getUser(): User | null
  signIn(email: string, password: string): User | null
  signInDemo(): User
  signOut(): void
  onSessionChange(cb: () => void): () => void
  DEMO_ACCOUNTS: { email: string; password: string; role: string }[]
  SUITE_APPS: { key: string; name: string; short: string; href: string }[]
}
const w = window as unknown as { KmeSuite: Suite; KME_CONFIG?: { url?: string; anonKey?: string } }
const cfg = w.KME_CONFIG ?? {}
const client = cfg.url && cfg.anonKey ? createClient(cfg.url, cfg.anonKey, { auth: { persistSession: true, autoRefreshToken: true } }) : null

export const live = client !== null
export const DEMO_ACCOUNTS = w.KmeSuite.DEMO_ACCOUNTS
export const SUITE_APPS = w.KmeSuite.SUITE_APPS

let current: User | null = live ? null : w.KmeSuite.getUser()
let isReady = !live
const listeners = new Set<() => void>()
const emit = () => listeners.forEach((l) => l())
let resolveReady: () => void = () => {}
export const ready: Promise<void> = new Promise((r) => (resolveReady = r))
if (isReady) resolveReady()

async function profileFor(id: string, email: string): Promise<User | null> {
  if (!client) return null
  const { data, error } = await client.from('profiles').select('name,role').eq('id', id).maybeSingle()
  if (error || !data) return null // no profile row means no access
  return { email, name: String(data.name), role: String(data.role) }
}

if (client) {
  const apply = async (s: { user: { id: string; email?: string } } | null) => {
    current = s ? await profileFor(s.user.id, s.user.email ?? '') : null
    isReady = true
    resolveReady()
    emit()
  }
  void client.auth.getSession().then(({ data }) => apply(data.session))
  // Do not call Supabase from inside this callback; defer instead.
  client.auth.onAuthStateChange((_e, s) => void setTimeout(() => void apply(s), 0))
} else {
  w.KmeSuite.onSessionChange(() => {
    current = w.KmeSuite.getUser()
    emit()
  })
}

export const getUser = (): User | null => current
export const isLoaded = (): boolean => isReady
export function onSessionChange(cb: () => void): () => void {
  listeners.add(cb)
  return () => void listeners.delete(cb)
}

/** Resolves to an error message, or null when signed in. */
export async function signIn(email: string, password: string): Promise<string | null> {
  if (!client) return w.KmeSuite.signIn(email, password) ? null : 'That email and password do not match a demo account.'
  const { error } = await client.auth.signInWithPassword({ email: email.trim(), password })
  const msg = 'Wrong email or password, or your account has no access yet.'
  if (error) return msg
  for (let i = 0; i < 40 && !current; i++) await new Promise((r) => setTimeout(r, 100))
  if (!current) {
    await client.auth.signOut()
    return msg
  }
  return null
}
export const signInDemo = (): void => void w.KmeSuite.signInDemo()
export async function signOut(): Promise<void> {
  if (client) await client.auth.signOut()
  else w.KmeSuite.signOut()
}

export interface Books { data: Record<string, unknown>; version: number }
/** The saved books, or null when nothing has been saved yet. Throws on a database error. */
export async function loadBooks(): Promise<Books | null> {
  if (!client) return null
  const { data, error } = await client.from('books_docs').select('data,version').eq('id', 'company').maybeSingle()
  if (error) throw new Error(error.message)
  return data ? { data: data.data as Record<string, unknown>, version: Number(data.version) } : null
}
/** Version of the saved books only, used to notice that someone else saved. */
export async function booksVersion(): Promise<number | null> {
  if (!client) return null
  const { data, error } = await client.from('books_docs').select('version').eq('id', 'company').maybeSingle()
  if (error) throw new Error(error.message)
  return data ? Number(data.version) : null
}
export type SaveResult = { ok: true; version: number } | { ok: false; conflict: boolean; error: string }
/** Saves the books (Owner only). `version` is what was loaded, or 0 for the first save. */
export async function saveBooks(data: Record<string, unknown>, version: number, summary: Record<string, unknown>): Promise<SaveResult> {
  if (!client) return { ok: false, conflict: false, error: 'Not connected.' }
  const next = version + 1
  const res = version === 0
    ? await client.from('books_docs').insert({ id: 'company', data }).select('version')
    : await client.from('books_docs').update({ data, version: next }).eq('id', 'company').eq('version', version).select('version')
  if (res.error) {
    const conflict = /duplicate|Someone else saved/i.test(res.error.message)
    return { ok: false, conflict, error: conflict ? 'Someone else saved first.' : res.error.message }
  }
  if (!res.data?.length) {
    // Nothing matched: either another save got in first, or this account may not save (only the Owner can).
    const now = await booksVersion().catch(() => null)
    return now !== null && now !== version
      ? { ok: false, conflict: true, error: 'Someone else saved first.' }
      : { ok: false, conflict: false, error: 'Only the Owner can save the books.' }
  }
  // Annual totals for KME BI. A failure here does not undo the save.
  await client.from('books_summary').upsert({ id: 'company', data: summary })
  return { ok: true, version: Number(res.data[0].version) }
}
