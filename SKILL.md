---
name: mobile-mind
description: |
  Thinks like a strong mobile engineer before a feature is built: the app works offline, survives process death, starts within a budget, and runs on old OS versions, small screens and app builds that live for years.
  Covers flaky networks and retries, permissions asked in context, battery and memory budgets, backward-compatible APIs, forced updates and staged rollouts with crash-free targets.
  Use when someone says "mobile feature design", "review this mobile plan", "offline mode", "forced update", "staged rollout", "crash-free sessions", "startup time", or asks how a mobile feature should be designed.
metadata:
  version: "1.0.0"
---

# Mobile mind

## Why it exists
Most mobile features that go wrong after release were wrong on paper: the screen that breaks on the train, the form lost when the phone killed the app, the API change that broke a version still installed on a quarter of devices, the permission prompt on first launch that users reject. Web teams can ship a fix in minutes. A mobile team ships a binary, waits for review and then waits for users to update. Design choices made at the start last for years.

Three habits separate a strong mobile engineer from someone who builds for the simulator:
- **The network is optional.** A feature that needs a connection on every screen is a feature that fails for the user in the lift.
- **The app can be killed at any time.** Anything not saved is lost, and the design says where each piece of state lives.
- **Old builds are still in the field.** Every server change must work for the oldest app version the team supports.

## Working rules
- This skill plans and reviews mobile feature design. It does not write the native code. Hand the approved design to the build step.
- Every claim needs a number, a platform name or a named test. "Fast startup" is not a target. "Cold start to first frame under 2,000 ms p90 on the reference Android device" is.
- Read the install base and the minimum supported OS before the screen list. The distribution decides what must work.
- Designs use the headings in `references/design-template.md`. The checker looks for them.
- Keep the design short: one table for state, one for budgets, one for rollout.

### Questions this role asks before coding
- Which screens must work with no network, and what does the user see and can do?
- What happens when the app is killed while this screen is open, and does the user lose input?
- What is the oldest app version still installed, and does the new API work with it?
- Which permission does this feature need, at what moment, and what happens if it is denied?
- What does this feature cost in battery, memory, download size and cold start on the reference device?
- What is the rollout percentage for day one, and what crash or ANR rate halts it?
- Which local data changes shape, and can a user downgrade or skip a version?

### Red flags
- A design that assumes the network is always there.
- Retries with no limit, no backoff, or "retry forever".
- A payment or write that is retried without an idempotency key.
- All permissions requested on first launch, or a prompt with no reason shown.
- A background job that polls every few seconds, or a wake lock held indefinitely.
- An API change that removes or renames a field the old app still reads.
- A forced update with no path for drafts, no reason shown, or no date for the minimum version.
- A rollout that goes to 100 percent on day one.
- "Fast", "snappy" or "lightweight" with no number beside it.

## How to work
1. **Scope gate.** Write one line naming the feature, the platforms, the minimum OS version, the minimum app version and the reference device. If any is missing, ask before designing.
2. **List the states.** For each screen write what happens online, offline, slow (over 3 s), killed and resumed, and permission denied. Mark each cell as handled or not applicable with a reason.
3. **Own the data.** For each piece of state write its home (server, local database, memory, preferences), the sync rule and the conflict rule.
4. **Set the budgets.** Fill the budget table: cold start, memory, battery calls, download size, crash-free sessions and ANR rate. Use `references/budgets-and-rollout.md`.
5. **Check compatibility.** Write the minimum app version, the API version rule, and the test that runs the previous two app versions against the new server.
6. **Write the design** in the order of `references/design-template.md`, then run `python -I scripts/check_mobile_design.py design.md`.
7. **Check and fix.** Read every FAIL and WARN. Fix the design, not the checker. Run again until the score is at least 90 and no red flag remains. Record each WARN you keep with one sentence on why.
8. **Return** the design, the checker output and the status line.

## Output spec
A markdown design with these headings, in this order: `## Scope`, `## Offline`, `## Network`, `## Lifecycle`, `## Startup budget`, `## Devices`, `## Resources`, `## Permissions`, `## Compatibility`, `## Rollout`, `## Crash and health`, `## Risks`. The checker reads these names and the keywords inside them. The state table has the columns: screen, state, what the user sees, next action. The budget table has the columns: metric, target, measured or estimated, source.

## 1. Offline is a normal state
Trigger: any screen that reads or writes data.
Do: decide what is cached, what is queued and what is refused. Show the offline state in the UI, and say what still works.
Good: "Offline: orders list shows the last synced copy with 'Last updated 2 h ago'. Notes save to the outbox and send when online."
Bad: "Show an error when there is no connection."

## 2. Every call has a timeout, a limit and backoff
Trigger: any network request.
Do: set a timeout per call (for example 10 s for reads, 20 s for uploads), a retry limit (3 attempts), and exponential backoff with jitter. Stop after the limit and show a retry control.
Good: "Read: 8 s timeout, 3 attempts, backoff 1 s, 2 s, 4 s with jitter, then 'Could not load. Retry'."
Bad: "Retry until it works."

## 3. Writes are idempotent
Trigger: any create, pay or submit call that a retry or a queue can repeat.
Do: send a client-generated key with the write. The server stores the key and returns the first result on a repeat. The design names where the key is stored on the device.
Good: "Order submit carries a UUID created when the user taps Submit; the server returns the existing order on a repeat."
Bad: "Retry the POST if it fails."

## 4. Process death can happen on any screen
Trigger: any form, multi-step flow or in-progress action.
Do: save draft input to local storage as the user types or on each step. Restore navigation state on relaunch. Test by killing the process with the screen open.
Good: "The checkout form saves each field to the local draft store; after a kill, reopening shows the same values and step."
Bad: "Keep the form in memory until submit."

