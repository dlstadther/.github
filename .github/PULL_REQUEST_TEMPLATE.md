<!-- A reviewer must understand the change, its proof, and its risk from this description alone. -->

## Motivation
<!-- Problem or goal, and the issue link. About two sentences. -->

## Risk and Mitigation
<!--
Copy these lines out of the comment and fill them in. Keep the blank lines. Write "n/a" if a line does not apply.

### Author risk: None | Low | Medium | High
The fact that sets the level.

**If wrong:** What breaks, who is affected, and how we notice.

**Rollback:** Exact action, and what it does not undo.

**Merge order:** Only if one exists.

Use the highest level that matches. The size of the diff does not set the level.
None: only documentation or tests change, and no deployed artifact changes.
Low: no behavior change, or a small local one that a revert fully restores.
Medium: all other changes, or you are not sure between Low and Medium.
High: a change to access, secrets, data, contracts, deploy order, or infrastructure. Also a wide reach, or a revert
that does not fully restore.
-->

## What changed
<!-- Behavior before and after. No file list. -->

## Testing
<!-- Each check and its result. Then "Not tested:" with the gaps, or "None". -->

## Review focus
<!-- Files and lines to read, each with the question to answer. Include decisions made without asking. Or "None". -->
