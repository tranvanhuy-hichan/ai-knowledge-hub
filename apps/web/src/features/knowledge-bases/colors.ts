export type KbColor = 'violet' | 'blue' | 'teal' | 'green' | 'gold' | 'orange' | 'red' | 'pink';

/** `tile` is the class of the folder icon, `swatch` the solid colour shown when picking. */
export const KB_COLORS: { value: KbColor; label: string; tile: string; swatch: string }[] = [
  { value: 'violet', label: 'Tím', tile: 'av-0', swatch: '#5f42e7' },
  { value: 'blue', label: 'Xanh dương', tile: 'av-7', swatch: '#2d5fd0' },
  { value: 'teal', label: 'Xanh ngọc', tile: 'av-3', swatch: '#0d7e8d' },
  { value: 'green', label: 'Xanh lá', tile: 'av-2', swatch: '#0e7c49' },
  { value: 'gold', label: 'Vàng', tile: 'av-4', swatch: '#c98a00' },
  { value: 'orange', label: 'Cam', tile: 'av-1', swatch: '#d9601f' },
  { value: 'red', label: 'Đỏ', tile: 'av-red', swatch: '#db2626' },
  { value: 'pink', label: 'Hồng', tile: 'av-6', swatch: '#b7387a' },
];

export function kbColor(color: string): (typeof KB_COLORS)[number] {
  return KB_COLORS.find((item) => item.value === color) ?? KB_COLORS[0];
}

export function kbTile(color: string): string {
  return kbColor(color).tile;
}
