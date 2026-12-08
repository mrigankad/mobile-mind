# Design: offline delivery notes in the field app

## Scope
- Feature: write delivery notes on the device, sync when a connection returns
- Platforms: Android and iOS
- Minimum OS: Android 8 (API 26), iOS 16
- Minimum app version: 6.1 (oldest supported build, 4 percent of active devices)
- Reference device: mid-tier Android, 4 GB RAM, 1080 x 2340 at 2.75 density
- Out of scope: photo attachments, which need a separate storage design

## Offline
| Screen | State | What the user sees | Next action |
|---|---|---|---|
| Notes list | offline | last synced list with "Last updated 3 h ago" | none, reads still work |
| Notes list | empty | "No notes for today" with New note button | New note |
| Note form | offline | form works, Save goes to the outbox with "Will sync when online" | nothing needed |
| Note form | killed and resumed | draft fields restored from the local store | continue editing |
| Outbox | sync failed | "2 notes not sent" banner with the error | Retry or Discard |

Local data: notes cached in the local database, keyed by site id. The outbox holds create and update requests with a client key.
Conflict rule: server wins on delete; on edit, the later server timestamp wins and the user sees both versions when both changed the same field.

## Network
- Reads: timeout 8 s, 3 attempts, backoff 1 s, 2 s, 4 s with jitter.
- Writes: timeout 15 s, idempotency key created on the device for each note, 5 attempts with backoff.
- After the limit, the note stays in the outbox with "Could not send. Retry" and the input is kept.
- Requests check the connection state first and skip the call while offline.

## Lifecycle
- Process death: each field is written to the draft store on change, and the open note is restored on relaunch.
- Background: the outbox flushes through the system job scheduler; no work runs in the background callback.
- Resume: the list refreshes only when the cache is older than 10 min.
- Test: kill the process on the note form, on the confirm step, and during an outbox flush; reopen and check each note.

## Startup budget
| Metric | Target | Measured or estimated | Source |
|---|---|---|---|
| Cold start to first frame | 2,000 ms or less at p90 | estimated 1,600 ms | lab, reference device |
| Network calls before first frame | 0 | 0 | code review |
| Notes list first paint from cache | 300 ms or less at p90 | estimated 180 ms | lab |

## Devices
- Layout checked at 320 dp width and at 200 percent font scale.
- Tablets above 600 dp use a two-column note form.
- Fallbacks: the signature capture falls back to typed name on Android 8 devices without the pen API.
- Touch targets 48 dp on Android and 44 pt on iOS.

## Resources
| Metric | Target | Measured or estimated | Source |
|---|---|---|---|
| Memory at peak | 150 MB or less | estimated 120 MB | profiler, reference device |
| Background wake locks | none | none | code review |
| Background network calls | 4 per hour or fewer | 2 | design |
| Download size added | 0.2 MB or less | 0.1 MB | build report |

## Permissions
- Camera is not requested by this feature.
- Location for the site check is asked when the user taps Check in, after a reason screen. If denied, the user picks the site from a list.

## Compatibility
- The notes API adds `signature_ref` as an optional field; app 6.1 ignores it.
- `legacy_site_code` stays until app 6.0 falls below 2 percent of active users.
- The server accepts requests from the previous two app versions; tested in the nightly contract job.
- Minimum supported app version stays at 6.1 until the next forced update plan.

## Rollout
- Staged: 1 percent day 1, 10 percent day 3, 50 percent day 5, 100 percent day 8.
- Halt if crash-free sessions fall below 99.5 percent or ANR rate rises above 0.47 percent.
- Kill switch: server flag `field_notes_offline` turns the feature off without a new build.

## Crash and health
- Target crash-free sessions: 99.5 percent or more, per version and per OS.
- Target ANR rate: under 0.47 percent of sessions.
- Dashboard watched for 72 hours after each step.

## Risks
- The outbox replay has not been tested with more than 200 queued notes; a load test runs before the 50 percent step.
- The schema migration from v7 to v8 adds a `signature_ref` column; tested on a 10,000-row copy in 2.1 s.
