import type { Metadata } from "next";

import { ToastProvider } from "@/components/ui/Toast";

import { Showcase } from "./Showcase";

export const metadata: Metadata = { title: "Components", robots: { index: false } };

/** Every UI component in every state. Compare with design/system/components. */
export default function ComponentsPage() {
  return (
    <ToastProvider>
      <Showcase />
    </ToastProvider>
  );
}
