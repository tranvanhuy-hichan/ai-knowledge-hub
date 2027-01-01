import type { KbColor } from '@/features/knowledge-bases/colors';

export type Role = 'owner' | 'admin' | 'member';
export type KbRole = 'viewer' | 'editor' | 'manager';
export type DocumentStatus = 'queued' | 'processing' | 'ready' | 'failed';
export type TaskState = 'todo' | 'doing' | 'review' | 'done';

export interface Page<T> { items: T[]; page: number; pageSize: number; total: number }
export interface User { id: string; email: string; fullName: string }
export interface Org { id: string; name: string; role: Role }
export interface Member { userId: string; email: string; fullName: string; role: string }
export interface KnowledgeBase {
  id: string; orgId: string; name: string; description: string; color: KbColor;
  visibility: 'organization' | 'private'; createdAt: string; documentCount: number; myRole: KbRole | '';
}
export interface DocumentItem {
  id: string; kbId: string; name: string; extension: string; sizeBytes: number; pageCount: number;
  status: DocumentStatus; errorMessage: string; createdAt: string; kbName: string; myRole: KbRole | '';
}
export interface SearchHit { chunkId: string; documentId: string; documentName: string; pageNumber: number; content: string }
export interface Conversation { id: string; title: string; kbIds: string[]; updatedAt: string }
export interface Citation { marker: number; documentId: string; documentName: string; pageNumber: number; quote: string }
export interface Message {
  id: string; role: 'user' | 'assistant'; content: string; createdAt: string; isHidden: boolean; citations: Citation[];
}
export interface Note { id: string; title: string; content: string; isPinned: boolean; color: string; updatedAt: string }
export interface Task {
  id: string; name: string; description: string; state: TaskState; priority: 'normal' | 'high' | 'urgent';
  dueDate: string | null; progress: number; assigneeId: string | null; assigneeName: string; creatorName: string;
  canEdit: boolean; moves: TaskState[]; notePrompts: Partial<Record<TaskState, string>>; updatedAt: string;
}
export interface TaskDetail extends Task {
  history: { id: string; kind: 'created' | 'moved' | 'progress' | 'comment'; progress: number | null; content: string; userName: string; createdAt: string }[];
  files: { id: string; name: string; sizeBytes: number }[];
}
export interface Grant { kbId: string; name: string; visibility: 'organization' | 'private'; role: KbRole | '' }
export interface Notice { id: string; kind: string; title: string; link: string; actorName: string; readAt: string | null; createdAt: string }
export interface Activity { id: string; userId: string; action: string; targetName: string; userName: string; createdAt: string }
export interface Dashboard {
  counts: { knowledgeBases: number; documents: number; conversations: number; openTasks: number };
  recentDocuments: DocumentItem[];
  activity: Activity[];
}

export interface WikiSummary { id: string; title: string; kind: string; documentCount: number; updatedAt: string }
export interface WikiRow extends WikiSummary { description: string }
export interface WikiSource { documentId: string; heading: string; summary: string; excerpts: { pageNumber: number; text: string }[] }
export interface WikiArticle { id: string; orgId: string; title: string; kind: string; sources: WikiSource[]; related: WikiSummary[] }

export interface WikiGraphData { nodes: WikiSummary[]; links: { source: string; target: string; weight: number }[] }

export interface ReadState {
  canManage: boolean; isRequested: boolean; dueDate: string | null; isMine: boolean; myReadAt: string | null;
  total: number; readCount: number;
  recipients: { userId: string; fullName: string; readAt: string | null }[];
  candidates: { userId: string; fullName: string }[];
}

export interface Reading {
  documentId: string; name: string; dueDate: string | null; createdAt: string;
  readAt: string | null; requestedBy: string; total: number; readCount: number;
}
