'use client';

import { Check } from 'lucide-react';
import { useState } from 'react';
import { KB_COLORS, type KbColor } from './colors';

/** Round swatches, sent with the surrounding form under `name`. */
export function ColorPicker({ name, initial }: { name: string; initial: KbColor }) {
  const [value, setValue] = useState(initial);
  return (
    <div className="swatches" role="group" aria-label="Màu">
      <input type="hidden" name={name} value={value} />
      {KB_COLORS.map((color) => (
        <button
          key={color.value} type="button" className="swatch" style={{ background: color.swatch }}
          aria-label={color.label} title={color.label} aria-pressed={color.value === value} onClick={() => setValue(color.value)}
        >
          {color.value === value && <Check size={16} />}
        </button>
      ))}
    </div>
  );
}
