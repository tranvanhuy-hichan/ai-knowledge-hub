import { Briefcase, Building2, MapPin, Tag, UserRound, type LucideIcon } from 'lucide-react';

export const WIKI_KINDS: { value: string; label: string; icon: LucideIcon; avatar: string }[] = [
  { value: 'person', label: 'Người', icon: UserRound, avatar: 'av-0' },
  { value: 'organization', label: 'Tổ chức', icon: Building2, avatar: 'av-1' },
  { value: 'place', label: 'Địa danh', icon: MapPin, avatar: 'av-2' },
  { value: 'project', label: 'Dự án', icon: Briefcase, avatar: 'av-4' },
  { value: 'other', label: 'Khác', icon: Tag, avatar: 'av-3' },
];

export function wikiKind(value: string) {
  return WIKI_KINDS.find((kind) => kind.value === value) ?? WIKI_KINDS[WIKI_KINDS.length - 1];
}
