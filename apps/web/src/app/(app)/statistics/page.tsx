'use client';

import { useQuery } from '@tanstack/react-query';
import { Download } from 'lucide-react';
import { Loaded } from '@/components/ui';
import { BarList } from '@/features/statistics/BarList';
import { Donut, SERIES_COLORS } from '@/features/statistics/Donut';
import { exportCsv } from '@/features/statistics/exportCsv';
import { Heatmap } from '@/features/statistics/Heatmap';
import { StatTiles } from '@/features/statistics/StatTiles';
import { TrendChart } from '@/features/statistics/TrendChart';
import type { Statistics, Tally } from '@/features/statistics/types';
import { apiGet } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import { ACTION_LABELS, STATUS_LABELS } from '@/lib/format';
import { useListParams } from '@/lib/useListParams';

const PERIODS = [{ days: 7, label: '7 ngày' }, { days: 30, label: '30 ngày' }, { days: 90, label: '3 tháng' }, { days: 365, label: '12 tháng' }];
const STATUS_COLORS: Record<string, string> = { ready: '#0e7c49', processing: '#eda100', queued: '#9a95ad', failed: '#db2626' };
const TASK_STATES: Record<string, { label: string; color: string }> = {
  todo: { label: 'Cần làm', color: '#9a95ad' },
  doing: { label: 'Đang làm', color: '#5f42e7' },
  review: { label: 'Chờ duyệt', color: '#eda100' },
  done: { label: 'Hoàn thành', color: '#0e7c49' },
};

function actionName(item: Tally): Tally {
  const label = ACTION_LABELS[item.label] ?? item.label;
  return { ...item, label: label.charAt(0).toUpperCase() + label.slice(1) };
}

function Dashboard({ data }: { data: Statistics }) {
  return (
    <div className="dashboard">
      <StatTiles totals={data.totals} />
      <div className="grid-2">
        <TrendChart title="Tài liệu mới" unit="tài liệu" field="documents" series={data.series} bucket={data.bucket} color={SERIES_COLORS[0]} />
        <TrendChart title="Câu hỏi cho trợ lý AI" unit="câu hỏi" field="questions" series={data.series} bucket={data.bucket} color={SERIES_COLORS[1]} />
      </div>
      <div className="grid-3">
        <Donut title="Loại tệp" items={data.byType.map((item) => ({ ...item, label: item.label.toUpperCase() }))} />
        <Donut title="Trạng thái xử lý" items={data.byStatus.map((item) => ({ value: item.value, label: STATUS_LABELS[item.label] ?? item.label, color: STATUS_COLORS[item.label] }))} />
        <Donut title="Công việc" items={data.byTaskState.map((item) => ({ value: item.value, ...(TASK_STATES[item.label] ?? { label: item.label }) }))} />
      </div>
      <Heatmap cells={data.heatmap} />
      <div className="grid-2">
        <BarList title="Tài liệu được AI trích dẫn nhiều" items={data.topCited} />
        <BarList title="Hoạt động theo loại" items={data.byAction.map(actionName)} />
        <BarList title="Tài liệu theo kho" items={data.byKnowledgeBase} />
        <BarList title="Người tải lên nhiều" items={data.byUploader} />
      </div>
    </div>
  );
}

export default function StatisticsPage() {
  const org = useOrg();
  const params = useListParams();
  const days = Number(params.get('days')) || 30;
  const query = useQuery({ queryKey: ['statistics', org.id, days], queryFn: () => apiGet<Statistics>(`/orgs/${org.id}/statistics?days=${days}`) });

  return (
    <>
      <div className="toolbar">
        <h1>Thống kê</h1>
        <div className="page-tabs">
          {PERIODS.map((period) => (
            <button key={period.days} type="button" className={days === period.days ? 'active' : undefined} onClick={() => params.setFilter('days', String(period.days))}>{period.label}</button>
          ))}
        </div>
        <span className="spacer" />
        <button type="button" className="btn" disabled={!query.data} onClick={() => exportCsv(query.data!)}><Download size={16} />Xuất CSV</button>
      </div>
      <Loaded query={query}>{(data) => <Dashboard data={data} />}</Loaded>
    </>
  );
}
