'use client';

import { useQuery } from '@tanstack/react-query';
import { Maximize, Minus, Plus } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Empty, Loaded } from '@/components/ui';
import { useNavigation } from '@/components/shell/navigation';
import { apiGet } from '@/lib/api';
import { useOrg } from '@/lib/auth';
import type { WikiGraphData } from '@/lib/types';
import { WIKI_KINDS, wikiKind } from './kinds';
import { backbone, layout } from './layout';

const LABELLED = 60;
// screen pixels per drawing unit at rest: names stay readable, a small graph is not blown up
const MIN_SCALE = 0.7;
const MAX_SCALE = 1.25;
const MIN_ZOOM = 0.3;
const MAX_ZOOM = 6;
const WHEEL_SPEED = 0.002;

function clampZoom(zoom: number): number {
  return Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoom));
}

function Drawing({ data }: { data: WikiGraphData }) {
  const { navigate } = useNavigation();
  const [view, setView] = useState({ x: 0, y: 0, zoom: 1 });
  const [active, setActive] = useState('');
  const drag = useRef<{ x: number; y: number } | null>(null);
  const main = useMemo(() => backbone(data.links), [data]);
  const svg = useRef<SVGSVGElement>(null);
  const [size, setSize] = useState({ width: 1000, height: 600 });
  useEffect(() => {
    const element = svg.current;
    if (element === null) {
      return;
    }
    const observer = new ResizeObserver(([entry]) => {
      setSize({ width: entry.contentRect.width || 1, height: entry.contentRect.height || 1 });
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  // a tall screen gets a tall picture
  const aspect = Math.round(Math.min(1.8, Math.max(0.5, size.width / size.height)) * 10) / 10;
  const points = useMemo(() => layout(data.nodes, [...main], aspect), [data, main, aspect]);

  const all = [...points.values()];
  const left = Math.min(...all.map((p) => p.x)) - 90;
  const top = Math.min(...all.map((p) => p.y)) - 45;
  const spanX = Math.max(...all.map((p) => p.x)) + 90 - left;
  const spanY = Math.max(...all.map((p) => p.y)) + 60 - top;
  const fit = Math.min(size.width / spanX, size.height / spanY);
  const restScale = Math.min(MAX_SCALE, Math.max(MIN_SCALE, fit));
  const scale = restScale * view.zoom;
  const boxWidth = size.width / scale;
  const boxHeight = size.height / scale;
  const viewBox = `${left + (spanX - boxWidth) / 2 + view.x} ${top + (spanY - boxHeight) / 2 + view.y} ${boxWidth} ${boxHeight}`;

  // Ctrl + wheel (or a trackpad pinch) zooms around the pointer. React's onWheel is passive,
  // so it could not stop the browser from zooming the whole page.
  useEffect(() => {
    const element = svg.current;
    if (element === null) {
      return;
    }
    const wheel = (event: WheelEvent) => {
      if (!event.ctrlKey && !event.metaKey) {
        return;
      }
      event.preventDefault();
      const box = element.getBoundingClientRect();
      const fromCentreX = event.clientX - box.left - box.width / 2;
      const fromCentreY = event.clientY - box.top - box.height / 2;
      setView((now) => {
        const zoom = clampZoom(now.zoom * Math.exp(-event.deltaY * WHEEL_SPEED));
        // what was under the pointer stays under it
        const shift = 1 / (restScale * now.zoom) - 1 / (restScale * zoom);
        return { zoom, x: now.x + fromCentreX * shift, y: now.y + fromCentreY * shift };
      });
    };
    element.addEventListener('wheel', wheel, { passive: false });
    return () => element.removeEventListener('wheel', wheel);
  }, [restScale]);

  const near = new Set<string>([active]);
  for (const link of data.links) {
    if (link.source === active) {
      near.add(link.target);
    }
    if (link.target === active) {
      near.add(link.source);
    }
  }
  const zoomBy = (factor: number) => setView((now) => ({ ...now, zoom: clampZoom(now.zoom * factor) }));

  function move(event: React.PointerEvent<SVGSVGElement>): void {
    if (drag.current === null) {
      return;
    }
    // screen pixels to drawing units
    const dx = (event.clientX - drag.current.x) / scale;
    const dy = (event.clientY - drag.current.y) / scale;
    drag.current = { x: event.clientX, y: event.clientY };
    setView((now) => ({ ...now, x: now.x - dx, y: now.y - dy }));
  }

  return (
    <div className="panel graph">
      <div className="graph-legend">
        {WIKI_KINDS.map((kind) => <span key={kind.value}><kind.icon size={14} className={`kind-${kind.value}`} />{kind.label}</span>)}
        <span className="spacer" />
        <button type="button" className="btn sm icon-only" aria-label="Thu nhỏ" onClick={() => zoomBy(1 / 1.3)}><Minus size={15} /></button>
        <button type="button" className="btn sm icon-only" aria-label="Phóng to" onClick={() => zoomBy(1.3)}><Plus size={15} /></button>
        <button type="button" className="btn sm icon-only" aria-label="Vừa khung" onClick={() => setView({ x: 0, y: 0, zoom: 1 })}><Maximize size={15} /></button>
      </div>
      <svg
        ref={svg} viewBox={viewBox} role="group" aria-label="Sơ đồ liên kết tri thức"
        onPointerDown={(event) => { drag.current = { x: event.clientX, y: event.clientY }; }}
        onPointerMove={move}
        onPointerUp={() => { drag.current = null; }}
        onPointerLeave={() => { drag.current = null; }}
      >
        {data.links.map((link) => {
          const from = points.get(link.source);
          const to = points.get(link.target);
          if (from === undefined || to === undefined) {
            return null;
          }
          const isLit = active === link.source || active === link.target;
          if (!isLit && !main.has(link)) {
            return null;
          }
          // a slight bend keeps lines that share an end apart
          const bendX = (from.x + to.x) / 2 - (to.y - from.y) * 0.08;
          const bendY = (from.y + to.y) / 2 + (to.x - from.x) * 0.08;
          return (
            <path key={`${link.source}-${link.target}`} d={`M${from.x} ${from.y} Q${bendX} ${bendY} ${to.x} ${to.y}`}
              className={isLit ? 'graph-link lit' : 'graph-link'} strokeWidth={Math.min(1 + link.weight * 0.4, 3.5)} opacity={active && !isLit ? 0.3 : 1} />
          );
        })}
        {data.nodes.map((node, index) => {
          const point = points.get(node.id) ?? { x: 0, y: 0 };
          const Icon = wikiKind(node.kind).icon;
          const radius = Math.min(15 + node.documentCount * 1.5, 26);
          // the first nodes are the most written about; the others are named on demand
          const hasLabel = index < LABELLED || near.has(node.id);
          return (
            <g
              key={node.id} className={`graph-node kind-${node.kind}`} transform={`translate(${point.x} ${point.y})`}
              opacity={active && !near.has(node.id) ? 0.3 : 1} tabIndex={0} role="link" aria-label={node.title}
              onClick={() => navigate(`/wiki/${node.id}`)}
              onKeyDown={(event) => event.key === 'Enter' && navigate(`/wiki/${node.id}`)}
              onPointerEnter={() => setActive(node.id)} onPointerLeave={() => setActive('')}
              onFocus={() => setActive(node.id)} onBlur={() => setActive('')}
            >
              <title>{`${node.title} · ${node.documentCount} tài liệu`}</title>
              <circle className="halo" r={radius + 6} />
              <circle r={radius} />
              <Icon x={-8} y={-8} size={16} />
              {hasLabel && <text y={radius + 20}>{node.title}</text>}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

export function WikiGraph() {
  const org = useOrg();
  const query = useQuery({ queryKey: ['wiki', 'graph', org.id], queryFn: () => apiGet<WikiGraphData>(`/orgs/${org.id}/wiki-graph`) });
  return (
    <Loaded query={query}>
      {(data) => {
        if (data.nodes.length === 0) {
          return <Empty text="Tải tài liệu lên để tạo kho tri thức" />;
        }
        return <Drawing data={data} />;
      }}
    </Loaded>
  );
}
