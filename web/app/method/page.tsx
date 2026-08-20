import { PRIMARY, estimates } from "../../lib/results";

export const metadata = { title: "Method — Groundtruth" };

export default function Method() {
  const bacon = estimates.samples.full.bacon[PRIMARY];
  const twfe = estimates.samples.full.twfe[PRIMARY];
  const cs = estimates.samples.full.outcomes[PRIMARY];

  return (
    <>
      <span className="kicker">The method</span>
      <h1>How an effect is read out of a rollout</h1>
      <p className="lede">
        No experiment, no control group that stayed untreated forever — and still an answer, if the
        timing can be defended.
      </p>

      <h2>The idea, in two shops</h2>
      <p>
        Two similar shops. In June, shop A puts up a new sign; shop B does not. A&rsquo;s sales go
        from 100 to 130. B&rsquo;s go from 100 to 120.
      </p>
      <p>
        Did the sign work? The naive answer is +30. But B gained +20 with no sign — summer was simply
        good. The sign is worth <strong>+10</strong>. Shop B tells you what would have happened to A
        anyway, and you subtract it.
      </p>
      <p>
        Here, the shops are Wikipedia language editions and the sign is a tool suggesting links for
        new editors to add. The outcome is <strong>activation</strong>: the share of newly registered
        accounts that make a first article edit, that sticks, within 24 hours.
      </p>

      <h2>Why the timing is usable</h2>
      <p>
        Wikimedia deployed the feature in eighteen rounds, and the rounds went{" "}
        <strong>alphabetically by language code</strong>. Round 8 was{" "}
        <code>ff, fi, fj, fo, ga, gd, gl, gu, gv</code>; round 9 was{" "}
        <code>ha, hak, haw, hr, ht, ia, ig, is, jv</code>.
      </p>
      <p>
        A language&rsquo;s position in the alphabet is not plausibly related to how its newcomers
        behave. That is the identifying assumption, and it is unusually defensible — in most rollouts
        the largest or most important units go first, which correlates with everything and destroys
        identification.
      </p>
      <div className="callout">
        <p>
          It is an assumption, not a fact. The <a href="/tests">eight checks</a> exist to attack it,
          and two of them succeed.
        </p>
      </div>

      <h2>Not-yet-treated, because there is no never-treated</h2>
      <p>
        By January 2026 every supported Wikipedia had the feature. There is no group that stayed
        untreated to compare against, so each wiki is compared against those{" "}
        <strong>not yet</strong> treated at that moment — wikis further down the alphabet, waiting
        their turn.
      </p>
      <p className="note">
        A design demanding pure controls would have nothing to compare against, and manufacturing one
        by quietly dropping late adopters is how a never-treated group gets invented.
      </p>

      <h2>Why not the standard method</h2>
      <p>
        The usual approach is two-way fixed effects: one regression with a dummy for wiki, a dummy
        for month, and a dummy for treated. Under staggered timing it is a weighted average of every
        two-group comparison the data admits — including comparisons where an{" "}
        <strong>already-treated</strong> wiki serves as the control for a later-treated one.
      </p>
      <p>
        Those are the <em>forbidden</em> comparisons. If the effect changes over time they enter with
        the wrong sign, and enough of them can flip the headline.
      </p>

      <div className="cells">
        <div>
          <div className="stat-value bad">{(bacon.forbidden_weight * 100).toFixed(0)}%</div>
          <div className="stat-label">weight on forbidden comparisons</div>
        </div>
        <div>
          <div className="stat-value">+{(twfe.coef * 100).toFixed(2)}</div>
          <div className="stat-label">two-way fixed effects, pp</div>
        </div>
        <div>
          <div className="stat-value">+{(cs.att * 100).toFixed(2)}</div>
          <div className="stat-label">Callaway–Sant&rsquo;Anna, pp</div>
        </div>
      </div>

      <p>
        Nearly half the weight in the method most analyses reach for rests on comparisons that are
        invalid here. With ten treatment waves and no never-treated group, that is not an edge case —
        it is most of the estimator.
      </p>
      <p className="note">
        It is reported anyway, beside the correct one, because it is what most analyses would do. The
        gap between them is a finding rather than an embarrassment.
      </p>

      <h2>What is being counted</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Outcome</th>
              <th>Definition</th>
            </tr>
          </thead>
          <tbody>
            <tr className="emph">
              <td>
                Activation <span className="pill">primary</span>
              </td>
              <td>Share of accounts making a first non-reverted article edit within 24 hours</td>
            </tr>
            <tr>
              <td>Retention</td>
              <td>Share making another non-reverted article edit between 24 hours and 15 days</td>
            </tr>
            <tr>
              <td>Edit volume</td>
              <td>Mean non-reverted article edits per registered account within 15 days</td>
            </tr>
            <tr>
              <td>Revert rate</td>
              <td>Share of their article edits that were reverted</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="note">
        &ldquo;Non-reverted&rdquo; matches how the trial defined a constructive edit. Bots and
        non-article pages are excluded. One outcome was named as primary in advance so that the
        largest of four could not become the headline afterwards.
      </p>

      <h2>The count that nearly went wrong</h2>
      <p>
        The denominator is accounts that registered — including those that never edited, which is why
        registration events are read at all rather than inferring newcomers from editors.
      </p>
      <p>
        The first attempt counted <strong>every</strong> account-creation event and came out at 3.4×
        Wikimedia&rsquo;s own published figure, drifting from 1.9× in 2021 to 11.9× in 2026. The
        cause is unified login, which creates an account automatically the first time an existing
        editor visits another language wiki.
      </p>
      <div className="callout truth">
        <p>
          Those are registrations in the database and established editors in fact. A denominator
          inflated by a factor that <em>grows over time</em>, in a design that reads changes over
          time, would not have looked like an error. Restricting to self-created accounts reproduced
          Wikimedia&rsquo;s figure to <strong>0.016%</strong> across 2,046 wiki-months.
        </p>
      </div>
    </>
  );
}
