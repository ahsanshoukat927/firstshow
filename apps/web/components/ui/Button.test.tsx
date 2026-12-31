import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { Button } from "./Button";

afterEach(cleanup);

test("is a native button named by its label, and does not submit forms by default", () => {
  render(<Button>Save card and pledge</Button>);
  const button = screen.getByRole("button", { name: "Save card and pledge" });
  expect(button.tagName).toBe("BUTTON");
  expect(button.getAttribute("type")).toBe("button");
  button.focus();
  expect(document.activeElement).toBe(button);
});

test("can submit a form when asked to", () => {
  render(<Button type="submit">Send code</Button>);
  expect(screen.getByRole("button").getAttribute("type")).toBe("submit");
});

test("an icon-only button takes its name from aria-label", () => {
  render(
    <Button aria-label="Copy invite">
      <svg aria-hidden="true" />
    </Button>,
  );
  expect(screen.getByRole("button", { name: "Copy invite" })).toBeTruthy();
});

test("a disabled button cannot be pressed", () => {
  const onClick = vi.fn();
  render(
    <Button disabled onClick={onClick}>
      Book now
    </Button>,
  );
  const button = screen.getByRole<HTMLButtonElement>("button", { name: "Book now" });
  fireEvent.click(button);
  expect(button.disabled).toBe(true);
  expect(onClick).not.toHaveBeenCalled();
});

test("with href it is a link, not a button", () => {
  render(<Button href="/tickets">See ticket</Button>);
  const link = screen.getByRole("link", { name: "See ticket" });
  expect(link.getAttribute("href")).toBe("/tickets");
  expect(screen.queryByRole("button")).toBeNull();
});