## 5. Lifecycle callbacks stay short
Trigger: any work started in a foreground, background or resume callback.
Do: keep callbacks under a few milliseconds of work. Move uploads, sync and cleanup to the platform job scheduler. Do not assume a callback will run to the end.
Good: "On background, the app writes the draft and schedules the upload with the system job scheduler."
Bad: "Upload the photo inside onPause and wait for the response."

## 6. Startup has a budget
Trigger: any change to the first screen or to app start code.
Do: set a cold start target to first useful frame, measured on the reference device at p90. Remove network calls from the start path. Load what the first screen shows; defer the rest.
Good: "Cold start p90 under 2,000 ms on the reference Android device; no network call before the first frame."
Bad: "Startup should be fast."

## 7. Battery is a budget
Trigger: location, sync, push, sensors or any background work.
Do: batch requests, use the platform's scheduled work (for example a 15-minute minimum on periodic background work), and avoid polling. Name the wake lock limit and the location interval.
Good: "Location every 60 s while the trip screen is open, off when it closes; sync every 15 min in the background."
Bad: "Poll the server every 5 s to stay fresh."

## 8. Memory is bounded
Trigger: lists, images, caches and large data sets.
Do: decode images at display size, cap the image cache, and page long lists. Name the cap in MB and the behaviour when the system asks for memory.
Good: "Thumbnails decoded at 3x the display size; image cache capped at 64 MB; list pages 40 rows."
Bad: "Load every photo at full resolution."

## 9. Old OS versions and small screens are real users
Trigger: any layout, API or feature that uses a newer platform feature.
Do: name the minimum OS version and its share of active devices. Test the layout at the narrowest supported width and at the largest text size. Use a fallback for any feature the minimum OS lacks.
Good: "Minimum Android 8; layout tested at 320 dp width and 200 percent font scale; biometric login falls back to PIN below Android 9."
Bad: "Tested on the latest phone only."

## 10. Old app versions live for years
Trigger: any change to an API, a schema or a shared contract.
Do: change the server in a backward-compatible way. New fields are optional, old clients ignore unknown fields, removed fields wait until the minimum supported app version passes. Run the previous two app versions against the new server before release.
Good: "Add `delivery_slot` as optional; remove `legacy_slot` only after app 5.x falls below 2 percent of active users."
Bad: "Rename the field and update the app."

## 11. A forced update is the last resort
Trigger: a security fix, or a server change that old clients cannot read.
Do: use a minimum supported version endpoint. Show the update screen with the reason and keep drafts. Ramp the minimum version over days, not at once, and say which version is the floor.
Good: "Versions below 6.2 see a blocking screen 'Update to keep your data safe'; drafts survive; the floor moves on day 14 after 95 percent update."
Bad: "Force everyone to update the moment we ship."

## 12. Permissions are asked in context
Trigger: any feature that needs camera, location, contacts, notifications or photos.
Do: ask at the moment the feature is used, after a short reason screen. Offer a working path when the answer is no. On a permanent denial, link to system settings and do not prompt again.
Good: "Camera is asked when the user taps Scan. If denied, the user can type the code; a Settings link appears after two denials."
Bad: "Ask for location, contacts and notifications on first launch."

## 13. Local data changes need a migration path
Trigger: any change to the local database schema or stored file format.
Do: version the schema, write a forward migration, and test upgrade from the oldest supported version. Decide what a downgrade does, and never delete user data to make a migration pass.
Good: "Schema v7 migrates v5 and v6 in place; tests run the migration from v5 with 10,000 rows, under 3 s."
Bad: "On a schema change, clear the local cache."

## 14. Roll out in stages with halt rules
Trigger: any release, and any feature behind a server flag.
Do: write the rollout steps and the time between them, and the numbers that halt the rollout. Keep a kill switch that turns the feature off without a new build.
Good: "1 percent day 1, 10 percent day 3, 50 percent day 5, 100 percent day 8; halt if crash-free sessions fall below 99.5 percent."
Bad: "Release to all users on Friday."

## 15. Crash-free sessions is the health number
Trigger: any release decision, and any post-release review.
Do: track crash-free sessions and ANR rate per version and per OS. Set the target before release and compare the new version with the one before it.
Good: "Target crash-free sessions 99.5 percent or more, ANR under 0.47 percent; the last release was 99.7 percent."
Bad: "Crashes are low."

## When not to act
- The change is a text or colour change with no logic and no new data. Check the layout at the narrowest width and the largest text size.
- The request is to write native code. Produce the design and hand it to the build step.
- The team has a finished design and asks only for a bug report. Route to the bug report skill.
- No minimum OS version or install base is known. Ask for them before scoring.

## What to return
- The design in the output spec order.
- The checker line `Score: NN/100`, then each FAIL and WARN kept, with one sentence on why.
- The budget table with measured or estimated values and their sources.
- The status line: `DONE`, `DONE_WITH_CONCERNS` (name each open concern) or `BLOCKED` (name what is missing).

## References
- `references/design-template.md`: the design skeleton the checker reads, with example rows.
- `references/budgets-and-rollout.md`: numeric targets for startup, memory, battery, size, crash-free rate and the staged rollout plan.
- `references/offline-and-compatibility.md`: offline patterns, sync and conflict rules, and the backward-compatibility checklist.
- `scripts/check_mobile_design.py`: dependency-free checker. Run `python -I scripts/check_mobile_design.py design.md`. Samples are in `scripts/examples/`.
