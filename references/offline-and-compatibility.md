# Offline and compatibility

Two areas where mobile designs most often fail after release: data that cannot sync cleanly, and server changes that break an app build still in use.

## Offline patterns
Pick one per screen and write it in the design.

| Pattern | Use when | Cost |
|---|---|---|
| Read-only cache | the user needs to see data offline but not change it | stale data is shown with a timestamp |
| Outbox | the user creates or edits, and the write can wait | the UI must show pending state and a failure path |
| Full local copy with sync | the feature works for hours offline (field work, maps) | conflict rules and storage budget are needed |
| Online only | the action needs a live check (payment, stock, seat booking) | the screen shows a clear offline state and no fake success |

Rules:
- A pending write is visible. "Will save when online" is shown next to the item, not in a log.
- A failed write stays in the outbox with its error, and the user can retry or discard it.
- Never show success for a write the server has not accepted, unless the UI says it is pending.
- Each outbox item has a client-generated key so a retry is safe.

## Conflict rules
Name one rule per data type.

- Last write wins by server timestamp: simple, loses the earlier edit silently. Use only for low-value fields, and tell the user when their edit was replaced.
- Field-level merge: keep both changes when they touch different fields. Needs the server to accept partial updates.
- User chooses: show both versions and let the user pick. Use for documents and anything with money or legal meaning.
- Server wins on delete: a deleted record stays deleted; a local edit to it is dropped with a message.

## Sync and storage
- Sync runs on connection regained, on app open, and on a periodic job no more often than 15 minutes.
- The local store has a size budget (for example 50 MB) and an eviction rule for the oldest read-only cache.
- Sensitive data is stored in the platform secure store, not in plain files, and cleared on sign out.
- The schema has a version number. Each version has a forward migration and a test from the oldest supported version.

## Backward compatibility checklist
Old app versions stay installed for years. Check each item before a server or contract change ships.

- [ ] New request fields are optional with a server default.
- [ ] New response fields are ignored safely by the oldest supported app.
- [ ] No field is renamed; the new name is added and the old one kept.
- [ ] Enum values added are handled by old clients with a default branch; the design says what they show.
- [ ] Removed fields wait until the minimum supported app version is above the removal point and the share of old builds is below the threshold (2 percent by default).
- [ ] Pagination, sorting and error codes keep their old meaning.
- [ ] A contract test runs the previous two app versions against the new server before release.
- [ ] The minimum supported app version is stated in the design, and the server enforces it with a clear error code.

## Forced update flow
1. The server returns the minimum supported version with every session start.
2. Below the minimum, the app shows a blocking screen with the reason in plain words.
3. Drafts and outbox items survive the block; the update button opens the store listing.
4. The floor version moves in steps and each step is announced in release notes.
5. The server keeps the old error code path for a set period so older builds fail with a readable message, not a crash.

## Permission flow
1. The reason screen appears before the system prompt, in the same tone as the feature.
2. The system prompt appears only after the user taps to continue.
3. Denied: the feature offers a manual path, such as typing the code instead of scanning.
4. Permanently denied: a link opens system settings; the app does not prompt again on its own.
5. Each permission is listed in the design with the moment it is asked and the fallback.
