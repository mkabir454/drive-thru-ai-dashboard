# What to fix first (synthetic data, Sep 7 to Oct 18, 2026)

**Overall:** 29,211 orders, Automation Rate 93.9%, Non-Intervention Rate (NIR) 88.8%, average AI Menu Board Time (MBT) 75.5 s.

## Priorities
| # | Issue | Evidence | Next step |
|---|---|---|---|
| 1 | Speech recognition errors, concentrated at Store 04 | Most extra interventions (559); Store 04 has the lowest NIR (83.7%) and 489 ASR errors | Check microphone, speaker and noise conditions; review audio samples |
| 2 | Menu mismatches at Store 07 | After Sep 28, mismatch rate rose from 1.6% to 14.5% and NIR fell from 90.5% to 82.3% | Compare the AI menu with the store menu; check what changed that day |
| 3 | Modifier mapping | 281 extra interventions across stores | Review the most commonly failed modifiers |
| 4 | POS injection | Highest intervention rate per error (77.6%); Oct 7 was the worst day (NIR 75.5%) | Add a real-time alert and a fallback process |

## How MBT and NIR relate
- Across 420 store-days, higher MBT went with lower NIR (r = -0.63).
- Among all AI orders, NIR was 98.4% under 60 s and 56.7% at 100 s or more.
- For error-free orders, the 100 s+ figure was 80.3%, so logged errors explain part of the gap, not all of it.
- MBT is not proven to cause interventions: errors add time, and a staff step-in also adds time.

## Also seen
Upsell acceptance was 23.8% on orders with no error or intervention and 10.2% on orders with either.

## Limits
The data is simulated and these problems were built into it. The results show the method, not real-world performance.
Order-level error logs and intervention timestamps would be needed to separate cause from effect.
