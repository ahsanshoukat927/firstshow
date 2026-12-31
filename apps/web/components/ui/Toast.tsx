"use client";

import {
  createContext,
  type ReactNode,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";

import { Icon } from "./Icon";

const VISIBLE_MS = 3000;

const ToastContext = createContext<((message: string) => void) | null>(null);

export function Toast({ children }: { children: ReactNode }) {
  return (
    <div className="flex max-w-[480px] items-center gap-2.5 rounded-lg bg-paper px-[18px] py-3 text-body leading-[1.4] font-semibold text-paper-ink shadow-toast">
      <Icon name="check" size={18} strokeWidth={2.5} />
      <span>{children}</span>
    </div>
  );
}

/** Holds the page's one live region. Wrap the page in it, then call `useToast()` inside. */
export function ToastProvider({ children }: { children: ReactNode }) {
  const [message, setMessage] = useState<string | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);

  const show = useCallback((next: string) => {
    clearTimeout(timer.current);
    setMessage(next);
    timer.current = setTimeout(() => setMessage(null), VISIBLE_MS);
  }, []);

  useEffect(() => () => clearTimeout(timer.current), []);

  return (
    <ToastContext value={show}>
      {children}
      <div
        role="status"
        aria-live="polite"
        className="pointer-events-none fixed inset-x-0 bottom-6 z-50 flex justify-center px-4"
      >
        {message && <Toast>{message}</Toast>}
      </div>
    </ToastContext>
  );
}

/** Returns a function that shows a short confirmation, such as "Invite link copied". */
export function useToast() {
  const show = useContext(ToastContext);
  if (!show) throw new Error("useToast needs a ToastProvider above it");
  return show;
}
