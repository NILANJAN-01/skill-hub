---
name: web-accessibility
description: "Build and check web pages that work with a keyboard, a screen reader, zoom and low vision, against WCAG 2.2 AA: semantic HTML, labels, focus, contrast, forms, dialogs. Use when building or reviewing UI, fixing accessibility or a11y problems, ARIA, axe or Lighthouse findings, or preparing for an accessibility audit."
license: MIT
compatibility: Works with any web framework. Automated checks need a running page and a tool such as axe-core or Lighthouse.
metadata:
  title: "Web accessibility"
  category: web-tools
---

# Web accessibility

Automated tools find only part of the problems. A page can have no findings and still be unusable with a keyboard, so this skill always includes a manual pass.

## When to use

- Building or reviewing a page, form, dialog, menu or component.
- Someone reports a barrier, or an audit or law asks for WCAG.

## When NOT to use

- Native Android or iOS screens: their platform guidelines apply.

## Procedure

1. **Pick the journeys that matter** (sign in, search, pay), not a list of URLs. Agree the target; the usual one is WCAG 2.2 AA.
2. **Run a tool** on each state of the page: menu open, form with errors, dialog open. Use what the project has; otherwise suggest axe-core with its test tool, or Lighthouse.
3. **Use only the keyboard.** Tab, Shift+Tab, Enter, Space, arrows, Escape:
   - everything a mouse can do works, in a sensible order;
   - focus is always visible and not hidden behind a sticky header;
   - no traps; closing a dialog returns focus to the button that opened it.
4. **Read the accessibility tree** in the browser's developer tools: every control has a role, a name and its state. Is the name what a user would call it?
5. **Look:** zoom to 200%, a 320 px wide window, contrast, and whether anything is told by colour alone.
6. **Fix the cause in the shared component**, then add a check so that it stays fixed.
7. Ask a person who uses a screen reader to try the key journey, or say that this was not done.

## Rules

1. **HTML first.** `<button>`, `<a href>`, `<label>`, `<dialog>`, `<nav>`, `<main>` bring role, focus and keys with them. A `div` with a click handler brings none.
2. **No ARIA is better than wrong ARIA.** Add it only for what HTML cannot say, and then supply the keys too. Never put `aria-hidden="true"` on something that takes focus.
3. **Every field has a visible label.** A placeholder is not a label. Link an error to its field with `aria-describedby`, set `aria-invalid`, and say how to fix it.
4. **Images:** `alt` says what the image is for. Decoration gets `alt=""`. An icon-only button needs a name.
5. **One `h1`, no skipped heading levels**, `lang` on `<html>`, a title for each page, also after client-side navigation.
6. **Announce changes** that appear without a page load, with `role="status"`, or `role="alert"` for errors. The element must exist before its text changes.
7. **Respect `prefers-reduced-motion`**, and never remove a focus outline without a clear replacement.

## Numbers to check (WCAG 2.2 AA)

| What | At least |
|---|---|
| Text contrast | 4.5:1 |
| Large text (24 px, or 18.66 px bold) | 3:1 |
| Borders and icons needed to understand or use a control | 3:1 |
| Pointer target | 24 by 24 px, or enough space around it |
| Dragging | Also possible with a single click or tap |
| Sign-in | No memory or puzzle test without another way; allow paste and password managers |

## Report

> **Problem:** what the user cannot do. **Where:** page and element. **Rule:** e.g. 1.4.3 Contrast (AA). **Fix:** ... **Checked with:** tool, keyboard, screen reader or not.

Order by harm to the user: blocked first, then difficult, then annoying.

## Safety rules for the agent

- Never call a page "accessible" or "WCAG compliant" from a tool result. Say what was checked and what was not.
- Do not silence a rule to pass a check. If a finding is wrong, say why.
- Do not suggest an overlay widget as a fix; it does not repair the page.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Tool says "button has no name" | Text inside, or `aria-label` for an icon |
| Screen reader reads something twice | The same text is in both `alt` and a caption or `aria-label` |
| Status message is not announced | The element was added together with its text: keep it in the page, change the text |
| Focus jumps to the top after a route change | Move focus to the new page's `h1` (`tabindex="-1"`) |
| Focus goes behind an open dialog | Use `<dialog>` with `showModal()` |

Source: [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
