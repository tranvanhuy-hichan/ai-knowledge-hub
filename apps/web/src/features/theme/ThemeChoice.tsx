'use client';

import { Monitor, Moon, Sun } from 'lucide-react';
import { useState } from 'react';
import { applyChoice, readChoice, type ThemeChoice as Choice } from './theme';

const CHOICES = [
  { value: 'light', label: 'Sáng', icon: Sun },
  { value: 'dark', label: 'Tối', icon: Moon },
  { value: 'system', label: 'Theo máy', icon: Monitor },
] as const;

export function ThemeChoice() {
  const [choice, setChoice] = useState<Choice>(readChoice);

  function choose(next: Choice): void {
    applyChoice(next);
    setChoice(next);
  }

  return (
    <div className="theme-choice" role="group" aria-label="Giao diện">
      {CHOICES.map((item) => (
        <button key={item.value} type="button" aria-pressed={choice === item.value} onClick={() => choose(item.value)}>
          <item.icon size={14} />{item.label}
        </button>
      ))}
    </div>
  );
}
