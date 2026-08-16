import Link from "next/link";

import { EffectBars, EventStudy } from "./components/Charts";
import { PRIMARY, comparison, estimates, falsification, pct } from "../lib/results";

export default function Finding() {
  const trial = comparison.trial;
  const full = comparison.estimates[0];
  const subset = comparison.estimates[1];
  const twfe = estimates.samples.full.twfe[PRIMARY];
  const twfeRelative = (twfe.coef / full.base_rate) * 100;
  const eleven = falsification.samples.excluded_eleven.att;
  const events = estimates.samples.alphabetical_R8.outcomes[PRIMARY].event_study;

  return (
    <>
      <h1>The wrong analysis matched the experiment. The right one didn&rsquo;t.</h1>
      <p className="tagline">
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

      <div className="headline">
        <div className="big">
          The careful estimate: <strong>{pct(subset.relative_pct)}</strong> on whether a newcomer
          makes a first edit — and <strong>not distinguishable from zero</strong>. The trial found{" "}
          <strong>{pct(trial.relative_pct)}</strong>.
        </div>
        <p className="note" style={{ margin: 0 }}>
          The <em>sloppy</em> estimate came out at {pct(full.relative_pct)}, missing the trial by
          only {Math.abs(full.relative_pct - trial.relative_pct).toFixed(1)} points. It was wrong for
          reasons that had nothing to do with being right.
        </p>
      </div>

      <h2>Four answers to the same question</h2>

      <EffectBars
        label="Estimated relative effect on newcomer activation, by analysis"
        rows={[
          { name: "Randomised trial (10 wikis)", value: trial.relative_pct, tone: "truth" },
          { name: "Obvious analysis (31 wikis)", value: full.relative_pct, tone: "bad" },
          { name: "Two-way fixed effects", value: twfeRelative, tone: "bad" },
          { name: "Careful analysis (20 wikis)", value: subset.relative_pct, tone: "plain" },
        ]}
      />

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
                <span className="tag ok">the truth</span>
              </td>
            </tr>
            <tr>
              <td>
                Obvious analysis <span className="dim">all 31 wikis</span>
              </td>
              <td className="num">+{full.att_pp.toFixed(2)} pp</td>
              <td className="num">{pct(full.relative_pct)}</td>
              <td>
                <span className="tag bad">contaminated</span>
              </td>
            </tr>
            <tr>
              <td>
                Two-way fixed effects <span className="dim">the standard method</span>
              </td>
              <td className="num">+{(twfe.coef * 100).toFixed(2)} pp</td>
              <td className="num">{pct(twfeRelative)}</td>
              <td>
                <span className="tag bad">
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
                <span className="tag warn">includes zero</span>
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
              <td>Eleven wikis whose timing was <em>chosen</em></td>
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

      <p>
        That is backwards. Fewer wikis should give a <em>less</em> certain answer, not a bigger one.
        The effect is living in the wikis somebody chose the timing for — which is precisely the
        contamination the alphabetical ordering was meant to rule out.
      </p>

      <h2>What happened around the switch</h2>

      <EventStudy
        label="Effect on activation by month relative to switch-on, alphabetically-timed wikis"
        series={events}
      />
      <figcaption>
        Alphabetically-timed wikis. Each point is the estimated effect that many months before or
        after the feature was switched on, with a 95% band covering the whole picture at once rather
        than each month separately. Nothing before the switch departs from zero — which is what makes
        the design usable — and nothing after it clearly departs either.
      </figcaption>

      <h2>What this does and does not show</h2>

      <h3>It does not show the feature fails</h3>
      <p>
        The trial is better evidence than this and it found a real improvement. This design measures
        something different — <em>every</em> newcomer on a wiki that switched the feature on, most of
        whom never encountered it — so a smaller number was expected from the start, and was written
        down as the expected result before any data was collected.
      </p>

      <h3>It does not show the method was validated</h3>
      <p>
        The method matched the trial only when it was done badly. An analyst running the obvious
        version would have got {pct(full.relative_pct)} against {pct(trial.relative_pct)}, declared
        success, and been wrong — with nothing in the output to say so.
      </p>

      <p className="note">
        The <Link href="/tests">eight checks</Link> are what revealed it, and they were fixed{" "}
        <Link href="/about">before any data existed</Link>.
      </p>
    </>
  );
}
