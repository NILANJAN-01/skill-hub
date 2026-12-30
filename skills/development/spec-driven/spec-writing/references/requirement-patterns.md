# Requirement patterns

## Sentence patterns

| Kind | Pattern | Example |
|---|---|---|
| Always true | The system SHALL ... | The system SHALL store amounts in minor units. |
| On an event | WHEN ..., the system SHALL ... | WHEN reverse gear is selected, the system SHALL show the rear camera within 2 seconds. |
| During a state | WHILE ..., the system SHALL ... | WHILE the vehicle is moving, the system SHALL disable text entry. |
| Something goes wrong | IF ..., THEN the system SHALL ... | IF the payment provider does not answer in 10 seconds, THEN the system SHALL mark the payment as pending. |
| Optional feature | WHERE ..., the system SHALL ... | WHERE a second display is fitted, the system SHALL mirror the map to it. |

These follow the EARS style (Easy Approach to Requirements Syntax), used widely in safety-related engineering.

## Questions that find missing requirements

- **Input:** empty, longest allowed, one more than allowed, wrong type, duplicate, other languages and time zones.
- **Order:** done twice, done out of order, cancelled half-way, two users at once.
- **Outside world:** slow, down, returns garbage, returns yesterday's data.
- **People:** no permission, wrong account, keyboard or screen reader only, leaves and comes back.
- **Life of the data:** created, changed, deleted, exported, migrated, restored from backup.
- **Operations:** how will anyone know it is broken, and how is it turned off?

## Three small examples

**Web:**

```markdown
### REQ-004: Keep the basket after login
WHEN a visitor with items in the basket logs in, the system SHALL merge those items with the saved basket.
- Priority: must
- Source: support tickets
- Acceptance:
  - REQ-004.1: Given 1 lamp as a visitor and 2 lamps saved, when they log in, then the basket holds 3 lamps
```

**Vehicle:**

```markdown
### REQ-011: Block video while driving
WHILE vehicle speed is above 0 km/h, the system SHALL NOT play video on the driver's display.
- Priority: must
- Source: safety analysis item 7
- Acceptance:
  - REQ-011.1: Given a playing video, when speed changes from 0 to 5 km/h, then the video pauses within 1 second
```

**Desktop:**

```markdown
### REQ-002: Recover unsaved work
IF the application stops while a document has unsaved changes, THEN the system SHALL offer to restore it at next start.
- Priority: must
- Source: user interviews
- Acceptance:
  - REQ-002.1: Given edits made 60 seconds ago, when the process is killed and restarted, then those edits are offered
```

## Quality attributes need a number, a load and a place to measure

"WHEN 200 users search at once, the system SHALL return results within 500 ms at the 95th percentile, measured at the load balancer."
