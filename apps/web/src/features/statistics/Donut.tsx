'use client';

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';
import { Empty } from '@/components/ui';

// Order checked for colour-blind separation on a white card; keep it.
export const SERIES_COLORS = ['#5f42e7', '#eb6834', '#1baa8a', '#eda100', '#e87ba4'];
const OTHER_COLOR = '#9a95ad';

export interface Slice { label: string; value: number; color?: string }

function fold(items: Slice[]): Slice[] {
  if (items.length <= SERIES_COLORS.length) {
    return items;
  }
  const kept = items.slice(0, SERIES_COLORS.length - 1);
  let rest = 0;
  for (const item of items.slice(kept.length)) {
    rest += item.value;
  }
  return [...kept, { label: 'Khác', value: rest, color: OTHER_COLOR }];
}

export function Donut({ title, items }: { title: string; items: Slice[] }) {
  const slices = fold(items).map((item, index) => ({ ...item, color: item.color ?? SERIES_COLORS[index] }));
  let total = 0;
  for (const slice of slices) {
    total += slice.value;
  }
  return (
    <div className="panel">
      <div className="panel-head"><h2>{title}</h2></div>
      {total === 0 && <Empty text="Chưa có dữ liệu" />}
      {total > 0 && (
        <div className="donut">
          <div className="donut-ring">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={slices} dataKey="value" nameKey="label" innerRadius="68%" outerRadius="100%" stroke="#fff" strokeWidth={2} isAnimationActive={false}>
                  {slices.map((slice) => <Cell key={slice.label} fill={slice.color} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
            <b>{total}</b>
          </div>
          <ul className="legend">
            {slices.map((slice) => (
              <li key={slice.label}>
                <i style={{ background: slice.color }} />
                <span className="truncate">{slice.label}</span>
                <b className="num">{slice.value}</b>
                <small className="num">{Math.round((slice.value / total) * 100)}%</small>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
