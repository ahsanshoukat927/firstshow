import { afterEach, beforeEach, expect, test, vi } from "vitest";

import { createPledge, savePresave, sendCode, signIn, signOut } from "./actions";
import { getMe } from "./session";

const jar = new Map<string, string>();
const setCookie = vi.fn((name: string, value: string, options: object) => {
  void options;
  jar.set(name, value);
});
let forwardedFor: string | null = null;

vi.mock("next/headers", () => ({
  cookies: async () => ({
    get: (name: string) => (jar.has(name) ? { value: jar.get(name) } : undefined),
    has: (name: string) => jar.has(name),
    set: setCookie,
  }),
  headers: async () => ({ get: () => forwardedFor }),
}));
vi.mock("next/navigation", () => ({
  redirect: (path: string) => {
    throw new Error(`redirect ${path}`);
  },
}));

const api = vi.fn<typeof fetch>();
const reply = (status: number, body?: object) =>
  api.mockResolvedValueOnce(new Response(body && JSON.stringify(body), { status }));
const sentHeaders = () => new Headers(api.mock.calls.at(-1)?.[1]?.headers);

beforeEach(() => {
  jar.clear();
  forwardedFor = null;
  vi.clearAllMocks();
  vi.stubGlobal("fetch", api);
});
afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

test("FR-AUTH-01: signing in keeps the token in a secure, HTTP-only cookie", async () => {
  reply(201, { token: "secret-token", expires_at: "2030-01-01T00:00:00Z" });
  await expect(signIn("07700 900123", "123456", "/account")).rejects.toThrow("redirect /account");
  expect(setCookie).toHaveBeenCalledWith("__Host-session", "secret-token", {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    expires: new Date("2030-01-01T00:00:00Z"),
  });
});

test("a wrong code sets no cookie and says how many tries are left", async () => {
  reply(400, { detail: { code: "wrong_code", tries_left: 2 } });
  expect(await signIn("07700 900123", "000000", "/")).toEqual({ code: "wrong_code", tries_left: 2 });
  expect(setCookie).not.toHaveBeenCalled();
});

test("signing in never sends the fan to another site", async () => {
  reply(201, { token: "t", expires_at: "2030-01-01T00:00:00Z" });
  await expect(signIn("07700 900123", "123456", "//evil.example")).rejects.toThrow(/^redirect \/$/);
});

test("signing out ends the session in the API and clears the cookie", async () => {
  jar.set("__Host-session", "old");
  reply(204);
  await expect(signOut()).rejects.toThrow("redirect /");
  expect(api.mock.calls[0][1]?.method).toBe("DELETE");
  expect(sentHeaders().get("Authorization")).toBe("Bearer old");
  expect(setCookie).toHaveBeenCalledWith("__Host-session", "", expect.objectContaining({ maxAge: 0 }));
});

test("signing out clears the cookie even if the API is down", async () => {
  jar.set("__Host-session", "old");
  api.mockRejectedValueOnce(new Error("down"));
  await expect(signOut()).rejects.toThrow("redirect /");
  expect(jar.get("__Host-session")).toBe("");
});

test("an ended session counts as signed out, but an API failure does not", async () => {
  expect(await getMe()).toBeNull();
  expect(api).not.toHaveBeenCalled();
  jar.set("__Host-session", "old");
  reply(401, { detail: { code: "signed_out" } });
  expect(await getMe()).toBeNull();
  reply(500, {});
  await expect(getMe()).rejects.toThrow();
});

test("after pre-saving for another city, goes back to the city the film is open in", async () => {
  reply(200, {});
  await expect(
    savePresave("film-one", "birmingham", { city: "london", format: "either", alerts: false }),
  ).rejects.toThrow("redirect /films/film-one?city=birmingham");
});

test("FR-PLG-02: a pledge leads to its own page, or to sign-in when signed out", async () => {
  reply(201, { id: "pledge-1" });
  const pledge = () => createPledge("film-one", "birmingham", "show-1", 2);
  await expect(pledge()).rejects.toThrow("redirect /pledges/pledge-1");
  const here = "/films/film-one/pledge?city=birmingham&show=show-1";
  reply(401, { detail: { code: "signed_out" } });
  await expect(pledge()).rejects.toThrow(`redirect /sign-in?next=${encodeURIComponent(here)}`);
  reply(409, { detail: { code: "show_closed" } });
  expect(await pledge()).toEqual({ code: "show_closed" });
});

test("passes on the address our proxy saw, only with the shared key", async () => {
  forwardedFor = "6.6.6.6, 203.0.113.7";
  reply(202, { kind: "phone" });
  await sendCode("07700 900123");
  expect(sentHeaders().has("X-Client-IP")).toBe(false);

  vi.stubEnv("WEB_API_KEY", "key");
  reply(202, { kind: "phone" });
  await sendCode("07700 900123");
  expect(sentHeaders().get("X-Client-IP")).toBe("203.0.113.7");
  expect(sentHeaders().get("X-Web-Key")).toBe("key");
});
