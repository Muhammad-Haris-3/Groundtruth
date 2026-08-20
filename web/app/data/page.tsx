import { RolloutStrip } from "../components/Charts";
import { NON_ALPHABETICAL, cohortsOf, exclusions, outcomes, panel } from "../../lib/results";

export const metadata = { title: "Data — Groundtruth" };

const RULES: Record<string, string> = {
  "I-1": "fewer than 200 new accounts a month before treatment",
  "I-2": "too few months of history before treatment",
  "I-3": "too few months after treatment",
  "I-4": "no usable treatment date or volume series",
  "E-1": "one of the ten trial wikis — its pre-period is already partly treated",
  "E-2": "English Wikipedia — never fully deployed",
  "F-2": "moved between rounds for reasons about its community",
  "F-6": "switched on and then off again — treatment must be permanent",
};

export default function Data() {
  const cohorts = cohortsOf(panel);
  const accounts = outcomes.reduce((sum, row) => sum + Number(row.accounts || 0), 0);
  const edits = outcomes.reduce((sum, row) => sum + Number(row.edits_all || 0), 0);

  const byRule = new Map<string, number>();
  for (const row of exclusions) byRule.set(row.rule, (byRule.get(row.rule) ?? 0) + 1);

  return (
    <>
      <span className="kicker">The data</span>
      <h1>What was counted, and what was left out</h1>
      <p className="lede">
        Every wiki that had the feature is either in the study or excluded by a named rule, and the
        rules were fixed before any outcome was downloaded.
      </p>

      <div className="cells">
        <div>
          <div className="stat-value">{accounts.toLocaleString()}</div>
          <div className="stat-label">newcomer accounts</div>
        </div>
        <div>
          <div className="stat-value">{edits.toLocaleString()}</div>
          <div className="stat-label">newcomer edits</div>
        </div>
        <div>
          <div className="stat-value">{panel.length}</div>
          <div className="stat-label">wikis in the study</div>
        </div>
        <div>
          <div className="stat-value">{cohorts.size}</div>
          <div className="stat-label">rollout waves</div>
        </div>
        <div>
          <div className="stat-value">{outcomes.length.toLocaleString()}</div>
          <div className="stat-label">wiki-months</div>
        </div>
      </div>

      <h2>The rollout waves</h2>
      <p>
        Wikis whose timing was <strong>not</strong> set by the alphabet are marked apart — nine were
        an early group chosen deliberately, and two large ones were held back. They are the eleven
        that carry the full-panel effect, and they are not spread evenly through the rollout.
      </p>

      <figure>
        <div className="fig-head">
          <span className="fig-title">Figure 1 · when each wiki was switched on</span>
          <span className="fig-key">
            <span>
              <i style={{ color: "var(--truth)" }} />
              timed by the alphabet
            </span>
            <span>
              <i style={{ color: "var(--miss)" }} />
              timing chosen
            </span>
          </span>
        </div>
        <RolloutStrip
          label="Each wiki placed on the month its feature flag was switched on, with chosen-timing wikis marked"
          cohorts={[...cohorts.entries()]}
          flagged={(wiki) => NON_ALPHABETICAL.has(wiki)}
        />
        <figcaption>
          One mark per wiki. The chosen-timing wikis cluster at the front of the rollout, which is
          why dropping them changes the headline rather than trimming it.
        </figcaption>
      </figure>

      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Switched on</th>
              <th className="num">Wikis</th>
              <th>Which</th>
            </tr>
          </thead>
          <tbody>
            {[...cohorts.entries()].map(([month, wikis]) => (
              <tr key={month}>
                <td className="mono">{month}</td>
                <td className="num">{wikis.length}</td>
                <td>
                  {wikis.map((w, i) => {
                    const flagged = NON_ALPHABETICAL.has(`${w}wiki`);
                    return (
                      <span key={w}>
                        {i > 0 && " "}
                        <code>{w}</code>
                        {flagged && (
                          <span className="bad" title="timing chosen, not alphabetical">
                            ◆
                          </span>
                        )}
                      </span>
                    );
                  })}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="note">
        <span className="bad">◆</span> marks a wiki whose treatment month the alphabet did not
        decide.
      </p>

      <h2>Why 269 wikis were excluded</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Rule</th>
              <th className="num">Wikis</th>
              <th>What it removes</th>
            </tr>
          </thead>
          <tbody>
            {[...byRule.entries()]
              .sort((a, b) => b[1] - a[1])
              .map(([rule, count]) => (
                <tr key={rule}>
                  <td>
                    <code>{rule}</code>
                  </td>
                  <td className="num">{count}</td>
                  <td className="muted">{RULES[rule] ?? ""}</td>
                </tr>
              ))}
          </tbody>
        </table>
      </div>
      <p className="note">
        The largest category is simply size. Newcomer volume spans four orders of magnitude — Gothic
        Wikipedia registers about one new account a month against Indonesian&rsquo;s 3,871 — and a
        wiki with ten newcomers carries no information while weighing as much as one with thousands.
      </p>

      <h2>Where it comes from</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Source</th>
              <th>Provides</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>
                <a href="https://github.com/wikimedia/operations-mediawiki-config">
                  mediawiki-config
                </a>{" "}
                git history
              </td>
              <td>When each wiki&rsquo;s feature flag was switched — the treatment itself</td>
            </tr>
            <tr>
              <td>
                <a href="https://phabricator.wikimedia.org/T304110">Phabricator T304110</a>
              </td>
              <td>The deployment rounds, as an independent check on those dates</td>
            </tr>
            <tr>
              <td>
                <a href="https://dumps.wikimedia.org/other/mediawiki_history/">
                  mediawiki_history dumps
                </a>
              </td>
              <td>Every registration and edit — about 25 GB, streamed and never stored</td>
            </tr>
            <tr>
              <td>
                <a href="https://wikimedia.org/api/rest_v1/">Analytics API</a>
              </td>
              <td>New accounts per wiki per month, used to verify the extraction</td>
            </tr>
            <tr>
              <td>
                <a href="https://www.mediawiki.org/wiki/Growth/Personalized_first_day/Structured_tasks/Add_a_link/Experiment_analysis,_December_2021">
                  Trial analysis
                </a>
              </td>
              <td>The benchmark: 10 wikis, 130,179 accounts</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="note">
        All free, no authentication, no account. Treatment comes from the configuration and the
        deployment discussion is an independent check — they are compared rather than merged, because
        two sources reconciled into agreement have stopped being two sources.
      </p>

      <h2>Checked against a pipeline sharing no code</h2>
      <p>
        Registration counts rebuilt from the raw dumps were compared against Wikimedia&rsquo;s own
        published figures for the same wiki-months. They agree to{" "}
        <strong>0.016% in aggregate</strong> — 2,903,070 against 2,903,546 — with 64% of months
        matching to the account and the largest single gap 9%.
      </p>
      <div className="callout truth">
        <p>
          Re-running the whole extraction later reproduced all 2,046 committed rows identically. Had
          that failed, every number here would have been in question.
        </p>
      </div>
    </>
  );
}
