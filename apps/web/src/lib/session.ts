/** The signed-in fan. Server only: the browser never sees the session token. */
import { cookies, headers } from "next/headers";

import { API_URL, type Pledge } from "./api";

// "__Host-" makes browsers insist on Secure, this exact host and no Domain.
const COOKIE = "__Host-session";
const COOKIE_OPTIONS = { httpOnly: true, secure: true, sameSite: "lax", path: "/" } as const;

export type ContactKind = "phone" | "email";
export type Format = "cinema" | "streaming" | "either";
export type Me = {
  name: string | null;
  phone_last3: string | null;
  email: string | null;
  phone_verified: boolean;
};
export type Presave = { city: string; format: Format; alerts: boolean };

export type Problem = {
  code:
    | "invalid_contact"
    | "wrong_code"
    | "expired_code"
    | "locked"
    | "too_many_codes"
    | "not_sent"
    | "phone_has_account"
    | "already_has_phone"
    | "signed_out"
    | "seat_limit"
    | "show_closed"
    | "already_pledged"
    | "not_found"
    | "card_saved"
    | "card_saving"
    | "card_not_available"
    | "pledge_closed"
    | "failed";
  tries_left?: number;
  /** Seconds. */
  retry_after?: number;
};

type Reply<T> = { data: T; problem?: undefined } | { data?: undefined; problem: Problem };

async function visitorHeaders(): Promise<Record<string, string>> {
  const key = process.env.WEB_API_KEY;
  // The last address is the one our own proxy added. A visitor can fake the ones before it.
  const ip = (await headers()).get("x-forwarded-for")?.split(",").at(-1)?.trim();
  return key && ip ? { "X-Client-IP": ip, "X-Web-Key": key } : {};
}

/** Calls the API as the signed-in fan. Never throws, and never logs what was sent. */
export async function callApi<T>(method: string, path: string, body?: object): Promise<Reply<T>> {
  const token = (await cookies()).get(COOKIE)?.value;
  try {
    const response = await fetch(new URL(`/v1${path}`, API_URL), {
      method,
      cache: "no-store",
      signal: AbortSignal.timeout(15_000),
      headers: {
        ...(await visitorHeaders()),
        ...(token && { Authorization: `Bearer ${token}` }),
        ...(body && { "Content-Type": "application/json" }),
      },
      body: body && JSON.stringify(body),
    });
    const data = response.status === 204 ? undefined : await response.json();
    if (response.ok) return { data };
    return { problem: typeof data?.detail?.code === "string" ? data.detail : { code: "failed" } };
  } catch {
    return { problem: { code: "failed" } };
  }
}

/** Whether there is a session cookie. The API decides if it is still valid. */
export const hasSession = async () => (await cookies()).has(COOKIE);

export async function startSession(session: { token: string; expires_at: string }) {
  (await cookies()).set(COOKIE, session.token, {
    ...COOKIE_OPTIONS,
    expires: new Date(session.expires_at),
  });
}

export async function endSession() {
  if (await hasSession()) await callApi("DELETE", "/auth/sessions/current");
  (await cookies()).set(COOKIE, "", { ...COOKIE_OPTIONS, maxAge: 0 });
}

/** Null when signed out. */
export async function getMe() {
  if (!(await hasSession())) return null;
  const { data, problem } = await callApi<Me>("GET", "/me");
  if (problem && problem.code !== "signed_out") throw new Error("Could not load the account");
  return data ?? null;
}

/** Null when signed out or not pre-saved. */
export async function getPresave(film: string) {
  if (!(await hasSession())) return null;
  return (await callApi<Presave>("GET", `/presaves/${encodeURIComponent(film)}`)).data ?? null;
}

async function findPledge(path: string) {
  const { data, problem } = await callApi<Pledge>("GET", path);
  if (problem && problem.code !== "not_found") throw new Error("Could not load the pledge");
  return data ?? null;
}

/** Null if it isn't this fan's pledge. */
export const getPledge = (id: string) => findPledge(`/pledges/${encodeURIComponent(id)}`);

/** The fan's live pledge for a show time, or null. */
export const getMyPledge = (showTime: string) =>
  findPledge(`/show-times/${encodeURIComponent(showTime)}/pledge`);

export async function getContactKinds() {
  const { data } = await callApi<{ contact_kinds: ContactKind[] }>("GET", "/auth/options");
  if (!data) throw new Error("Could not load the sign-in options");
  return data.contact_kinds;
}
