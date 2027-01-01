type Shape = 'cards' | 'table' | 'board' | 'dashboard';

const SHAPES: Record<string, Shape> = {
  '/': 'dashboard', '/statistics': 'dashboard', '/knowledge-bases': 'cards', '/tasks': 'board',
};

function blocks(count: number, height: number) {
  return Array.from({ length: count }, (_, index) => <span key={index} className="skeleton-shimmer" style={{ height }} />);
}

/** Stands in for a page that is on its way, in roughly its shape so nothing jumps. */
export function PageSkeleton({ path }: { path: string }) {
  const shape = SHAPES[path] ?? 'table';
  return (
    <div className="page-skeleton" aria-busy="true" aria-label="Đang tải trang">
      <div className="skeleton-toolbar"><span className="skeleton-shimmer" /><span className="skeleton-shimmer" /></div>
      {shape === 'cards' && <div className="skeleton-grid three">{blocks(3, 154)}</div>}
      {shape === 'board' && <div className="skeleton-grid four">{blocks(4, 420)}</div>}
      {shape === 'dashboard' && (
        <>
          <div className="skeleton-grid four">{blocks(4, 72)}</div>
          {blocks(1, 220)}
          <div className="skeleton-grid two">{blocks(2, 180)}</div>
        </>
      )}
      {shape === 'table' && <div className="panel col panel-body">{blocks(8, 38)}</div>}
    </div>
  );
}
