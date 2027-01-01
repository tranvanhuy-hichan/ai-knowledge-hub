export interface Tally { label: string; value: number; bytes?: number; documentId?: string }
export interface Trend { value: number; previous: number }
export interface Point { date: string; documents: number; questions: number }
export interface HeatCell { weekday: number; hour: number; value: number }

export interface Statistics {
  days: number;
  bucket: 'day' | 'week' | 'month';
  totals: { documents: number; totalBytes: number; documentsAdded: Trend; questions: Trend; activeUsers: Trend; actions: Trend };
  series: Point[];
  heatmap: HeatCell[];
  byType: Tally[];
  byStatus: Tally[];
  byKnowledgeBase: Tally[];
  byUploader: Tally[];
  byAction: Tally[];
  byTaskState: Tally[];
  topCited: Tally[];
}
