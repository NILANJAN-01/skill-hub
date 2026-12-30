# Automotive and embedded

## Rules that often apply (confirm with the project)

| Topic | Commonly used |
|---|---|
| Functional safety | ISO 26262 (ASIL A to D, or QM for not safety-related) |
| Safety of the intended function | ISO 21448 (SOTIF) |
| Cybersecurity | ISO/SAE 21434, UN Regulation 155 |
| Software updates | UN Regulation 156 |
| Development process | Automotive SPICE |
| C and C++ coding | MISRA C, MISRA C++, AUTOSAR guidelines |

## Settle first

- Is any part safety-related, and at which level? Who decided? If nobody has, stop and ask.
- Target: ECU, compiler and version, OS or bare metal, memory and timing budget.
- Which signals come in and go out, with unit, range, resolution, cycle time and "invalid" value?
- What is the safe state, and how quickly must it be reached?
- What can be tested on a PC, on a bench, and only in a vehicle?

## Requirements people forget

- Behaviour at ignition on and off, low voltage, sleep and wake, and reset in the middle of a write
- Signal missing, late, frozen, out of range, or two signals that contradict each other
- Diagnostic trouble code: when it is set, when it clears, what the driver sees
- Variants: left and right-hand drive, trim, region, missing hardware
- Behaviour after an interrupted or rolled-back software update

## Failure cases to test

Bus silence, bus overload, wrong checksum or counter, clock jump, full or worn flash memory, watchdog reset, very hot and cold start timing, sender on an older software version.

## Evidence reviewers ask for

- Requirement to design to code to test, traceable in **both** directions. `spec.py trace` gives a first version; the official record stays in the project's tool.
- Static analysis result, and a written justification for each accepted deviation
- Structural coverage at the level the project's safety plan asks for
- Test runs that name the exact software and hardware versions

## Not by an agent alone

Assigning or lowering a safety level, justifying a deviation, changing a timeout or limit in safety code, approving a safety argument, flashing a real vehicle.

If generated code goes into a safety-related item, ask how the project treats AI tools in its tool qualification.
