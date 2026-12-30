# Websites and web applications

## Rules that often apply (confirm with the project)

- Accessibility: WCAG, level AA. Several countries require it by law for public bodies and for many shops and services
- Privacy and consent for cookies and tracking (GDPR, ePrivacy and similar)
- Security baseline: OWASP Top 10 and ASVS
- Card payments: use a hosted payment page where possible, and see [banking.md](banking.md)

## Settle first

- Which browsers, screen sizes and network speeds must work?
- Which pages must be found by search engines and shared as links?
- What works without an account, and what happens to that data after sign-in?
- Expected traffic, and the busiest hour of the year
- What are the speed targets? Core Web Vitals (LCP, INP, CLS) are a common choice, measured on real users

## Requirements people forget

- Empty, loading, partial and error states for every screen
- Keyboard only, screen reader, 200% zoom, reduced motion, sufficient contrast
- Double click on "Pay", browser back after submitting, the same page open in two tabs
- Session ends while a form is half filled
- Links to things that were deleted or that the visitor may not see
- Long names, other alphabets, right-to-left text, other date and number formats
- Rate limits, and what a blocked user is told

## Failure cases to test

API slow or down, request succeeds but the response is lost, old cached script after a release, changing an ID in the address to reach someone else's data, script in a text field, very large upload, expired link.

## Evidence reviewers ask for

- End-to-end tests for the few journeys that earn or lose money
- An automated accessibility scan **and** a manual keyboard pass. Scans find only part of the problems
- Screenshots at a phone and a desktop width
- Performance before and after, on a slow phone profile

Helpful skills: `playwright-test-authoring`, `cypress-test-authoring`, `rest-api-testing`, `secrets-dependency-audit`.

## Not by an agent alone

Changing consent or tracking, publishing legal text, changing prices, sending mail to real users, changing DNS, authentication or access rules in production.
