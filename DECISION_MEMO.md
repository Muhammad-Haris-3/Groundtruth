# Did the feature work? — and could we have known without the experiment?

**Groundtruth · 17 August 2026 · two pages, no statistics required**

---

## The finding

Wikipedia built a tool to help brand-new editors add their first link, and
switched it on for different language editions at different times between 2021
and 2025. They also ran a proper randomised experiment on it and published the
answer.

This project estimated the effect using only the switch-on dates — then compared
that estimate to the experiment.

**The careful estimate came out small and uncertain: about a 7% improvement in
whether a newcomer makes a first edit, and not reliably different from no effect
at all. The experiment found 17%.**

**But the sloppy estimate came out at 19% — almost exactly matching the
experiment.** It was wrong for reasons that had nothing to do with being right.

---

## Why that matters more than the number

If you had run the obvious analysis — use every wiki, use the standard method —
you would have got **+19%** against the experiment's **+17%** and concluded your
method was validated. You would have been wrong, and nothing in the result would
have told you.

| | Estimated improvement in activation |
|---|---|
| **The randomised experiment** | **+17%** |
| Obvious analysis, all 31 wikis | +19% — looks like a triumph |
| Standard method (two-way fixed effects) | +10% |
| **Careful analysis, 20 wikis** | **+7%, and not distinguishable from zero** |

The closest match came from the analysis that should not be believed.

This project wrote down, before looking at any data, that *"if the estimate
matches the experiment closely, that is surprising and is to be treated with
suspicion rather than relief."* That sentence turned out to be the most useful
one in the document.

---

## Why the careful estimate is the one to trust

Wikipedia rolled the feature out to language editions **in alphabetical order**
by language code — Finnish and Fijian together, then Croatian and Haitian, and
so on. A language's position in the alphabet has nothing to do with how its
newcomers behave, which makes the timing close to random. That is what allows a
cause to be separated from a coincidence.

But **eleven of the thirty-one wikis were not treated in alphabetical order.**
Nine were an early group the team picked deliberately, and two large ones were
held back. When those eleven are measured on their own they show a **large,
confident effect**; the twenty alphabetical ones show a small, uncertain one.

That is backwards from what a smaller sample does. Fewer wikis should mean a
*less* certain answer, not a *bigger* one. The effect is living in the wikis
whose timing somebody chose — which is exactly the contamination the alphabetical
ordering was supposed to protect against.

Two further checks agreed. Wikis treated later were already trending differently
before treatment. And when the treatment dates were deliberately faked — moved
eighteen months earlier, into a period when nothing had happened — the method
still reported an effect on the careful sample.

---

## What we can and cannot say

**Can say:** on wikis where the timing was genuinely arbitrary, this design
cannot detect a clear effect of the feature on whether newcomers make a first
edit. The effect, if there is one, is small.

**Cannot say:** that the feature does not work. The experiment is better evidence
than this and it found a real improvement. This design measures something
different — *every* newcomer on a wiki that switched the feature on, most of whom
never encountered it — so a smaller number was expected from the outset.

**Also cannot say:** that the method was validated by matching the experiment. It
matched only when it was done badly.

---

## Two different reasons the number is smaller, and they are not the same

This is the easiest thing to get wrong when reading the result.

1. **Dilution — predicted in advance.** The experiment measured newcomers who
   were shown the feature. This measures everyone who registered, including the
   majority who never saw it. That alone should shrink the number, and the
   project said so before collecting any data.

2. **Contamination — found afterwards.** The full-panel figure is inflated by
   eleven wikis whose treatment timing was chosen rather than assigned.

The first explains why an honest estimate is *below* the experiment. The second
explains why the *dishonest* one is not. Collapsing them into "the number is
smaller because of dilution" would make the contaminated estimate look
reasonable, and it is not.

---

## What this demonstrates

Almost every real question at work is this shape: something launched, to
everybody, and someone asks whether it worked. There is no experiment. Methods
exist, and their credibility is normally untestable, because nobody knows the
true answer.

Here the true answer was known, so the method could be **marked** rather than
believed.

The result is not that the method passed. It is that the method's apparent
success was an artefact, that the checks written down beforehand were what
revealed it, and that an analysis without those checks would have produced a
confident, plausible, well-matched, wrong answer.

---

**Detail:** [`Groundtruth_M4_Summary.md`](Groundtruth_M4_Summary.md) for the
eight tests · [`PREREGISTRATION.md`](PREREGISTRATION.md) for the rules, fixed
before any data existed · [`FINDINGS.md`](FINDINGS.md) for everything that went
wrong on the way.

**Author:** Muhammad Haris Khokhar
