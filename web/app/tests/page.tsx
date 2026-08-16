import { PRIMARY, falsification, falsificationR3R5 } from "../../lib/results";

export const metadata = { title: "Tests — Groundtruth" };

function Verdict({ passed, text }: { passed: boolean; text: string }) {
  return <span className={`tag ${passed ? "ok" : "bad"}`}>{text}</span>;
}

export default function Tests() {
  const full = falsification.samples.full;
  const subset = falsification.samples.alphabetical_R8;
  const eleven = falsification.samples.excluded_eleven;
  const r3 = falsificationR3R5.R3_placebo_outcome;
  const r5 = falsificationR3R5.R5_threshold;

  const leaveOut = full.R4_leave_one_out.map((r) => r.att);
  const r4Lo = Math.min(...leaveOut) * 100;
  const r4Hi = Math.max(...leaveOut) * 100;

  return (
    <>
      <h1>Eight checks, fixed before any data</h1>
      <p className="tagline">
        Each was written into the pre-registration before a single figure existed, and each is
        published whatever it showed. Two failed.
      </p>

      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Check</th>
              <th>What it asks</th>
              <th>Result</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>R-1 <span className="dim">kill criterion</span></td>
              <td>Were the groups on parallel paths beforehand?</td>
              <td>
                <Verdict passed={!full.R1_pretrends.rejects_at_05} text="passed" />{" "}
                <span className="dim">p = {full.R1_pretrends.p_value.toFixed(3)}</span>
              </td>
            </tr>
            <tr>
              <td>R-2</td>
              <td>Fake the dates 18 months early — does it still find an effect?</td>
              <td>
                <Verdict passed={false} text="failed" />{" "}
                <span className="dim">on the careful sample</span>
              </td>
            </tr>
            <tr>
              <td>R-3</td>
              <td>Test people the feature is never offered to</td>
              <td>
                <Verdict passed={true} text="passed" /> <span className="dim">no effect</span>
              </td>
            </tr>
            <tr>
              <td>R-4</td>
              <td>Drop each rollout wave in turn</td>
              <td>
                <Verdict passed={false} text="fragile" />{" "}
                <span className="dim">
                  +{r4Lo.toFixed(1)} to +{r4Hi.toFixed(1)} pp
                </span>
              </td>
            </tr>
            <tr>
              <td>R-5</td>
              <td>Change the wiki-size cutoff</td>
              <td>
                <Verdict passed={false} text="significance moves" />
              </td>
            </tr>
            <tr>
              <td>R-6</td>
              <td>Was rollout timing related to prior trends?</td>
              <td>
                <Verdict passed={false} text="failed" />{" "}
                <span className="dim">p = {full.R6_balance?.trend.p_value.toFixed(3)}</span>
              </td>
            </tr>
            <tr>
              <td>R-7</td>
              <td>Did wikis change <em>before</em> the switch?</td>
              <td>
                <Verdict passed={!full.R7_anticipation.rejects_at_05} text="passed" />{" "}
                <span className="dim">p = {full.R7_anticipation.p_value.toFixed(3)}</span>
              </td>
            </tr>
            <tr>
              <td>R-8</td>
              <td>Restrict to alphabetically-timed wikis</td>
              <td>
                <Verdict passed={false} text="effect disappears" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2>R-1 — the one that could have ended it</h2>
      <p>
        Difference-in-differences rests on the treated and untreated groups having been on parallel
        paths before treatment. If they were not, any divergence afterwards may be the paths rather
        than the treatment.
      </p>
      <p>
        This was written as a <strong>kill criterion</strong>: had it failed, no causal estimate
        would be published at all and the project would report the failure instead. It is tested
        jointly across all eleven pre-treatment months, because eleven separate tests throw one false
        alarm by chance and a design should not be condemned by whichever month wandered.
      </p>

      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Sample</th>
              <th className="num">Wald</th>
              <th className="num">p</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            {[
              ["Full panel, 31 wikis", full],
              ["Alphabetically-timed, 20", subset],
              ["The excluded eleven", eleven],
            ].map(([label, s]) => {
              const sample = s as typeof full;
              return (
                <tr key={label as string}>
                  <td>{label as string}</td>
                  <td className="num">{sample.R1_pretrends.wald.toFixed(2)}</td>
                  <td className="num">{sample.R1_pretrends.p_value.toFixed(3)}</td>
                  <td>
                    <Verdict passed={!sample.R1_pretrends.rejects_at_05} text="passed" />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="note">
        It passed. That permits a causal estimate to be published — and the rest of this page is why
        that permission is worth less than it sounds.
      </p>

      <h2>R-2 — it fails where it matters most</h2>
      <p>
        Move every treatment date eighteen months earlier, into a period when nothing had happened,
        and keep only the genuine pre-treatment months. A method that works finds nothing.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Sample</th>
              <th className="num">Placebo effect</th>
              <th className="num">95% interval</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Full panel</td>
              <td className="num">+{((full.R2_placebo_timing.att ?? 0) * 100).toFixed(2)} pp</td>
              <td className="num">
                {((full.R2_placebo_timing.ci_lo ?? 0) * 100).toFixed(2)} to +
                {((full.R2_placebo_timing.ci_hi ?? 0) * 100).toFixed(2)}
              </td>
              <td>
                <Verdict passed={true} text="null, as it should be" />
              </td>
            </tr>
            <tr>
              <td>Alphabetically-timed</td>
              <td className="num">+{((subset.R2_placebo_timing.att ?? 0) * 100).toFixed(2)} pp</td>
              <td className="num">
                +{((subset.R2_placebo_timing.ci_lo ?? 0) * 100).toFixed(2)} to +
                {((subset.R2_placebo_timing.ci_hi ?? 0) * 100).toFixed(2)}
              </td>
              <td>
                <Verdict passed={false} text="finds an effect" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="note">
        The failure lands on the sample nominated in advance as the trustworthy one. One construction
        note, offered as a caveat rather than a dismissal: the careful sample&rsquo;s cohorts are
        later, so shifting them back eighteen months leaves a thin slice to test on, and thin slices
        throw wide results.
      </p>

      <h2>R-3 — the reassuring one</h2>
      <p>
        Accounts more than a year old are never offered this feature. If the design finds an effect
        on <em>their</em> editing, it is picking up whatever else happened to those wikis at the
        time, and the newcomer result cannot be separated from it.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Sample</th>
              <th>Scale</th>
              <th className="num">Effect</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(r3).flatMap(([sample, byScale]) =>
              Object.entries(byScale).map(([scale, v]) => (
                <tr key={`${sample}-${scale}`}>
                  <td>{sample === "full" ? "Full panel" : "Alphabetically-timed"}</td>
                  <td className="dim">{scale}</td>
                  <td className="num">
                    {v.att >= 0 ? "+" : "−"}
                    {Math.abs(v.att).toFixed(scale === "log1p" ? 3 : 0)}
                  </td>
                  <td>
                    <Verdict passed={!v.excludes_zero} text={v.excludes_zero ? "moves" : "null"} />
                  </td>
                </tr>
              )),
            )}
          </tbody>
        </table>
      </div>
      <p className="note">
        Both the raw count and a log scale are shown because the pre-registration named an outcome
        and not a transformation — choosing one after seeing which was null would be choosing the
        answer.
      </p>

      <h2>R-5 — the answer depends on the cutoff</h2>
      <p>
        Wikis needed a minimum number of new accounts a month to enter the study. That threshold was
        fixed at 200 in advance, and described in the same document as arbitrary at the margin.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Cutoff</th>
              <th className="num">Wikis</th>
              <th className="num">Full panel</th>
              <th className="num">Alphabetically-timed</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(r5).map(([threshold, arms]) => (
              <tr key={threshold} className={threshold === "200" ? "emph" : undefined}>
                <td>
                  {threshold} / month
                  {threshold === "200" && <span className="dim"> — pre-registered</span>}
                </td>
                <td className="num">{arms.full.wikis}</td>
                <td className="num">
                  +{(arms.full.att * 100).toFixed(2)}{" "}
                  <span className={arms.full.excludes_zero ? "ok" : "muted"}>
                    {arms.full.excludes_zero ? "✓" : "—"}
                  </span>
                </td>
                <td className="num">
                  +{(arms.alphabetical_R8.att * 100).toFixed(2)}{" "}
                  <span className={arms.alphabetical_R8.excludes_zero ? "ok" : "muted"}>
                    {arms.alphabetical_R8.excludes_zero ? "✓" : "—"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="note">
        The point estimate is fairly stable. Its significance is not. The careful sample clears zero
        in exactly one arm, by a lower bound of{" "}
        {(r5["100"].alphabetical_R8.ci_lo * 100).toFixed(5)} percentage points — which is a reason to
        distrust that arm rather than adopt it. The 400 arm has 19 wikis, below the study&rsquo;s own
        minimum of 20, so it is underpowered by construction rather than by result.
      </p>

      <h2>R-6 — timing was related to prior trends</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Characteristic before treatment</th>
              <th className="num">Slope per month</th>
              <th className="num">p</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            {full.R6_balance &&
              Object.entries(full.R6_balance)
                .filter(([k]) => k !== "n_wikis")
                .map(([k, v]) => (
                  <tr key={k}>
                    <td>{k}</td>
                    <td className="num">{v.slope_per_month.toFixed(5)}</td>
                    <td className="num">{v.p_value.toFixed(3)}</td>
                    <td>
                      <Verdict
                        passed={!v.significant_at_05}
                        text={v.significant_at_05 ? "imbalanced" : "balanced"}
                      />
                    </td>
                  </tr>
                ))}
          </tbody>
        </table>
      </div>
      <p>
        Later-treated wikis were <strong>already moving differently</strong> before treatment. The
        whole design rests on the alphabet knowing nothing about newcomer retention; on trend, it
        appears to.
      </p>
      <p className="note">
        This does not contradict R-1. The event study lines wikis up on time relative to their own
        switch-on; this regression asks whether the timing itself correlates with prior trajectory. A
        design can pass the first and fail the second, and this one does.
      </p>
    </>
  );
}
