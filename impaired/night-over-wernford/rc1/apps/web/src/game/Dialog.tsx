import { createContext, useContext, useEffect, useRef, type ReactNode } from 'react';

/**
 * Hot-seat "Hide & pass" (UX-HOTSEAT-03): while a hot-seat board is revealed, every dismissible
 * dialog carries the control itself, because a modal covers the header's copy. Null otherwise.
 */
export const HotseatHideContext = createContext<(() => void) | null>(null);

const FOCUSABLE = 'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

/**
 * Modal dialog: moves focus inside on open, traps Tab / Shift+Tab, closes on Escape when
 * `onClose` is given (the hot-seat cover passes none), and returns focus on close.
 */
export function Dialog({ label, className, boxClassName, onClose, children }: {
  label: string; className: string; boxClassName: string; onClose?: () => void; children: ReactNode;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const hotseatHide = useContext(HotseatHideContext);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    const root = ref.current;
    const focusables = () => [...(root?.querySelectorAll<HTMLElement>(FOCUSABLE) ?? [])];
    (focusables()[0] ?? root)?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (!root) return;
      if (e.key === 'Escape' && closeRef.current) { e.preventDefault(); closeRef.current(); return; }
      if (e.key !== 'Tab') return;
      const items = focusables();
      if (items.length === 0) { e.preventDefault(); root.focus(); return; }
      const first = items[0]!; const last = items[items.length - 1]!;
      const active = document.activeElement as HTMLElement | null;
      if (e.shiftKey && (active === first || !root.contains(active))) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && (active === last || !root.contains(active))) { e.preventDefault(); first.focus(); }
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('keydown', onKey);
      if (previous && previous.isConnected && typeof previous.focus === 'function') previous.focus();
    };
  }, []);
  return (
    <div className={className} role="dialog" aria-modal="true" aria-label={label} ref={ref} tabIndex={-1}>
      <div className={boxClassName}>
        {children}
        {hotseatHide && onClose && <div className="row hidepass"><button onClick={hotseatHide}>Hide &amp; pass</button><span className="muted">Covers the board for the next player.</span></div>}
      </div>
    </div>
  );
}
