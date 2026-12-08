<p align="center"><img src="assets/logo.png" width="88" alt="mobile-mind logo"></p>
<h1 align="center">mobile-mind</h1>
<p align="center">How a strong mobile engineer thinks: offline first, process death, startup budget, old app versions, staged rollouts.</p>
<p align="center"><a href="https://github.com/mrigankad/mobile-mind/releases"><img src="https://img.shields.io/github/v/release/mrigankad/mobile-mind?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="mobile-mind"></p>
## What it does
Thinks like a strong mobile engineer before a feature is built: the app works offline, survives process death, starts within a budget, and runs on old OS versions, small screens and app builds that live for years. Covers flaky networks and retries, permissions asked in context, battery and memory budgets, backward-compatible APIs, forced updates and staged rollouts with crash-free targets. Use when someone says "mobile feature design", "review this mobile plan", "offline mode", "forced update", "staged rollout", "crash-free sessions", "startup time", or asks how a mobile feature should be designed.

## How it works
1. **Scope gate.** Write one line naming the feature, the platforms, the minimum OS version, the minimum app version and the reference device. If any is missing, ask before designing.
2. **List the states.** For each screen write what happens online, offline, slow (over 3 s), killed and resumed, and permission denied. Mark each cell as handled or not applicable with a reason.
3. **Own the data.** For each piece of state write its home (server, local database, memory, preferences), the sync rule and the conflict rule.
4. **Set the budgets.** Fill the budget table: cold start, memory, battery calls, download size, crash-free sessions and ANR rate. Use `references/budgets-and-rollout.md`.
5. **Check compatibility.** Write the minimum app version, the API version rule, and the test that runs the previous two app versions against the new server.
6. **Write the design** in the order of `references/design-template.md`, then run `python -I scripts/check_mobile_design.py design.md`.
7. **Check and fix.** Read every FAIL and WARN. Fix the design, not the checker. Run again until the score is at least 90 and no red flag remains. Record each WARN you keep with one sentence on why.
8. **Return** the design, the checker output and the status line.

## Install
```sh
git clone https://github.com/mrigankad/mobile-mind ~/.claude/skills/mobile-mind
```
Restart Claude Code, then ask for it by name or run `/mobile-mind`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_mobile_design.py scripts/examples/design.bad.md
```

## The rules (15)
| # | Rule |
|---|---|
| 1 | Offline is a normal state |
| 2 | Every call has a timeout, a limit and backoff |
| 3 | Writes are idempotent |
| 4 | Process death can happen on any screen |
| 5 | Lifecycle callbacks stay short |
| 6 | Startup has a budget |
| 7 | Battery is a budget |
| 8 | Memory is bounded |
| 9 | Old OS versions and small screens are real users |
| 10 | Old app versions live for years |
| 11 | A forced update is the last resort |
| 12 | Permissions are asked in context |
| 13 | Local data changes need a migration path |
| 14 | Roll out in stages with halt rules |
| 15 | Crash-free sessions is the health number |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/budgets-and-rollout.md` | budgets and rollout |
| `references/design-template.md` | design template |
| `references/offline-and-compatibility.md` | offline and compatibility |
| `scripts/check_mobile_design.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
