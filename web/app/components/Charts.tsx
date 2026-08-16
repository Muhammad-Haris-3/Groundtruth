// Charts drawn as plain SVG, with no charting library.
//
// Not minimalism for its own sake. The author's portfolio site renders five bar
// charts through recharts 3.9 under React 19, and every one of them drew axes,
// gridlines, legends and tooltips while drawing no bars at all — the entry
// animation never ticks, and a bar animating its height up from zero stays at
// zero. Axes are cheap; a chart library that silently omits the data is not.
//
// These are server-rendered SVG. There is no animation to fail, no client
// bundle, and what is in the markup is what appears.

type EventPoint = { rel: number; att: number; lo: number; hi: number };

export function EventStudy({
  series,
  height = 260,
  label,
}: {
  series: EventPoint[];
  height?: number;
  label: string;
}) {
  const points = series.filter((p) => p.rel >= -12 && p.rel <= 12).sort((a, b) => a.rel - b.rel);
  if (points.length === 0) return null;

  const width = 720;
  const pad = { top: 16, right: 16, bottom: 34, left: 52 };
  const innerW = width - pad.left - pad.right;
  const innerH = height - pad.top - pad.bottom;

  const lo = Math.min(...points.map((p) => p.lo));
  const hi = Math.max(...points.map((p) => p.hi));
  const span = hi - lo || 1;
  const yMin = lo - span * 0.08;
  const yMax = hi + span * 0.08;

  const relMin = points[0].rel;
  const relMax = points[points.length - 1].rel;

  const x = (rel: number) => pad.left + ((rel - relMin) / (relMax - relMin || 1)) * innerW;
  const y = (v: number) => pad.top + (1 - (v - yMin) / (yMax - yMin)) * innerH;

  const ticks = [yMin, (yMin + yMax) / 2, yMax];

  return (
    <figure>
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
        {ticks.map((t, i) => (
          <g key={i}>
            <line
              x1={pad.left}
              x2={width - pad.right}
              y1={y(t)}
              y2={y(t)}
              stroke="var(--line)"
              strokeWidth="1"
            />
            <text x={pad.left - 8} y={y(t) + 4} textAnchor="end" fontSize="11" fill="var(--muted)">
              {(t * 100).toFixed(1)}
            </text>
          </g>
        ))}

        {/* zero, and the moment treatment starts */}
        <line
          x1={pad.left}
          x2={width - pad.right}
          y1={y(0)}
          y2={y(0)}
          stroke="var(--muted)"
          strokeWidth="1"
          strokeDasharray="4 3"
        />
        <line
          x1={x(0)}
          x2={x(0)}
          y1={pad.top}
          y2={height - pad.bottom}
          stroke="var(--accent)"
          strokeWidth="1"
          strokeDasharray="5 4"
        />
        <text x={x(0) + 6} y={pad.top + 11} fontSize="11" fill="var(--accent)">
          switched on
        </text>

        {points.map((p) => {
          const crosses = p.lo <= 0 && 0 <= p.hi;
          const colour = p.rel < 0 ? "var(--muted)" : crosses ? "var(--fg)" : "var(--ok)";
          return (
            <g key={p.rel}>
              <line
                x1={x(p.rel)}
                x2={x(p.rel)}
                y1={y(p.lo)}
                y2={y(p.hi)}
                stroke={colour}
                strokeWidth="1.5"
                opacity="0.55"
              />
              <circle cx={x(p.rel)} cy={y(p.att)} r="3.4" fill={colour} />
            </g>
          );
        })}

        {points
          .filter((p) => p.rel % 3 === 0)
          .map((p) => (
            <text
              key={p.rel}
              x={x(p.rel)}
              y={height - pad.bottom + 16}
              textAnchor="middle"
              fontSize="11"
              fill="var(--muted)"
            >
              {p.rel > 0 ? `+${p.rel}` : p.rel}
            </text>
          ))}
        <text
          x={pad.left + innerW / 2}
          y={height - 4}
          textAnchor="middle"
          fontSize="11"
          fill="var(--dim)"
        >
          months relative to switch-on
        </text>
      </svg>
    </figure>
  );
}

export function EffectBars({
  rows,
  label,
}: {
  rows: { name: string; value: number; lo?: number; hi?: number; tone: "truth" | "bad" | "plain" }[];
  label: string;
}) {
  const width = 720;
  const rowH = 46;
  const pad = { top: 10, right: 90, bottom: 26, left: 250 };
  const height = pad.top + rows.length * rowH + pad.bottom;
  const innerW = width - pad.left - pad.right;

  const values = rows.flatMap((r) => [r.value, r.lo ?? r.value, r.hi ?? r.value]);
  const max = Math.max(...values, 0) * 1.12;
  const min = Math.min(...values, 0) * 1.12;
  const x = (v: number) => pad.left + ((v - min) / (max - min || 1)) * innerW;

  const tone = (t: string) =>
    t === "truth" ? "var(--ok)" : t === "bad" ? "var(--bad)" : "var(--accent)";

  return (
    <figure>
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
        <line
          x1={x(0)}
          x2={x(0)}
          y1={pad.top}
          y2={height - pad.bottom}
          stroke="var(--muted)"
          strokeWidth="1"
        />
        {rows.map((r, i) => {
          const cy = pad.top + i * rowH + rowH / 2;
          const colour = tone(r.tone);
          return (
            <g key={r.name}>
              <text x={pad.left - 12} y={cy + 4} textAnchor="end" fontSize="12.5" fill="var(--fg)">
                {r.name}
              </text>
              {r.lo !== undefined && r.hi !== undefined && (
                <line
                  x1={x(r.lo)}
                  x2={x(r.hi)}
                  y1={cy}
                  y2={cy}
                  stroke={colour}
                  strokeWidth="1.5"
                  opacity="0.45"
                />
              )}
              <rect
                x={Math.min(x(0), x(r.value))}
                y={cy - 8}
                width={Math.max(2, Math.abs(x(r.value) - x(0)))}
                height="16"
                fill={colour}
                rx="2"
              />
              <text x={width - pad.right + 10} y={cy + 4} fontSize="12.5" fill={colour}>
                {r.value >= 0 ? "+" : "−"}
                {Math.abs(r.value).toFixed(1)}%
              </text>
            </g>
          );
        })}
      </svg>
    </figure>
  );
}
