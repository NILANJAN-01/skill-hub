# Desktop applications (Windows, macOS, Linux)

## Rules that often apply (confirm with the project)

- Code signing on Windows; signing and notarisation on macOS; store rules if sold in a store
- The platform's interface guidelines and accessibility API
- Licences of bundled libraries, which ship with the product
- Company rules for managed computers: silent install, no administrator rights, proxy

## Settle first

- Oldest operating system version, and x64, ARM or both?
- Installed for one user or the whole computer? With or without administrator rights?
- How does it update, and may the user refuse?
- Where do settings, documents, caches and logs live? What stays after uninstalling?
- Must it work offline? For how long?

## Requirements people forget

- Upgrade from an old version with old settings, and going back
- File open in another program, read-only, on a network drive, or synced by a cloud client
- Paths with spaces, other alphabets and great length
- Two copies running at once; opening a file while the app is already running
- Several monitors with different scaling, and unplugging one
- Sleep, resume, log off and shutdown with unsaved work
- Keyboard shortcuts, screen reader names, high-contrast mode
- The window stays responsive during long work, and the work can be cancelled

## Failure cases to test

Disk full while saving, power lost while saving (write to a temporary file, then replace), damaged settings file, update interrupted, missing system component, antivirus locking a file, clock or time zone change, clean computer with no developer tools.

## Evidence reviewers ask for

- Install, upgrade and uninstall on a **clean** machine for each supported system
- The signed package, and the checksum of exactly what was tested
- A crash report that can be matched to source code
- Memory and handles after some hours of use

## Not by an agent alone

Using signing keys, publishing an update, changing the registry or system settings on a user's computer, deleting user files, asking for administrator rights.
