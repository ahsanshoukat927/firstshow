import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { useState } from "react";
import { afterEach, expect, test, vi } from "vitest";

import { Switch } from "./Switch";

afterEach(cleanup);

function StreamingAlert() {
  const [on, setOn] = useState(false);
  return <Switch label="Streaming alert" checked={on} onCheckedChange={setOn} />;
}

test("is a focusable button with the switch role and the setting's name", () => {
  render(<StreamingAlert />);
  const control = screen.getByRole("switch", { name: "Streaming alert" });
  // A native button, so browsers handle Space and Enter.
  expect(control.tagName).toBe("BUTTON");
  expect(control.getAttribute("type")).toBe("button");
  control.focus();
  expect(document.activeElement).toBe(control);
});

test("pressing it flips aria-checked", () => {
  render(<StreamingAlert />);
  const control = screen.getByRole("switch");
  expect(control.getAttribute("aria-checked")).toBe("false");
  fireEvent.click(control);
  expect(control.getAttribute("aria-checked")).toBe("true");
  fireEvent.click(control);
  expect(control.getAttribute("aria-checked")).toBe("false");
});

test("when disabled it stays focusable and says so, but does not change", () => {
  const onCheckedChange = vi.fn();
  render(<Switch label="Trailer views" checked disabled onCheckedChange={onCheckedChange} />);
  const control = screen.getByRole("switch", { name: "Trailer views" });
  expect(control.getAttribute("aria-disabled")).toBe("true");
  control.focus();
  expect(document.activeElement).toBe(control);
  fireEvent.click(control);
  expect(onCheckedChange).not.toHaveBeenCalled();
});
