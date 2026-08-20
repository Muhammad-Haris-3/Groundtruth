// Figures drawn as plain SVG, with no charting library.
//
// Not minimalism for its own sake. The author's portfolio site renders five bar
// charts through recharts 3.9 under React 19, and every one of them drew axes,
// gridlines, legends and tooltips while drawing no bars at all — the entry
// animation never ticks, and a bar animating its height up from zero stays at
// zero. Axes are cheap; a chart library that silently omits the data is not.
//
// These are server-rendered SVG. There is no animation to fail, no client
// bundle, and what is in the markup is what appears. Colours are CSS custom
// properties, so both themes are drawn by the same markup.

const MONO = "var(--font-mono)";

/* ═══ GAP GAUGE ═════════════════════════════════════════════════════════════
   The signature figure, and the one that states the project. A known answer is
   drawn as a datum line; every estimate is a mark placed against it, and the
   distance is the reading. A chart of the four values alone would let the eye
   compare them to each other, which is not the comparison being made. */

export type Mark = {
  name: string;
  detail?: string;
  value: number;
  tone: "truth" | "miss" | "plain";
};

export function GapGauge({
  truth,
  truthName,
  marks,
  label,
}: {
  truth: number;
  truthName: string;
  marks: Mark[];
  label: string;
}) {
  const width = 760;
  const rowH = 56;
  const pad = { top: 52, right: 104, bottom: 40, left: 222 };
  const height = pad.top + marks.length * rowH + pad.bottom;
  const innerW = width - pad.left - pad.right;

  const values = [truth, ...marks.map((m) => m.value), 0];
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const span = hi - lo || 1;
  const xMin = lo - span * 0.12;
  const xMax = hi + span * 0.12;
  const x = (v: number) => pad.left + ((v - xMin) / (xMax - xMin)) * innerW;

  const colour = (tone: Mark["tone"]) =>
    tone === "truth" ? "var(--truth)" : tone === "miss" ? "var(--miss)" : "var(--ink-2)";

  // Ticks every five points, and never so many that the labels collide.
  const step = xMax - xMin > 40 ? 10 : 5;
  const ticks: number[] = [];
  for (let t = Math.ceil(xMin / step) * step; t <= xMax; t += step) ticks.push(t);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      {/* the scale */}
      {ticks.map((t) => (
        <g key={t}>
          <line
            x1={x(t)}
            x2={x(t)}
            y1={pad.top - 14}
            y2={height - pad.bottom}
            stroke="var(--rule)"
            strokeWidth="1"
          />
          <text
            x={x(t)}
            y={height - pad.bottom + 16}
            textAnchor="middle"
            fontSize="10"
            fontFamily={MONO}
            fill="var(--ink-3)"
          >
            {t > 0 ? `+${t}` : t}
          </text>
        </g>
      ))}

      <line
        x1={x(0)}
        x2={x(0)}
        y1={pad.top - 14}
        y2={height - pad.bottom}
        stroke="var(--rule-3)"
        strokeWidth="1"
      />

      {/* the datum: the answer that already exists */}
      <line
        x1={x(truth)}
        x2={x(truth)}
        y1={pad.top - 34}
        y2={height - pad.bottom + 4}
        stroke="var(--truth)"
        strokeWidth="2"
      />
      <text
        x={x(truth) + 8}
        y={pad.top - 36}
        fontSize="10"
        fontFamily={MONO}
        letterSpacing="0.14em"
        fill="var(--truth)"
      >
        {truthName.toUpperCase()}
      </text>

      {marks.map((m, i) => {
        const cy = pad.top + i * rowH + rowH / 2;
        const c = colour(m.tone);
        const gap = m.value - truth;
        const isTruth = m.tone === "truth";
        return (
          <g key={m.name}>
            <text
              x={pad.left - 18}
              y={m.detail ? cy - 1 : cy + 4}
              textAnchor="end"
              fontSize="12.5"
              fill="var(--ink)"
            >
              {m.name}
            </text>
            {m.detail && (
              <text
                x={pad.left - 18}
                y={cy + 14}
                textAnchor="end"
                fontSize="10"
                fontFamily={MONO}
                fill="var(--ink-3)"
              >
                {m.detail}
              </text>
            )}

            {/* the reading: how far this estimate sits from the known answer */}
            {!isTruth && (
              <>
                <line
                  x1={x(truth)}
                  x2={x(m.value)}
                  y1={cy}
                  y2={cy}
                  stroke={c}
                  strokeWidth="1.5"
                  strokeDasharray="3 3"
                  opacity="0.75"
                />
                <text
                  x={(x(truth) + x(m.value)) / 2}
                  y={cy - 10}
                  textAnchor="middle"
                  fontSize="9.5"
                  fontFamily={MONO}
                  letterSpacing="0.06em"
                  fill="var(--ink-3)"
                >
                  {Math.abs(gap).toFixed(1)} PTS OFF
                </text>
              </>
            )}

            <circle cx={x(m.value)} cy={cy} r={isTruth ? 6 : 5} fill={c} />
            {isTruth && <circle cx={x(m.value)} cy={cy} r="10" fill="none" stroke={c} strokeWidth="1.5" />}

            <text
              x={width - pad.right + 14}
              y={cy + 4}
              fontSize="12.5"
              fontFamily={MONO}
              fill={c}
            >
              {m.value >= 0 ? "+" : "−"}
              {Math.abs(m.value).toFixed(1)}%
            </text>
          </g>
        );
      })}

      <text
        x={pad.left + innerW / 2}
        y={height - 4}
        textAnchor="middle"
        fontSize="10"
        fontFamily={MONO}
        letterSpacing="0.1em"
        fill="var(--ink-4)"
      >
        RELATIVE EFFECT ON NEWCOMER ACTIVATION, %
      </text>
    </svg>
  );
}

