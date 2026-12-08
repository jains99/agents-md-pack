# Test rules

Paste this into your `AGENTS.md` and replace the placeholder commands.

## Testing

- Every bug fix ships with a regression test that fails before the fix and passes after it.
- New behaviour gets a test at the lowest level that can prove it. Do not add an end-to-end test for logic a unit test can cover.
- Test names describe the behaviour, not the function: `rejects refund larger than captured amount`, not `test_refund_2`.
- Mock only at the edges (network, time, randomness). Do not mock the module under test.
- Run the narrowest command that covers your change first, then the full suite before you report done.
- If a test fails for a reason unrelated to your change, report it with the exact output instead of skipping or deleting the test.
