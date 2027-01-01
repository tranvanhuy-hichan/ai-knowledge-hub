import type { HeatCell } from './types';

const DAYS = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
const HOURS = Array.from({ length: 24 }, (_, hour) => hour);
// one hue, light to dark
const STEPS = ['#d9d0fb', '#b5a5f6', '#8a72ef', '#5f42e7', '#3f27b8'];

export function Heatmap({ cells }: { cells: HeatCell[] }) {
  const values = new Map(cells.map((cell) => [`${cell.weekday}-${cell.hour}`, cell.value]));
  const highest = Math.max(1, ...cells.map((cell) => cell.value));

  function color(value: number): string | undefined {
    if (value === 0) {
      return undefined;
    }
    return STEPS[Math.ceil((value / highest) * STEPS.length) - 1];
  }

  return (
    <div className="panel">
      <div className="panel-head">
        <h2 className="grow">Thời điểm sử dụng trong tuần</h2>
        <span className="heat-key">Ít {STEPS.map((step) => <i key={step} style={{ background: step }} />)} Nhiều</span>
      </div>
      <div className="heat-scroll">
        <div className="heat">
          <span />
          {HOURS.map((hour) => <small key={hour}>{hour % 3 === 0 ? `${hour}h` : ''}</small>)}
          {DAYS.map((day, index) => (
            <div key={day} className="heat-row">
              <small>{day}</small>
              {HOURS.map((hour) => {
                const value = values.get(`${index + 1}-${hour}`) ?? 0;
                return <i key={hour} title={`${day}, ${hour}h: ${value} lượt`} style={{ background: color(value) }} />;
              })}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
