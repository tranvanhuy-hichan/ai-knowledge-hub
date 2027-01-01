'use client';

import { Minus, Plus } from 'lucide-react';
import type { PDFDocumentProxy } from 'pdfjs-dist';
import { useEffect, useRef, useState } from 'react';
import { Empty } from '@/components/ui';
import { loadPdfJs } from './loadPdf';
import { PdfPage } from './PdfPage';

// at 100% a page is no wider than this, however wide the screen
const PAGE_WIDTH = 860;
const GUTTER = 12;
const ZOOMS = [0.5, 0.75, 1, 1.25, 1.5, 2];
const MIN_ZOOM = ZOOMS[0];
const MAX_ZOOM = ZOOMS[ZOOMS.length - 1];
const WHEEL_SPEED = 0.002;

interface Opened { pdf: PDFDocumentProxy; ratio: number }

export function PdfViewer({ data }: { data: Blob }) {
  const scroller = useRef<HTMLDivElement>(null);
  const [opened, setOpened] = useState<Opened | null>(null);
  const [isBroken, setBroken] = useState(false);
  const [room, setRoom] = useState(0);
  const [zoom, setZoom] = useState(1);
  const [current, setCurrent] = useState(1);

  useEffect(() => {
    let isGone = false;
    let close = () => {};
    async function open(): Promise<void> {
      const pdfjs = await loadPdfJs();
      const task = pdfjs.getDocument({ data: new Uint8Array(await data.arrayBuffer()) });
      close = () => void task.destroy();
      const pdf = await task.promise;
      const first = (await pdf.getPage(1)).getViewport({ scale: 1 });
      if (!isGone) {
        setOpened({ pdf, ratio: first.height / first.width });
      }
    }
    open().catch((error) => {
      if (!isGone) {
        console.error(error);
        setBroken(true);
      }
    });
    return () => {
      isGone = true;
      close();
    };
  }, [data]);

  useEffect(() => {
    const element = scroller.current;
    if (element === null) {
      return;
    }
    const observer = new ResizeObserver(([entry]) => setRoom(Math.floor(entry.contentRect.width)));
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  /** The page that crosses the middle of the view is the one being read. */
  function followScroll(): void {
    const element = scroller.current;
    if (element === null) {
      return;
    }
    const middle = element.getBoundingClientRect().top + element.clientHeight / 2;
    for (const sheet of element.querySelectorAll<HTMLElement>('.pdf-page')) {
      if (sheet.getBoundingClientRect().bottom >= middle) {
        setCurrent(Number(sheet.dataset.page));
        return;
      }
    }
  }

  // Ctrl + wheel zooms the pages, not the whole app; React's onWheel is passive and could not stop that
  useEffect(() => {
    const element = scroller.current;
    if (element === null) {
      return;
    }
    const wheel = (event: WheelEvent) => {
      if (!event.ctrlKey && !event.metaKey) {
        return;
      }
      event.preventDefault();
      setZoom((now) => Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, now * Math.exp(-event.deltaY * WHEEL_SPEED))));
    };
    element.addEventListener('wheel', wheel, { passive: false });
    return () => element.removeEventListener('wheel', wheel);
  }, [isBroken]);

  function step(direction: number): void {
    // the wheel leaves the zoom between two steps
    if (direction > 0) {
      setZoom(ZOOMS.find((value) => value > zoom + 0.001) ?? MAX_ZOOM);
      return;
    }
    setZoom([...ZOOMS].reverse().find((value) => value < zoom - 0.001) ?? MIN_ZOOM);
  }

  const width = Math.floor(Math.min(room, PAGE_WIDTH) * zoom);
  if (isBroken) {
    return <Empty text="Không mở được tệp PDF. Hãy bấm Tải xuống." />;
  }
  return (
    <div className="pdf-view">
      <div ref={scroller} className="pdf-scroll" style={{ padding: GUTTER }} onScroll={followScroll} tabIndex={0}>
        {opened !== null && width > 0 && Array.from({ length: opened.pdf.numPages }, (_, index) => (
          <PdfPage key={index + 1} pdf={opened.pdf} number={index + 1} width={width} ratio={opened.ratio} />
        ))}
      </div>
      {opened !== null && (
        <div className="pdf-bar">
          <span className="pdf-count">{current}/{opened.pdf.numPages}</span>
          <button type="button" aria-label="Thu nhỏ" disabled={zoom <= MIN_ZOOM} onClick={() => step(-1)}><Minus size={15} /></button>
          <button type="button" aria-label="Về 100%" onClick={() => setZoom(1)}>{Math.round(zoom * 100)}%</button>
          <button type="button" aria-label="Phóng to" disabled={zoom >= MAX_ZOOM} onClick={() => step(1)}><Plus size={15} /></button>
        </div>
      )}
    </div>
  );
}
