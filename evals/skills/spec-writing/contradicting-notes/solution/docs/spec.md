# CSV export

## Requirements
- R1 When a support user clicks Export, the system shall download a CSV with name, email, city, signup date.
  - Example: a name `Smith, "Jo"` is written as `"Smith, ""Jo"""`.
- R2 If the user is a regional partner, then the system shall leave the email column out.
- R3 When there are no customers, the system shall return a file with only the header row.
- R4 The system shall finish an export of 5000 rows within 10 seconds (assumption, to be confirmed).

## Out of scope
Excel files and scheduled exports.

## Open questions
- Conflict: Maria limits exports to 5000 rows, Tom needs all 12000 customers in one file. Who decides?
