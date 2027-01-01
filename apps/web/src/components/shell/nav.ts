import { BookOpen, ChartColumn, FileText, GitCompare, History, House, Library, NotebookPen, PenLine, Search, Sparkles, SquareKanban, Users, type LucideIcon } from 'lucide-react';

export interface NavItem { href: string; icon: LucideIcon; label: string }

export const NAV_GROUPS: { title: string; items: NavItem[] }[] = [
  { title: 'Tri thức', items: [
    { href: '/', icon: House, label: 'Tổng quan' },
    { href: '/knowledge-bases', icon: Library, label: 'Kho tài liệu' },
    { href: '/documents', icon: FileText, label: 'Tài liệu' },
    { href: '/wiki', icon: BookOpen, label: 'Kho tri thức' },
  ] },
  { title: 'Trợ lý AI', items: [
    { href: '/chat', icon: Sparkles, label: 'Hỏi đáp' },
    { href: '/drafts', icon: PenLine, label: 'Soạn thảo văn bản' },
    { href: '/compare', icon: GitCompare, label: 'So sánh tài liệu' },
  ] },
  { title: 'Làm việc', items: [
    { href: '/notes', icon: NotebookPen, label: 'Ghi chú' },
    { href: '/tasks', icon: SquareKanban, label: 'Công việc' },
  ] },
  { title: 'Quản trị', items: [
    { href: '/statistics', icon: ChartColumn, label: 'Thống kê' },
    { href: '/activity', icon: History, label: 'Nhật ký' },
    { href: '/settings/members', icon: Users, label: 'Tài khoản' },
  ] },
];

export function findNavItem(pathname: string): NavItem {
  const all = NAV_GROUPS.flatMap((group) => group.items);
  const match = all.find((item) => item.href !== '/' && pathname.startsWith(item.href));
  if (match) {
    return match;
  }
  if (pathname.startsWith('/search')) {
    return { href: '/search', icon: Search, label: 'Tìm kiếm' };
  }
  return all[0];
}
