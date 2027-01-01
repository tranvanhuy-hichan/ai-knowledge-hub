import type { Statistics, Tally } from './types';

// A leading = + - @ would be run as a formula by spreadsheet programs.
function cell(value: string | number): string {
  let text = String(value);
  if (/^[=+\-@\t\r]/.test(text)) {
    text = `'${text}`;
  }
  return `"${text.replaceAll('"', '""')}"`;
}

export function exportCsv(data: Statistics): void {
  const rows: (string | number)[][] = [['Thời gian', 'Tài liệu mới', 'Câu hỏi AI']];
  for (const point of data.series) {
    rows.push([point.date, point.documents, point.questions]);
  }
  const groups: [string, Tally[]][] = [
    ['Kho tri thức', data.byKnowledgeBase], ['Loại tệp', data.byType],
    ['Người tải lên', data.byUploader], ['Tài liệu được trích dẫn', data.topCited],
  ];
  for (const [title, items] of groups) {
    rows.push([], [title, 'Số lượng']);
    for (const item of items) {
      rows.push([item.label, item.value]);
    }
  }
  const text = rows.map((row) => row.map(cell).join(',')).join('\n');
  // the mark makes Excel read Vietnamese correctly
  const url = URL.createObjectURL(new Blob(['\ufeff', text], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `thong-ke-${data.days}-ngay.csv`;
  link.click();
  URL.revokeObjectURL(url);
}
