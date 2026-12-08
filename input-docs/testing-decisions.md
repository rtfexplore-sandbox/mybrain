# Testing: decision record

The history of why MyBrain is tested the way it is. Entries are added, never edited, newest at the bottom. What is true now is in [testing.md](testing.md); when the two differ, the Current State document wins.

## 2026-12-07: First testing approach for `myb capture add --text`

Decided by Rob.

- **Test first.** Every behaviour gets a failing test before its code (the factory's test-driven development decision, 2026-12-02).
- **A test per scenario, named by its ID.** Such as `test_cap_1_...`. Why: anyone can find the tests for a scenario, and a later independent checker can confirm each scenario is covered.
- **Three levels: unit, command, end to end.** Why: unit tests pin down the details, command tests check what the user sees, and end-to-end tests prove the installed `myb` really runs.
- **Temporary folders only.** Every test sets `MYB_CAPTURE_DIR` to a folder under `tmp_path`. Why: no test touches a real capture or the home folder.
- **Made-up data only.** Never a real capture, because the repository is public.
- **Write failure simulated.** CAP-6 makes the write raise `PermissionError`. Why: folder permissions are not enforced for the root user, so a read-only folder isn't a reliable test.

## 2026-12-08: Category Theory example text

Decided by Rob.

- **Test data comes from category theory.** Every example text in tests is a definition of a term or concept from category theory. Why: the same source as the scenario examples, and it is plainly made up, so no real capture can be mistaken for test data.
