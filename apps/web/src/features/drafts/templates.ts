// Frames follow the usual Vietnamese administrative layout (Nghị định 30/2020/NĐ-CP).
// The author fills the [..] places; the assistant only writes the body.
import { ClipboardList, File, FileCheck, FileInput, FileText, Gavel, Mail, Megaphone, type LucideIcon } from 'lucide-react';

export const BODY_MARK = '[Nội dung văn bản]';

export interface Template { kind: string; icon: LucideIcon; content: string }

const centered = (text: string) => `<p style="text-align: center">${text}</p>`;
const justified = (text: string) => `<p style="text-align: justify">${text}</p>`;
const bold = (text: string) => `<strong>${text}</strong>`;
const italic = (text: string) => `<em>${text}</em>`;

function twoColumns(left: string, right: string): string {
  return `<table data-borderless="true"><tbody><tr><td colwidth="250">${left}</td><td colwidth="374">${right}</td></tr></tbody></table>`;
}

function heading(code: string): string {
  const agency = centered('TÊN CƠ QUAN CHỦ QUẢN') + centered(bold('TÊN CƠ QUAN')) + centered(`Số: .../${code}`);
  const nation = centered(bold('CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM'))
    + centered(bold('Độc lập - Tự do - Hạnh phúc'))
    + centered(italic('[Địa danh], ngày ... tháng ... năm ...'));
  return twoColumns(agency, nation);
}

function signature(receivers: string): string {
  const places = `<p>${bold(italic('Nơi nhận:'))}</p><p>- ${receivers};</p><p>- Lưu: VT.</p>`;
  const signer = centered(bold('THỦ TRƯỞNG CƠ QUAN')) + centered(italic('(Ký, ghi rõ họ tên, đóng dấu)')) + '<p></p><p></p>' + centered(bold('[Họ và tên]'));
  return twoColumns(places, signer);
}

function official(code: string, name: string, subject: string, lead: string, receivers: string): string {
  return heading(code) + '<p></p>' + centered(bold(name)) + centered(bold(subject)) + lead + justified(BODY_MARK) + '<p></p>' + signature(receivers);
}

export const TEMPLATES: Template[] = [
  { kind: 'Văn bản', icon: File, content: '<p></p>' },
  { kind: 'Thông báo', icon: Megaphone, content: official('TB-...', 'THÔNG BÁO', 'Về việc [trích yếu nội dung]', '', 'Như trên') },
  {
    kind: 'Công văn', icon: Mail,
    content: heading('...-...') + centered(italic('V/v [trích yếu nội dung]')) + '<p></p>' + centered('Kính gửi: [Đơn vị nhận]') + justified(BODY_MARK) + '<p></p>' + signature('Như trên'),
  },
  { kind: 'Tờ trình', icon: FileInput, content: official('TTr-...', 'TỜ TRÌNH', 'Về việc [trích yếu nội dung]', centered('Kính gửi: [Cấp trên]'), 'Như trên') },
  { kind: 'Quyết định', icon: Gavel, content: official('QĐ-...', 'QUYẾT ĐỊNH', 'Về việc [trích yếu nội dung]', centered(bold('THỦ TRƯỞNG CƠ QUAN')) + justified(italic('Căn cứ [văn bản làm căn cứ];')) + centered(bold('QUYẾT ĐỊNH:')), 'Như Điều ...') },
  { kind: 'Kế hoạch', icon: ClipboardList, content: official('KH-...', 'KẾ HOẠCH', '[Tên kế hoạch]', '', 'Các đơn vị liên quan') },
  { kind: 'Báo cáo', icon: FileText, content: official('BC-...', 'BÁO CÁO', '[Trích yếu nội dung]', centered('Kính gửi: [Cấp trên]'), 'Như trên') },
  {
    kind: 'Biên bản', icon: FileCheck,
    content: heading('BB-...') + '<p></p>' + centered(bold('BIÊN BẢN')) + centered(bold('[Nội dung cuộc họp]'))
      + '<p>Thời gian bắt đầu: ...</p><p>Địa điểm: ...</p><p>Thành phần tham dự: ...</p><p>Chủ trì: ...</p><p>Thư ký: ...</p>' + justified(BODY_MARK)
      + '<p></p>' + twoColumns(centered(bold('THƯ KÝ')) + '<p></p><p></p>', centered(bold('CHỦ TRÌ')) + '<p></p><p></p>'),
  },
];
