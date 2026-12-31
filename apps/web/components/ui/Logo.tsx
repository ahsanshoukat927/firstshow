/** The ticket mark and the "FirstShow" wordmark. */
export function Logo() {
  return (
    <span className="inline-flex items-center gap-2 font-display text-[20px] leading-[normal] font-bold text-text">
      <svg aria-hidden="true" className="shrink-0 fill-amber" width="30" height="22" viewBox="0 0 32 24">
        <path
          fillRule="evenodd"
          d="M4 0h24a4 4 0 0 1 4 4v4.5a3.5 3.5 0 0 0 0 7V20a4 4 0 0 1-4 4H4a4 4 0 0 1-4-4v-4.5a3.5 3.5 0 0 0 0-7V4a4 4 0 0 1 4-4zM13 6.5v11l9-5.5z"
        />
      </svg>
      {/* The brand name keeps its order in right-to-left pages. */}
      <span dir="ltr">
        First<b className="text-amber">Show</b>
      </span>
    </span>
  );
}
