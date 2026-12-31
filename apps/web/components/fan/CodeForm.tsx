"use client";

import { useTranslations } from "next-intl";
import { type SubmitEvent, useId, useState, useTransition } from "react";

import { sendCode } from "@/lib/actions";
import type { ContactKind, Problem } from "@/lib/session";

import { Button } from "../ui/Button";
import { CodeInput } from "../ui/CodeInput";
import { Input } from "../ui/Input";
import { useToast } from "../ui/Toast";

type CodeFormProps = {
  /** The first is asked for. With two, the fan can switch. */
  kinds: ContactKind[];
  /** Checks the code. Goes to another page if it is right. */
  onCheck: (contact: string, code: string, next: string) => Promise<Problem | undefined>;
  next: string;
  submitLabel: string;
};

const textLink =
  "inline-flex min-h-touch-min cursor-pointer items-center text-amber underline hover:text-amber-hover disabled:cursor-not-allowed disabled:opacity-50";

/** Asks for a phone number or email address, sends it a code, then checks the code. */
export function CodeForm({ kinds, onCheck, next, submitLabel }: CodeFormProps) {
  const t = useTranslations("SignIn");
  const toast = useToast();
  const sentId = useId();
  const [kind, setKind] = useState(kinds[0]);
  const [contact, setContact] = useState("");
  const [sent, setSent] = useState(false);
  const [code, setCode] = useState("");
  const [problem, setProblem] = useState<Problem>();
  const [pending, startTransition] = useTransition();
  const isPhone = kind === "phone";

  const changeContact = (value: string, newKind = kind) => {
    setKind(newKind);
    setContact(value);
    setSent(false);
    setCode("");
    setProblem(undefined);
  };

  const send = () =>
    startTransition(async () => {
      const result = await sendCode(contact);
      setProblem(result);
      if (result) return;
      if (sent) toast(t(isPhone ? "resentPhone" : "resentEmail"));
      setSent(true);
      setCode("");
    });

  const submit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (pending) return;
    if (!sent) return send();
    startTransition(async () => setProblem(await onCheck(contact, code, next)));
  };

  const message = problem && problemText(t, problem, kind);
  const other = kinds.find((k) => k !== kind);
  return (
    // "post" keeps the number out of the address bar if this is sent before the page is ready.
    <form method="post" onSubmit={submit} className="flex flex-col gap-5">
      <div className="flex flex-col">
        <Input
          key={kind}
          label={t(kind)}
          type={isPhone ? "tel" : "email"}
          autoComplete={isPhone ? "tel" : "email"}
          maxLength={254}
          required
          value={contact}
          readOnly={pending}
          onChange={(event) => changeContact(event.target.value)}
          hint={isPhone ? t("phoneHint") : undefined}
          error={sent ? undefined : message}
        />
        {other && (
          <button
            type="button"
            disabled={pending}
            onClick={() => changeContact("", other)}
            className={`${textLink} self-start text-body`}
          >
            {t(isPhone ? "useEmail" : "usePhone")}
          </button>
        )}
      </div>
      {!sent && (
        <Button type="submit" variant="outline" disabled={pending}>
          {t("send")}
        </Button>
      )}
      {sent && (
        <>
          <div>
            <p id={sentId} className="mb-3 text-body break-words text-text-muted">
              {t(isPhone ? "sentPhone" : "sentEmail", { contact })}
            </p>
            <CodeInput
              label={t("code")}
              value={code}
              onChange={setCode}
              describedBy={sentId}
              error={message}
              autoFocus
            />
            <div className="mt-1 text-small text-text-muted">
              {t.rich("lasts", {
                again: (words) => (
                  <button type="button" disabled={pending} onClick={send} className={textLink}>
                    {words}
                  </button>
                ),
              })}
              {problem?.code === "wrong_code" && <p>{t("problems.wrong_code_help")}</p>}
            </div>
          </div>
          <Button type="submit" disabled={pending || code.length < 6}>
            {submitLabel}
          </Button>
        </>
      )}
    </form>
  );
}

type Translate = ReturnType<typeof useTranslations<"SignIn">>;

function problemText(t: Translate, problem: Problem, kind: ContactKind) {
  const minutes = Math.max(1, Math.ceil((problem.retry_after ?? 0) / 60));
  switch (problem.code) {
    case "invalid_contact":
      return t(`problems.invalid_${kind}`);
    case "wrong_code":
      return t("problems.wrong_code", { tries: problem.tries_left ?? 0 });
    case "locked":
    case "too_many_codes":
      return t(`problems.${problem.code}`, { minutes });
    case "expired_code":
    case "not_sent":
    case "phone_has_account":
      return t(`problems.${problem.code}`);
    default:
      return t("problems.failed");
  }
}
