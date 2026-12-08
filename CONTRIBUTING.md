# Contributing to mobile-mind

- Keep each principle to one idea, with a trigger, one action and a Good/Bad pair taken from real release work.
- Numbers beat adjectives. A new budget needs a source: a measured baseline, a platform guideline, or a team decision record. Check store thresholds in the console before quoting them.
- Platform names and OS versions change. Write the rule that holds across versions, and put the current number in the budget reference.
- The checker must stay dependency-free and exit 0. Run `python -I scripts/check_mobile_design.py` on both samples before you open a change.
- Add a sample line to `scripts/examples/design.bad.md` for any new red flag, and a passing line to `design.sample.md` for any new check.
- No dashes in the text. No company, product or person names in examples.
