# Mobile design template

Copy this skeleton into `design.md`. The checker looks for each heading and for the keywords in the tables. Keep headings exactly as written.

```markdown
# Design: <feature name>

## Scope
- Feature: saved delivery addresses in checkout
- Platforms: Android and iOS
- Minimum OS: Android 8 (API 26), iOS 16
- Minimum app version: 5.4 (oldest supported build, 3 percent of active devices)
- Reference device: mid-tier Android, 4 GB RAM, 1080 x 2340 at 2.75 density
- Out of scope: address autocomplete, which needs a new maps SDK

## Offline
| Screen | State | What the user sees | Next action |
|---|---|---|---|
| Address list | offline | last synced list, "Last updated 2 h ago" banner | none, reads still work |
| Address list | empty | "No saved addresses" with Add button | Add address |
| Address form | offline | form works, Save goes to the outbox with "Will save when online" | nothing needed |
| Address form | killed and resumed | draft fields restored from local store | continue editing |
| Checkout | offline | "Checkout needs a connection" with the cart kept | Retry when online |

Local data: addresses cached in the local database, keyed by account id. Outbox holds create and update requests with a client key.
Conflict rule: server wins on delete; on edit, the later edit by timestamp wins and the user sees the server copy if their edit was lost.

## Network
- Reads: timeout 8 s, 3 attempts, backoff 1 s, 2 s, 4 s with jitter.
- Writes: timeout 15 s, idempotency key from the client on each create and update, 5 attempts, backoff with jitter.
- Retry stops after the limit and shows "Could not save. Retry", keeping the input.
- Requests use the platform's connection state to skip calls while offline.

## Lifecycle
- Process death: the address form saves each field to the draft store on change; the checkout step is restored on relaunch.
- Background: the outbox flushes through the system job scheduler; no work runs in the background callback.
- Foreground: the list refreshes only if the cache is older than 10 min.
- Test: kill the process on the form, on the confirm screen, and during an outbox flush; reopen and check the data.

## Startup budget
| Metric | Target | Measured or estimated | Source |
|---|---|---|---|
| Cold start to first frame | 2,000 ms or less, p90 | estimated 1,650 ms | lab, reference device |
| Network calls before first frame | 0 | 0 | code review |
| Address list first paint from cache | 300 ms or less | estimated 180 ms | lab |

## Devices
- Layout checked at 320 dp width and at 200 percent font scale.
- Tablets: the form uses a two-column layout above 600 dp.
- Fallbacks: none needed; the feature uses only APIs available from the minimum OS.
- Touch targets: 48 dp minimum on Android, 44 pt minimum on iOS.

## Resources
| Metric | Target | Measured or estimated | Source |
|---|---|---|---|
| Memory at peak | 150 MB or less | estimated 120 MB | profiler, reference device |
| Background wake locks | none | none | code review |
| Network calls per hour in background | 4 or fewer | 2 | design |
| Download size added | 0.2 MB or less | 0.1 MB | build report |

## Permissions
- No new permission. The address autocomplete that would need location is out of scope.
- If the photo of a delivery note is added later, the camera is asked when the user taps Add photo, with a reason screen first.

## Compatibility
- The address API adds `label` as an optional field; app 5.4 ignores it.
- `legacy_postcode` stays until app 5.3 falls below 2 percent of active users.
- The server accepts requests from the previous two app versions; tested in the nightly job.
- Minimum supported app version is unchanged at 5.4.

## Rollout
- Staged: 1 percent day 1, 10 percent day 3, 50 percent day 5, 100 percent day 8.
- Halt if crash-free sessions fall below 99.5 percent or ANR rate rises above 0.47 percent.
- Kill switch: server flag `saved_addresses_v2` turns the feature off without a new build.

## Crash and health
- Target crash-free sessions: 99.5 percent or more, per version and per OS.
- Target ANR rate: under 0.47 percent of sessions.
- Dashboard watched for 72 hours after each rollout step.

## Risks
- The outbox replay has not been tested with more than 200 queued items; a load test is planned before the 50 percent step.
- The migration from schema v6 to v7 adds a `label` column; tested on a 10,000-row copy, 2.1 s.
```

## Notes on each section

- **Offline**: one row per state per screen. A cell marked not applicable needs a reason in the next-action column.
- **Network**: write the numbers for every call type. "Standard retry" is not a value.
- **Startup budget**: a measured value beats an estimate. Name the device and the source of every number.
- **Rollout**: every step has a percentage and a day. Every halt rule has a number.
