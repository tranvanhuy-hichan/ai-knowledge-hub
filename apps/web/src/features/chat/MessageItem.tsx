'use client';

import { Check, Copy, FileText, Sparkles } from 'lucide-react';
import Link from 'next/link';
import { useState } from 'react';
import Markdown from 'react-markdown';
import { linkChildren, useWikiLinks } from '@/features/wiki/linkify';
import type { Citation } from '@/lib/types';

function CopyButton({ text }: { text: string }) {
  const [isCopied, setCopied] = useState(false);

  async function copy(): Promise<void> {
    await navigator.clipboard.writeText(text);
    setCopied(true);
  }

  return (
    <button type="button" className="ghost-icon copy" aria-label="Sao chép" title={isCopied ? 'Đã sao chép' : 'Sao chép'} onClick={copy}>
      {isCopied ? <Check size={16} /> : <Copy size={16} />}
    </button>
  );
}

export function MessageItem({ role, content, citations = [], isWriting = false }: {
  role: string; content: string; citations?: Citation[]; isWriting?: boolean;
}) {
  const link = useWikiLinks();
  if (role === 'user') {
    return <div className="turn user"><div className="bubble">{content}</div></div>;
  }
  return (
    <div className="turn ai">
      <span className="ai-mark"><Sparkles size={16} /></span>
      <div className="answer">
        {/* no links or images: a document could make the model write one that leaks text to another server */}
        <Markdown
          disallowedElements={['a', 'img']}
          unwrapDisallowed
          components={{
            p: ({ children }) => <p>{linkChildren(children, link)}</p>,
            li: ({ children }) => <li>{linkChildren(children, link)}</li>,
            strong: ({ children }) => <strong>{linkChildren(children, link)}</strong>,
          }}
        >
          {content}
        </Markdown>
        {citations.length > 0 && (
          <div className="citations">
            {citations.map((item) => (
              <Link key={item.marker} className="citation" href={`/documents/${item.documentId}`} title={item.quote.slice(0, 300)}>
                <FileText size={13} />[{item.marker}] {item.documentName}, trang {item.pageNumber}
              </Link>
            ))}
          </div>
        )}
        {!isWriting && <CopyButton text={content} />}
      </div>
    </div>
  );
}
