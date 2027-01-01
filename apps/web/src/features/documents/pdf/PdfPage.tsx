'use client';

import type { PDFDocumentProxy, RenderTask } from 'pdfjs-dist';
import { useEffect, useRef, useState } from 'react';
import { loadPdfJs } from './loadPdf';

/** One sheet, drawn when it comes near the screen; the text on top of it can be selected and copied. */
export function PdfPage({ pdf, number, width, ratio }: { pdf: PDFDocumentProxy; number: number; width: number; ratio: number }) {
  const sheet = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const text = useRef<HTMLDivElement>(null);
  const [isNear, setNear] = useState(false);
  // the first page's shape holds the place until this one is read
  const [shape, setShape] = useState(ratio);

  useEffect(() => {
    const element = sheet.current;
    if (element === null) {
      return;
    }
    const observer = new IntersectionObserver(([entry]) => entry.isIntersecting && setNear(true), { rootMargin: '800px' });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!isNear) {
      return;
    }
    let isGone = false;
    let task: RenderTask | null = null;
    async function draw(): Promise<void> {
      const pdfjs = await loadPdfJs();
      const page = await pdf.getPage(number);
      const natural = page.getViewport({ scale: 1 });
      const viewport = page.getViewport({ scale: width / natural.width });
      const target = canvas.current;
      const words = text.current;
      if (isGone || target === null || words === null) {
        return;
      }
      setShape(natural.height / natural.width);
      const density = window.devicePixelRatio || 1;
      target.width = Math.floor(viewport.width * density);
      target.height = Math.floor(viewport.height * density);
      task = page.render({ canvas: target, viewport, transform: [density, 0, 0, density, 0, 0] });
      await task.promise;
      words.replaceChildren();
      words.style.setProperty('--total-scale-factor', String(viewport.scale));
      await new pdfjs.TextLayer({ textContentSource: page.streamTextContent(), container: words, viewport }).render();
    }
    draw().catch((error: Error) => {
      // a redraw at another size cancels the one under way
      if (error.name !== 'RenderingCancelledException' && !isGone) {
        console.error(error);
      }
    });
    return () => {
      isGone = true;
      task?.cancel();
    };
  }, [isNear, pdf, number, width]);

  return (
    <div ref={sheet} className="pdf-page" data-page={number} style={{ width, height: width * shape }}>
      <canvas ref={canvas} />
      <div ref={text} className="textLayer" />
    </div>
  );
}
