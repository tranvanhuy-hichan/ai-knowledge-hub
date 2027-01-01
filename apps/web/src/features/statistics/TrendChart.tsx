'use client';

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { Point, Statistics } from './types';

export function formatBucket(date: string, bucket: Statistics['bucket']): string {
  const [year, month, day] = date.split('-');
  if (bucket === 'month') {
    return `${month}/${year.slice(2)}`;
  }
  return `${day}/${month}`;
}

export function TrendChart({ title, unit, series, field, bucket, color }: {
  title: string;
  unit: string;
  series: Point[];
  field: 'documents' | 'questions';
  bucket: Statistics['bucket'];
  color: string;
}) {
  const label = (date: string) => formatBucket(date, bucket);
  return (
    <div className="panel">
      <div className="panel-head"><h2>{title}</h2></div>
      <div className="chart">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={series} margin={{ top: 8, right: 16, bottom: 0, left: 0 }}>
            <CartesianGrid vertical={false} stroke="#ece9f5" />
            <XAxis dataKey="date" tickFormatter={label} tickLine={false} axisLine={{ stroke: '#d3cde6' }} fontSize={12} minTickGap={16} />
            <YAxis allowDecimals={false} tickLine={false} axisLine={false} width={34} fontSize={12} />
            <Tooltip formatter={(value) => [`${value} ${unit}`, '']} separator="" labelFormatter={(date) => label(String(date))} />
            <Area type="monotone" dataKey={field} stroke={color} strokeWidth={2} fill={color} fillOpacity={0.12} isAnimationActive={false} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
