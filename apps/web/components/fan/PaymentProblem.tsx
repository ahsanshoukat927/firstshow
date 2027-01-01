import { useTranslations } from "next-intl";

import messages from "../../messages/en.json";
import { Notice } from "../ui/Notice";

type Known = keyof typeof messages.Payment.problems;

/** Takes our own codes and Stripe's. Codes without their own words get the general ones. */
export function PaymentProblem({ code }: { code: string }) {
  const t = useTranslations("Payment.problems");
  return <Notice kind="danger">{t(t.has(code as Known) ? (code as Known) : "failed")}</Notice>;
}
