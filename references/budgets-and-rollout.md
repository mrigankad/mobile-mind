# Budgets and rollout

Numbers for a mobile design. Use the targets as defaults, then replace them with the team's measured baseline once it exists. Record the source of every number in the design.

## Startup
| Metric | Default target | Notes |
|---|---|---|
| Cold start to first frame | 2,000 ms or less at p90 | measured on a mid-tier Android device with the release build |
| Warm start to first frame | 500 ms or less at p90 | app still in memory |
| Network calls before first frame | 0 | the first frame shows cached or placeholder content |
| Time to first interactive screen | 3,000 ms or less at p90 | the user can tap; secondary data may still load |

Measure with the platform's startup trace or a timed launch from the command line, on the release build, after three discarded warm-up runs. Report p50 and p90, not the best run.

## Memory
| Metric | Default target | Notes |
|---|---|---|
| Peak memory on a list screen | 150 MB or less | 4 GB reference device |
| Image cache | 64 MB cap | decoded at display size, not source size |
| Lists | page size 40 to 50 rows | load the next page on scroll, not all at once |
| Memory warning handling | cache cleared, screen state kept | the app does not crash on the system warning |

## Battery
| Metric | Default target | Notes |
|---|---|---|
| Background network calls | 4 per hour or fewer | use the platform job scheduler, 15 minutes is the minimum period on Android periodic work |
| Location updates | 60 s or longer, unless navigating | stop when the screen closes |
| Wake locks | held for 30 s or less, never indefinite | release on all paths |
| Polling | none; push or pull on resume | polling every few seconds drains the battery |

## Size
| Metric | Default target | Notes |
|---|---|---|
| Download size added per release | 0.5 MB or less without sign-off | measured from the build report |
| New dependency size | named in the design with its size | a library for one function is rejected by default |
| Image assets | vector where possible | raster sizes per density listed |

## Health
| Metric | Default target | Notes |
|---|---|---|
| Crash-free sessions | 99.5 percent or more | per app version and per OS |
| ANR rate (Android) | under 0.47 percent of sessions | check current store thresholds before release |
| Crash rate, user-perceived (store view) | under 1.09 percent | store bad-behaviour thresholds change; confirm them in the console |
| Hang or freeze events | tracked, reviewed weekly | any new freeze over 2 s is a defect |

Store thresholds quoted here are a reminder to check the console. The team target stays at or above them.

## Staged rollout template
| Step | Share of users | Earliest day | Hold for | Halt if |
|---|---|---|---|---|
| 1 | 1 percent | day 1 | 48 h | crash-free below 99.5 percent, or ANR above 0.47 percent |
| 2 | 10 percent | day 3 | 48 h | same as step 1, plus any new Severity 1 defect |
| 3 | 50 percent | day 5 | 48 h | same as step 1 |
| 4 | 100 percent | day 8 | none | not applicable |

Rules:
- Each step needs a dashboard view that compares the new version with the previous one.
- A halt pauses the rollout. It does not roll back the binary, which users may already have.
- A server kill switch is the fastest fix. The feature flag is named in the design and tested before the first step.
- Rollouts do not start on a Friday afternoon or the day before a holiday in the main user market.

## Forced update thresholds
| Situation | Rule |
|---|---|
| Security fix | block versions below the fix after 7 days, with 95 percent updated before the block |
| Server change breaks old clients | warn for 14 days, then block, with drafts preserved |
| Minor fix | no forced update; ship in the next normal release |
