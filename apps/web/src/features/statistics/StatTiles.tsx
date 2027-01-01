import { Activity, FilePlus2, FileText, HardDrive, MessageCircleQuestion, TrendingDown, TrendingUp, Users, type LucideIcon } from 'lucide-react';
import { formatSize } from '@/lib/format';
import type { Statistics, Trend } from './types';

function TrendNote({ trend }: { trend: Trend }) {
  if (trend.previous === 0) {
    return <small>Kỳ trước: 0</small>;
  }
  const percent = Math.round(((trend.value - trend.previous) / trend.previous) * 100);
  if (percent === 0) {
    return <small>Bằng kỳ trước</small>;
  }
  const Icon = percent > 0 ? TrendingUp : TrendingDown;
  return (
    <small className={percent > 0 ? 'up' : 'down'}>
      <Icon size={13} />{Math.abs(percent)}% so với kỳ trước
    </small>
  );
}

function Tile({ icon: Icon, label, value, trend, note }: { icon: LucideIcon; label: string; value: string | number; trend?: Trend; note?: string }) {
  return (
    <div className="panel tile">
      <span className="tile-label"><Icon size={15} />{label}</span>
      <strong>{value}</strong>
      {trend ? <TrendNote trend={trend} /> : <small>{note}</small>}
    </div>
  );
}

export function StatTiles({ totals }: { totals: Statistics['totals'] }) {
  return (
    <div className="tiles">
      <Tile icon={FileText} label="Tài liệu" value={totals.documents} note="Hiện có" />
      <Tile icon={HardDrive} label="Dung lượng" value={formatSize(totals.totalBytes)} note="Tệp gốc" />
      <Tile icon={FilePlus2} label="Tài liệu mới" value={totals.documentsAdded.value} trend={totals.documentsAdded} />
      <Tile icon={MessageCircleQuestion} label="Câu hỏi AI" value={totals.questions.value} trend={totals.questions} />
      <Tile icon={Users} label="Người hoạt động" value={totals.activeUsers.value} trend={totals.activeUsers} />
      <Tile icon={Activity} label="Lượt thao tác" value={totals.actions.value} trend={totals.actions} />
    </div>
  );
}
