export type ThemeChoice = 'light' | 'dark' | 'system';

const KEY = 'kh-theme';

/** Runs in the head, before the first paint, so that a dark screen never flashes white. */
export const THEME_SCRIPT = `(function () {
  var choice = null;
  try { choice = localStorage.getItem('${KEY}'); } catch (error) {}
  var isDark = choice === 'dark' || (choice !== 'light' && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = isDark ? 'dark' : 'light';
})();`;

export function readChoice(): ThemeChoice {
  const saved = localStorage.getItem(KEY);
  if (saved === 'light' || saved === 'dark') {
    return saved;
  }
  return 'system';
}

export function applyChoice(choice: ThemeChoice): void {
  localStorage.setItem(KEY, choice);
  const isSystemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const isDark = choice === 'dark' || (choice === 'system' && isSystemDark);
  document.documentElement.dataset.theme = isDark ? 'dark' : 'light';
}
