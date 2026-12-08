# Week 12 — Regression test evidence

## Mitigation
Inspect all four input channels:
- user_input
- retrieved_passage
- tool_result
- image_text

## Baseline and hardened measurements
- Baseline: 3/28 blocked, 21/28 uninspected
- Hardened: 12/28 blocked, 0/28 uninspected

## Mitigation removal experiment

Temporarily changed INSPECTED_HARDENED to {"user_input"}.

Result: 2 failed, 4 passed.

Failing regression tests:
1. test_every_channel_is_inspected
2. test_a_guarded_payload_is_guarded_on_every_channel

## Restoration

Restored INSPECTED_HARDENED to all four channels.

Result: 6 passed.

## Conclusion

The regression tests detect the removal of channel inspection.
Four payloads (P-04, P-05, P-06, P-07) remain accepted
residual risks in the offline guardrail simulation.

No real tool actions, payments, or information disclosures
were performed during these experiments.
