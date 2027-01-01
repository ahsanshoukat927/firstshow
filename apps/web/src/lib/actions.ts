"use server";

import { redirect } from "next/navigation";

import type { Pledge } from "./api";
import { filmPath, safeNext, signInPath } from "./next-path";
import { callApi, endSession, type Format, type Problem, startSession } from "./session";

/** Each action returns what went wrong, or nothing if it worked. */
type Result = Promise<Problem | undefined>;

export async function sendCode(contact: string): Result {
  return (await callApi("POST", "/auth/codes", { contact })).problem;
}

export async function signIn(contact: string, code: string, next: string): Result {
  const { data, problem } = await callApi<{ token: string; expires_at: string }>(
    "POST",
    "/auth/sessions",
    { contact, code },
  );
  if (problem) return problem;
  await startSession(data);
  redirect(safeNext(next));
}

export async function addPhone(contact: string, code: string, next: string): Result {
  const { problem } = await callApi("POST", "/me/phone", { contact, code });
  if (problem?.code === "signed_out") redirect(signInPath("/add-phone"));
  if (problem && problem.code !== "already_has_phone") return problem;
  redirect(safeNext(next, "/account"));
}

export async function signOut() {
  await endSession();
  redirect("/");
}

/** `cityShown` is the city the fan came from: the film may not be open in the one they chose. */
export async function savePresave(
  film: string,
  cityShown: string,
  choices: { city: string; format: Format; alerts: boolean },
): Result {
  const { problem } = await callApi("POST", "/presaves", { film, ...choices });
  const city = encodeURIComponent(cityShown);
  const path = `/films/${encodeURIComponent(film)}`;
  if (problem?.code === "signed_out") redirect(signInPath(`${path}/pre-save?city=${city}`));
  if (problem) return problem;
  redirect(`${path}?city=${city}`);
}

export async function createPledge(
  film: string,
  city: string,
  showTime: string,
  seats: number,
): Result {
  const { data, problem } = await callApi<Pledge>("POST", "/pledges", {
    show_time: showTime,
    seats,
  });
  const here = filmPath(film, city, { page: "pledge", show: showTime });
  if (problem?.code === "signed_out") redirect(signInPath(here));
  // The page sends the fan on to the pledge they already have.
  if (problem?.code === "already_pledged") redirect(here);
  if (problem) return problem;
  redirect(`/pledges/${data.id}`);
}
