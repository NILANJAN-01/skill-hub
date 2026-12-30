# Banking, payments and insurance

## Rules that often apply (confirm with the organisation and country)

| Topic | Commonly used |
|---|---|
| Card data | PCI DSS |
| Customer authentication for payments (EU, UK) | Strong customer authentication under PSD2 and its successors |
| Operational resilience (EU) | DORA |
| Privacy | GDPR and national laws |
| Customer identity, money laundering | KYC and AML rules |
| Payment messages | ISO 20022 |

## Settle first

- Who owns the truth for each balance or status? Which systems only hold a copy?
- What currency, rounding rule and time zone define "today"?
- What happens to money when a step fails half-way: retry, reverse, or a person decides?
- Who may see, start, approve and cancel? Can the same person do two of those?
- What must be kept for audit, for how long, and what must be deleted?

## Requirements people forget

- **Idempotency:** the same request sent twice moves money once
- Amounts in minor units or a decimal type, never binary floating point
- An "unknown" result state for a timeout. It is neither success nor failure
- Cut-off times, holidays, month end, leap days, daylight saving changes
- Limits that hold when several channels are used at the same moment
- An audit record that cannot be edited: who, what, when, before, after
- Reconciliation: how a mismatch between systems is found and fixed

## Failure cases to test

Timeout after the other side has already processed it, duplicate and out-of-order messages, two withdrawals at once, retry storm, zero and negative amounts, one unit over a limit, account closed in the middle, provider down at cut-off, one user asking for another user's account ID.

## Evidence reviewers ask for

- Requirement-to-test trace and a named approver for each release
- Proof that the person who wrote a change did not approve it
- Security test results and dependency scan (`secrets-dependency-audit`)
- A rollback that was tried, including what happens to transactions in flight

For API suites use `rest-api-testing`.

## Not by an agent alone

Any action on production money or customer data, changing limits, fees, interest or rounding, disabling a fraud or authentication check, approving its own change, deciding that a rule does not apply.

**Never** paste card numbers, account numbers or customer records into a prompt, test or log. Use the provider's published test numbers and made-up customers.
