import Link from "next/link";

import { EventStudy, GapGauge } from "./components/Charts";
import { PRIMARY, comparison, estimates, falsification, pct } from "../lib/results";

export default function Finding() {
  const trial = comparison.trial;
  const full = comparison.estimates[0];
  const subset = comparison.estimates[1];
  const twfe = estimates.samples.full.twfe[PRIMARY];
  const twfeRelative = (twfe.coef / full.base_rate) * 100;
  const eleven = falsification.samples.excluded_eleven.att;
  const events = estimates.samples.alphabetical_R8.outcomes[PRIMARY].event_study;

  const carefulGap = Math.abs(subset.relative_pct - trial.relative_pct);
  const sloppyGap = Math.abs(full.relative_pct - trial.relative_pct);

  return (
    <>
      <span className="kicker">The finding</span>
      <h1>The wrong analysis matched the experiment. The right one didn&rsquo;t.</h1>
      <p className="lede">
        An effect estimated from observational data, then marked against the randomised trial that
        already measured it.
      </p>

      <p>
        Wikipedia built a tool helping brand-new editors add their first link, and switched it on for
        different language editions at different times between 2021 and 2025. Separately they ran a
        randomised trial of it and <strong>published the answer</strong>.
      </p>
      <p>
        That makes an unusual thing possible. An observational estimate normally cannot be scored,
        because nobody knows the truth. Here it can.
      </p>

      <div className="verdict">
        <div className="is-truth">
          <div className="verdict-label">The trial · already known</div>
          <div className="verdict-value">{pct(trial.relative_pct)}</div>
          <p className="verdict-sub">
            Ten wikis, randomised, run and published by Wikimedia before any of this existed. It is
            the answer to mark against.
          </p>
        </div>
        <div className="is-miss">
          <div className="verdict-label">The careful estimate</div>
          <div className="verdict-value">{pct(subset.relative_pct)}</div>
          <p className="verdict-sub">
            Twenty wikis whose rollout order the alphabet decided — and{" "}
            <strong>not distinguishable from zero</strong>.
          </p>
        </div>
        <div className="is-gap">
          <div className="verdict-label">The reading</div>
          <div className="verdict-value">{carefulGap.toFixed(1)} pts</div>
          <p className="verdict-sub">
            off the known answer. The <em>sloppy</em> estimate came within {sloppyGap.toFixed(1)} —
            and was wrong for reasons that had nothing to do with being right.
          </p>
        </div>
      </div>

      <h2>Four answers to the same question</h2>

      <figure>
        <div className="fig-head">
          <span className="fig-title">Figure 1 · each estimate marked against the trial</span>
          <span className="fig-key">
            <span>
              <i style={{ color: "var(--truth)" }} />
              known answer
            </span>
            <span>
              <i style={{ color: "var(--miss)" }} />
              contaminated
            </span>
            <span>
              <i style={{ color: "var(--ink-2)" }} />
              defensible
            </span>
          </span>
        </div>
        <GapGauge
          label="Estimated relative effect on newcomer activation, by analysis, against the trial"
          truth={trial.relative_pct}
          truthName={`trial · ${pct(trial.relative_pct)}`}
          marks={[
            {
              name: "Randomised trial",
              detail: "10 wikis · the truth",
              value: trial.relative_pct,
              tone: "truth",
            },
            {
              name: "Obvious analysis",
              detail: "all 31 wikis",
              value: full.relative_pct,
              tone: "miss",
            },
            {
              name: "Two-way fixed effects",
              detail: "the standard method",
              value: twfeRelative,
              tone: "miss",
            },
            {
              name: "Careful analysis",
              detail: "20 alphabetically-timed wikis",
              value: subset.relative_pct,
              tone: "plain",
            },
          ]}
        />
        <figcaption>
          The two analyses that land nearest the trial are the two that should not be believed. The
          one built to be defensible sits {carefulGap.toFixed(1)} points below it, and its interval
          covers zero.
        </figcaption>
      </figure>

      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Analysis</th>
              <th className="num">Effect</th>
              <th className="num">Relative</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            <tr className="emph">
              <td>
                Randomised trial <span className="dim">10 wikis</span>
              </td>
              <td className="num">+{trial.effect_pp.toFixed(2)} pp</td>
              <td className="num">{pct(trial.relative_pct)}</td>
              <td>
                <span className="pill ok">the truth</span>
              </td>
            </tr>
            <tr>
              <td>
                Obvious analysis <span className="dim">all 31 wikis</span>
              </td>
              <td className="num">+{full.att_pp.toFixed(2)} pp</td>
              <td className="num">{pct(full.relative_pct)}</td>
              <td>
                <span className="pill bad">contaminated</span>
              </td>
            </tr>
            <tr>
              <td>
                Two-way fixed effects <span className="dim">the standard method</span>
              </td>
              <td className="num">+{(twfe.coef * 100).toFixed(2)} pp</td>
              <td className="num">{pct(twfeRelative)}</td>
              <td>
                <span className="pill bad">
                  {(estimates.samples.full.bacon[PRIMARY].forbidden_weight * 100).toFixed(0)}%
                  forbidden
                </span>
              </td>
            </tr>
            <tr className="emph">
              <td>
                Careful analysis <span className="dim">20 alphabetically-timed wikis</span>
              </td>
              <td className="num">+{subset.att_pp.toFixed(2)} pp</td>
              <td className="num">{pct(subset.relative_pct)}</td>
              <td>
                <span className="pill warn">includes zero</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <p className="note">
        Relative effects use the pre-treatment activation rate on treated wikis, because a
        panel-wide average would already contain whatever the treatment did. The comparison is
        descriptive: different estimands, different wikis, a different period — so no test is applied
        to the difference.
      </p>

      <h2>Why the careful number is the one to trust</h2>

      <p>
        Wikipedia rolled the feature out <strong>in alphabetical order by language code</strong> —
        Finnish and Fijian together, then Croatian and Haitian, and so on. A language&rsquo;s
        position in the alphabet has nothing to do with how its newcomers behave, which is what lets
        a cause be separated from a coincidence.
      </p>
      <p>
        But <strong>eleven of the thirty-one wikis were not treated in alphabetical order.</strong>{" "}
        Nine were an early group the team picked deliberately; two large ones were held back.
        Measured on their own, those eleven show a <em>large, confident</em> effect. The twenty
        alphabetical ones show a small, uncertain one.
      </p>

      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Sample</th>
              <th className="num">Effect</th>
              <th className="num">95% interval</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>
                Eleven wikis whose timing was <em>chosen</em>
              </td>
              <td className="num">+{(eleven.att * 100).toFixed(2)} pp</td>
              <td className="num">
                +{(eleven.ci_lo * 100).toFixed(2)} to +{(eleven.ci_hi * 100).toFixed(2)}
              </td>
            </tr>
            <tr>
              <td>Twenty wikis timed by the alphabet</td>
              <td className="num">+{subset.att_pp.toFixed(2)} pp</td>
              <td className="num">
                {subset.ci_lo_pp.toFixed(2)} to +{subset.ci_hi_pp.toFixed(2)}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="callout miss">
        <p>
          That is backwards. Fewer wikis should give a <em>less</em> certain answer, not a bigger
          one. The effect is living in the wikis somebody chose the timing for — which is precisely
          the contamination the alphabetical ordering was meant to rule out.
        </p>
      </div>

      <h2>What happened around the switch</h2>

      <figure>
        <div className="fig-head">
          <span className="fig-title">Figure 2 · event study, alphabetically-timed wikis</span>
          <span className="fig-key">
            <span>
              <i style={{ color: "var(--ink-3)" }} />
              before
            </span>
            <span>
              <i style={{ color: "var(--ink)" }} />
              after, covers zero
            </span>
            <span>
              <i style={{ color: "var(--truth)" }} />
              after, clears zero
            </span>
          </span>
        </div>
        <EventStudy
          label="Effect on activation by month relative to switch-on, alphabetically-timed wikis"
          series={events}
        />
        <figcaption>
          Each point is the estimated effect that many months before or after the feature was
          switched on, with a 95% band covering the whole picture at once rather than each month
          separately. Nothing before the switch departs from zero — which is what makes the design
          usable — and nothing after it clearly departs either.
        </figcaption>
      </figure>

      <h2>What this does and does not show</h2>

      <div className="grid">
        <div className="card truth">
          <span className="pill ok">not shown</span>
          <h3>That the feature fails</h3>
          <p>
            The trial is better evidence than this and it found a real improvement. This design
            measures something different — <em>every</em> newcomer on a wiki that switched the
            feature on, most of whom never encountered it — so a smaller number was expected from the
            start, and was written down as the expected result before any data was collected.
          </p>
        </div>
        <div className="card miss">
          <span className="pill bad">not shown</span>
          <h3>That the method was validated</h3>
          <p>
            The method matched the trial only when it was done badly. An analyst running the obvious
            version would have got {pct(full.relative_pct)} against {pct(trial.relative_pct)},
            declared success, and been wrong — with nothing in the output to say so.
          </p>
        </div>
      </div>

      <p className="note">
        The <Link href="/tests">eight checks</Link> are what revealed it, and they were fixed{" "}
        <Link href="/about">before any data existed</Link>.
      </p>
    </>
  );
}
