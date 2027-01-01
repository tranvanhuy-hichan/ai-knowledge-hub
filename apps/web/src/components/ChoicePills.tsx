'use client';

import { useState } from 'react';

export interface Choice { value: string; label: string }

/** One of a few options as pills, sent with the surrounding form under `name`. */
export function ChoicePills({ label, name, initial, choices }: {
  label: string; name: string; initial: string; choices: Choice[];
}) {
  const [value, setValue] = useState(initial);
  return (
    <div className="pills" role="group" aria-label={label}>
      <input type="hidden" name={name} value={value} />
      {choices.map((choice) => (
        <button key={choice.value} type="button" className="pill-choice" aria-pressed={choice.value === value} onClick={() => setValue(choice.value)}>
          {choice.label}
        </button>
      ))}
    </div>
  );
}
