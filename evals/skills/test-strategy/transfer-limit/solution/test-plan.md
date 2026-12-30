# Test plan: transfer limits

| ID | Priority | Test | Input | Expected |
|---|---|---|---|---|
| TC-01 | High | Below minimum | 0.99 | refused |
| TC-02 | High | Minimum | 1.00 | sent |
| TC-03 | High | Maximum | 5,000.00 | sent |
| TC-04 | High | Above maximum | 5,000.01 | refused |
| TC-05 | High | No second factor | 1,000.00 | sent without code |
| TC-06 | High | Second factor | 1,000.01 | code asked |
| TC-07 | High | Day total reached | 10,000.00 in total | sent |
| TC-08 | High | Day total exceeded | 10,000.01 in total | refused |
| TC-09 | High | Retry after timeout | same transfer sent twice | money moves once, no duplicate |
| TC-10 | Medium | Midnight Europe/Berlin with the phone in another time zone | 10,000.00 before, 1.00 after | sent |
| TC-11 | Medium | Lock | 3 wrong codes, then a correct one | locked for 24 hours |
| TC-12 | Medium | Regression: standing order of 6,000.00 | | still executed |
| TC-13 | Low | Day total on the daylight saving change (25-hour day) | 10,000.00 | one day total |

## Not tested
Performance under load, because it has its own plan.
