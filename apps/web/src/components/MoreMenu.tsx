'use client';

import { Ellipsis } from 'lucide-react';
import { useEffect, useState } from 'react';

/** The three dots: what is seldom needed. */
export function MoreMenu({ children }: { children: React.ReactNode }) {
  const [isOpen, setOpen] = useState(false);

  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent): void {
      if (event.key === 'Escape') {
        setOpen(false);
      }
    }
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, []);

  return (
    <div className="menu-wrap">
      <button type="button" className="btn sm icon-only" aria-label="Thêm thao tác" title="Thêm thao tác" aria-expanded={isOpen} onClick={() => setOpen(!isOpen)}>
        <Ellipsis size={18} />
      </button>
      {isOpen && <div className="menu-shade" onClick={() => setOpen(false)} />}
      {/* stays mounted: a confirmation opened from an item must survive the menu closing */}
      <div className="menu right more-menu" hidden={!isOpen} onClick={() => setOpen(false)}>{children}</div>
    </div>
  );
}
