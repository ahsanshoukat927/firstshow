import { render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { expect, test } from "vitest";

import messages from "../../messages/en.json";
import HomePage from "./page";

test("home page shows the product name from the messages file", () => {
  render(
    <NextIntlClientProvider locale="en" messages={messages}>
      <HomePage />
    </NextIntlClientProvider>,
  );
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(messages.App.name);
});