/* ═══ EVENT STUDY ═══════════════════════════════════════════════════════════ */

type EventPoint = { rel: number; att: number; lo: number; hi: number };

export function EventStudy({
  series,
  height = 280,
  label,
}: {
  series: EventPoint[];
  height?: number;
  label: string;
}) {
  const points = series.filter((p) => p.rel >= -12 && p.rel <= 12).sort((a, b) => a.rel - b.rel);
  if (points.length === 0) return null;

  const width = 760;
  const pad = { top: 22, right: 18, bottom: 42, left: 54 };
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
    <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      {ticks.map((t, i) => (
        <g key={i}>
          <line
            x1={pad.left}
            x2={width - pad.right}
            y1={y(t)}
            y2={y(t)}
            stroke="var(--rule)"
            strokeWidth="1"
          />
          <text
            x={pad.left - 9}
            y={y(t) + 4}
            textAnchor="end"
            fontSize="10"
            fontFamily={MONO}
            fill="var(--ink-3)"
          >
            {(t * 100).toFixed(1)}
          </text>
        </g>
      ))}

      {/* zero, and the month the feature was switched on */}
      <line
        x1={pad.left}
        x2={width - pad.right}
        y1={y(0)}
        y2={y(0)}
        stroke="var(--rule-3)"
        strokeWidth="1"
        strokeDasharray="4 3"
      />
      <rect
        x={x(0)}
        y={pad.top}
        width={width - pad.right - x(0)}
        height={innerH}
        fill="var(--brass-tint)"
      />
      <line
        x1={x(0)}
        x2={x(0)}
        y1={pad.top}
        y2={height - pad.bottom}
        stroke="var(--brass)"
        strokeWidth="1.5"
      />
      <text
        x={x(0) + 8}
        y={pad.top + 12}
        fontSize="10"
        fontFamily={MONO}
        letterSpacing="0.12em"
        fill="var(--brass)"
      >
        SWITCHED ON
      </text>

      {points.map((p) => {
        const crosses = p.lo <= 0 && 0 <= p.hi;
        const c = p.rel < 0 ? "var(--ink-3)" : crosses ? "var(--ink)" : "var(--truth)";
        return (
          <g key={p.rel}>
            <line
              x1={x(p.rel)}
              x2={x(p.rel)}
              y1={y(p.lo)}
              y2={y(p.hi)}
              stroke={c}
              strokeWidth="1.5"
              opacity="0.5"
            />
            <circle cx={x(p.rel)} cy={y(p.att)} r="3.4" fill={c} />
          </g>
        );
      })}

      {points
        .filter((p) => p.rel % 3 === 0)
        .map((p) => (
          <text
            key={p.rel}
            x={x(p.rel)}
            y={height - pad.bottom + 17}
            textAnchor="middle"
            fontSize="10"
            fontFamily={MONO}
            fill="var(--ink-3)"
          >
            {p.rel > 0 ? `+${p.rel}` : p.rel}
          </text>
        ))}

      <text
        x={pad.left + innerW / 2}
        y={height - 5}
        textAnchor="middle"
        fontSize="10"
        fontFamily={MONO}
        letterSpacing="0.1em"
        fill="var(--ink-4)"
      >
        MONTHS RELATIVE TO SWITCH-ON
      </text>
    </svg>
  );
}

