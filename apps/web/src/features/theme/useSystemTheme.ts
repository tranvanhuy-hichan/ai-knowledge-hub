'use client';

import { useEffect } from 'react';
import { applyChoice, readChoice } from './theme';

/** Follows the device when it changes between light and dark and the person has not picked one. */
export function useSystemTheme(): void {
  useEffect(() => {
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const follow = () => applyChoice(readChoice());
    media.addEventListener('change', follow);
    return () => media.removeEventListener('change', follow);
  }, []);
}
