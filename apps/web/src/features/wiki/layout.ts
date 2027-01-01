/** Places the subjects: linked ones pull together, all push apart, the centre holds them. */
export interface Point { x: number; y: number }
export interface Link { source: string; target: string; weight: number }

const STEPS = 400;
const IDEAL = 125;
const GRAVITY = 0.11;
const STRONGEST = 2;
const ROW_HEIGHT = 84;

/**
 * The links worth drawing at rest: what joins everything once (the strongest first),
 * plus each subject's strongest few. Drawing every shared document gives a hairball.
 */
export function backbone<T extends Link>(links: T[]): Set<T> {
  const sorted = [...links].sort((a, b) => b.weight - a.weight);
  const kept = new Set<T>();
  const groups = new Map<string, string>();
  const groupOf = (id: string): string => {
    const parent = groups.get(id);
    if (parent === undefined) {
      return id;
    }
    return groupOf(parent);
  };
  const drawn = new Map<string, number>();
  const keep = (link: T) => {
    kept.add(link);
    drawn.set(link.source, (drawn.get(link.source) ?? 0) + 1);
    drawn.set(link.target, (drawn.get(link.target) ?? 0) + 1);
  };
  for (const link of sorted) {
    const from = groupOf(link.source);
    const to = groupOf(link.target);
    if (from !== to) {
      groups.set(from, to);
      keep(link);
    }
  }
  for (const link of sorted) {
    const isShort = (drawn.get(link.source) ?? 0) < STRONGEST || (drawn.get(link.target) ?? 0) < STRONGEST;
    if (!kept.has(link) && isShort) {
      keep(link);
    }
  }
  return kept;
}

/** Moves apart the subjects whose circles or names would cover each other. */
function separate(points: (Point & { width: number })[]): void {
  for (let pass = 0; pass < 60; pass += 1) {
    for (let i = 0; i < points.length; i += 1) {
      for (let j = i + 1; j < points.length; j += 1) {
        const dx = points[j].x - points[i].x || 0.01;
        const dy = points[j].y - points[i].y || 0.01;
        const overX = (points[i].width + points[j].width) / 2 - Math.abs(dx);
        const overY = ROW_HEIGHT - Math.abs(dy);
        if (overX <= 0 || overY <= 0) {
          continue;
        }
        if (overX < overY) {
          points[i].x -= (Math.sign(dx) * overX) / 2;
          points[j].x += (Math.sign(dx) * overX) / 2;
        } else {
          points[i].y -= (Math.sign(dy) * overY) / 2;
          points[j].y += (Math.sign(dy) * overY) / 2;
        }
      }
    }
  }
}

export function layout(nodes: { id: string; title: string }[], links: Link[], aspect: number): Map<string, Point> {
  // a spiral start, so that the same data always draws the same picture
  const points = nodes.map(({ id, title }, index) => {
    const angle = index * 2.4;
    const radius = 30 * Math.sqrt(index + 1);
    const width = Math.max(70, title.length * 7.6 + 24);
    return { id, width, x: radius * Math.cos(angle), y: radius * Math.sin(angle) };
  });
  const byId = new Map(points.map((point) => [point.id, point]));

  for (let step = 0; step < STEPS; step += 1) {
    const heat = 12 * (1 - step / STEPS) + 0.5;
    const moves = points.map((point) => ({ x: (-point.x * GRAVITY) / aspect, y: -point.y * GRAVITY * aspect }));
    for (let i = 0; i < points.length; i += 1) {
      for (let j = i + 1; j < points.length; j += 1) {
        const dx = points[i].x - points[j].x || 0.01;
        const dy = points[i].y - points[j].y || 0.01;
        const push = (IDEAL * IDEAL) / (dx * dx + dy * dy);
        moves[i].x += dx * push;
        moves[i].y += dy * push;
        moves[j].x -= dx * push;
        moves[j].y -= dy * push;
      }
    }
    const index = new Map(points.map((point, position) => [point.id, position]));
    for (const link of links) {
      const from = byId.get(link.source);
      const to = byId.get(link.target);
      if (from === undefined || to === undefined) {
        continue;
      }
      const dx = to.x - from.x;
      const dy = to.y - from.y;
      const pull = Math.sqrt(dx * dx + dy * dy) / IDEAL;
      const a = moves[index.get(link.source) ?? 0];
      const b = moves[index.get(link.target) ?? 0];
      a.x += dx * pull;
      a.y += dy * pull;
      b.x -= dx * pull;
      b.y -= dy * pull;
    }
    points.forEach((point, position) => {
      const move = moves[position];
      const length = Math.sqrt(move.x * move.x + move.y * move.y) || 1;
      point.x += (move.x / length) * Math.min(length, heat);
      point.y += (move.y / length) * Math.min(length, heat);
    });
  }
  separate(points);
  return new Map(points.map((point) => [point.id, { x: point.x, y: point.y }]));
}