/* ═══ ROLLOUT STRIP ═════════════════════════════════════════════════════════
   Every wiki as one mark, placed on the month it was switched on. The eleven
   whose timing was chosen rather than assigned are drawn in the miss colour,
   which is the fastest way to see that they are not spread evenly through the
   rollout — they sit at the front of it. */

export function RolloutStrip({
  cohorts,
  flagged,
  label,
}: {
  cohorts: [string, string[]][];
  flagged: (wiki: string) => boolean;
  label: string;
}) {
  const width = 760;
  const pad = { top: 30, right: 16, bottom: 44, left: 16 };
  const colW = (width - pad.left - pad.right) / cohorts.length;
  const dot = 9;
  const gap = 5;
  const tallest = Math.max(...cohorts.map(([, w]) => w.length));
  const height = pad.top + tallest * (dot + gap) + pad.bottom;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      <line
        x1={pad.left}
        x2={width - pad.right}
        y1={pad.top - 12}
        y2={pad.top - 12}
        stroke="var(--rule-2)"
        strokeWidth="1"
      />

      {cohorts.map(([month, wikis], i) => {
        const cx = pad.left + i * colW + colW / 2;
        const chosen = wikis.filter((w) => flagged(`${w}wiki`)).length;
        return (
          <g key={month}>
            <line
              x1={cx}
              x2={cx}
              y1={pad.top - 16}
              y2={pad.top - 8}
              stroke="var(--rule-3)"
              strokeWidth="1"
            />
            {wikis.map((w, j) => (
              <rect
                key={w}
                x={cx - dot / 2}
                y={pad.top + j * (dot + gap)}
                width={dot}
                height={dot}
                rx="1.5"
                fill={flagged(`${w}wiki`) ? "var(--miss)" : "var(--truth)"}
                opacity={flagged(`${w}wiki`) ? 0.95 : 0.62}
              >
                <title>
                  {w} · {month}
                  {flagged(`${w}wiki`) ? " · timing chosen" : ""}
                </title>
              </rect>
            ))}
            <text
              x={cx}
              y={height - pad.bottom + 18}
              textAnchor="middle"
              fontSize="9.5"
              fontFamily={MONO}
              fill={chosen > 0 ? "var(--ink-2)" : "var(--ink-3)"}
              transform={`rotate(-52 ${cx} ${height - pad.bottom + 18})`}
            >
              {month}
            </text>
          </g>
        );
      })}

      <text x={pad.left} y={14} fontSize="10" fontFamily={MONO} letterSpacing="0.12em" fill="var(--ink-4)">
        ONE MARK PER WIKI, PLACED ON THE MONTH IT WAS SWITCHED ON
      </text>
    </svg>
  );
}
