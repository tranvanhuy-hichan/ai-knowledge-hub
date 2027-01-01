'use client';

import { SendHorizontal, Sparkles } from 'lucide-react';
import { useNavigation } from '@/components/shell/navigation';

const SUGGESTIONS = [
  { label: 'Tóm tắt tài liệu mới', question: 'Tóm tắt nội dung chính của các tài liệu' },
  { label: 'So sánh công văn', question: 'So sánh nội dung các công văn' },
];

export function Hero({ name, summary }: { name: string; summary: string }) {
  const { navigate } = useNavigation();
  const today = new Date().toLocaleDateString('vi-VN', { weekday: 'long', day: 'numeric', month: 'long' });

  function ask(question: string): void {
    navigate(`/chat?q=${encodeURIComponent(question)}`);
  }

  return (
    <section className="hero">
      <div>
        <h1>Chào {name}!</h1>
        <p>{today.charAt(0).toUpperCase() + today.slice(1)}{summary && ` · ${summary}`}</p>
      </div>
      <div className="hero-ask">
        <form
          className="ask"
          onSubmit={(event) => {
            event.preventDefault();
            ask(String(new FormData(event.currentTarget).get('q')));
          }}
        >
          <Sparkles size={18} />
          <input name="q" placeholder="Đặt câu hỏi cho trợ lý AI..." aria-label="Câu hỏi" required />
          <button type="submit" className="btn sm primary"><SendHorizontal size={16} />Gửi</button>
        </form>
        <div className="chips">
          {SUGGESTIONS.map((item) => <button key={item.label} type="button" onClick={() => ask(item.question)}>{item.label}</button>)}
        </div>
      </div>
    </section>
  );
}
