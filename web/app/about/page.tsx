import { comparison, estimates, pct } from "../../lib/results";

export const metadata = { title: "About — Groundtruth" };

const REPO = "https://github.com/Muhammad-Haris-3/Groundtruth";

export default function About() {
  const trial = comparison.trial;
  const full = comparison.estimates[0];
  const gap = Math.abs(full.relative_pct - trial.relative_pct);

  return (
    <>
      <span className="kicker">The record</span>
      <h1>How this was kept honest</h1>
      <p className="lede">
        The design was committed before any outcome data existed, and the git history is what proves
        it.
      </p>

      <h2>The first commit contains one file</h2>
      <p>
        <code>PREREGISTRATION.md</code> — outcome definitions, the estimator, the wiki-inclusion
        threshold, all eight checks, and the expected result — was committed <strong>alone</strong>.
        Running <code>git ls-tree</code> at that commit returns that filename and nothing else.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Commit</th>
              <th>What it fixed</th>
            </tr>
          </thead>
          <tbody>
            <tr className="emph">
              <td>
                <a href={`${REPO}/commit/0ba9b80`}>
                  <code>0ba9b80</code>
                </a>
              </td>
              <td>The design, alone in the tree, before any data</td>
            </tr>
            <tr>
              <td>
                <a href={`${REPO}/commit/f0e01b5`}>
                  <code>f0e01b5</code>
                </a>
              </td>
              <td>The 31 wikis, before any outcome was downloaded</td>
            </tr>
            <tr>
              <td>
                <a href={`${REPO}/commit/e71b6cc`}>
                  <code>e71b6cc</code>
                </a>
              </td>
              <td>The estimate</td>
            </tr>
            <tr>
              <td>
                <a href={`${REPO}/commit/cb02699`}>
                  <code>cb02699</code>
                </a>
              </td>
              <td>The eight checks</td>
            </tr>
            <tr>
              <td>
                <a href={`${REPO}/commit/16b6760`}>
                  <code>16b6760</code>
                </a>
              </td>
              <td>The first time the trial&rsquo;s figures were used at all</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="note">
        That ordering is the whole claim. It is the only thing separating this from a number adjusted
        until it agreed, and anyone can check it.
      </p>

      <h2>The sentence that decided how this reads</h2>
      <div className="pull">
        <blockquote>
          If the estimate instead matches the experiment closely, that is <em>surprising</em> and is
          to be treated with suspicion rather than relief.
        </blockquote>
        <cite>PREREGISTRATION.md · committed before the number existed</cite>
      </div>
      <p>
        And the contaminated estimate did match — {pct(full.relative_pct)} against the
        trial&rsquo;s {pct(trial.relative_pct)}.
      </p>
      <p>
        Without that line on record, a {gap.toFixed(1)}-point miss is a validated method and a good
        day. With it, the match is evidence of a problem. It cost one sentence and it inverted the
        conclusion.
      </p>

      <h2>What was predicted, and what was found</h2>
      <div className="grid">
        <div className="card">
          <span className="pill">predicted</span>
          <h3>Dilution</h3>
          <p>
            The honest estimate would come out <strong>smaller</strong> than the trial&rsquo;s —
            because the trial measured newcomers who were <em>shown</em> the feature, while this
            measures every newcomer on a wiki that switched it on, most of whom never encountered it.
          </p>
        </div>
        <div className="card miss">
          <span className="pill bad">not predicted</span>
          <h3>Contamination</h3>
          <p>
            Found afterwards: eleven wikis whose rollout timing was chosen rather than assigned,
            inflating the full panel.
          </p>
        </div>
      </div>
      <p className="note">
        The two are kept apart deliberately. Dilution explains why an honest estimate sits below the
        trial; contamination explains why the dishonest one does not. Collapsing them into
        &ldquo;smaller because of dilution&rdquo; would make the contaminated figure look reasonable.
      </p>

      <h2>Things that went wrong</h2>
      <p>
        Recorded because a project claiming to be trustworthy about its result should be trustworthy
        about its mistakes.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Defect</th>
              <th>What it would have cost</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Used git author dates instead of commit dates</td>
              <td>Treatment dates wrong by up to two years, silently</td>
            </tr>
            <tr>
              <td>Counted auto-created accounts as newcomers</td>
              <td>A denominator inflated 3.4×, by a factor growing over time</td>
            </tr>
            <tr>
              <td>Treated deployment rounds as the treatment</td>
              <td>Four of sixteen wikis in one round never got the feature</td>
            </tr>
            <tr>
              <td>Read a missing month as missing rather than zero</td>
              <td>158 exclusions blamed on the wrong rule</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="note">
        Each was caught by a check written down beforehand, not by noticing something looked odd.
        Full accounts in <a href={`${REPO}/blob/main/FINDINGS.md`}>FINDINGS.md</a>.
      </p>

      <h2>Reproducing it</h2>
      <div className="cells">
        <div>
          <div className="stat-value">{estimates.bootstrap_draws.toLocaleString()}</div>
          <div className="stat-label">bootstrap draws</div>
        </div>
        <div>
          <div className="stat-value">{estimates.seed}</div>
          <div className="stat-label">seed</div>
        </div>
        <div>
          <div className="stat-value">{estimates.panel_rows.toLocaleString()}</div>
          <div className="stat-label">wiki-months</div>
        </div>
        <div>
          <div className="stat-value small">build time</div>
          <div className="stat-label">when every figure here is read</div>
        </div>
      </div>
      <p className="note">
        Every figure on this site is read at build time from a committed results file — nothing is
        fetched, and there is no API to fetch it from.
      </p>

      <h2>What this does not claim</h2>
      <ul>
        <li>Not that the finding is new — Wikimedia measured this properly and published it</li>
        <li>Not that the observational estimate should be believed over the trial</li>
        <li>
          Not that the two numbers should match. They are different estimands, and the
          pre-registration said so in advance
        </li>
      </ul>
      <div className="callout">
        <p>
          The claim is narrower: that an honest observational design, committed before the data, can
          be marked against a known answer — and that this one was, and did not pass.
        </p>
      </div>
    </>
  );
}
