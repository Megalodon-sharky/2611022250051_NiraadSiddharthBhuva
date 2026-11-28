---
name: Online Quiz Portal
description: An OMR answer sheet that marks itself, for once-only MCQ quizzes with the working shown.
colors:
  ink: "#172033"
  ink-hover: "#27365c"
  ink-soft: "#44506b"
  ink-tint: "#e8ebf4"
  omr-vermilion: "#c2410c"
  omr-tint: "#fdf1eb"
  omr-line: "#f2c3ad"
  ground: "#f3f4f8"
  sheet: "#ffffff"
  line: "#dde1ec"
  line-strong: "#b9c1d4"
  error: "#b42318"
  error-tint: "#fdecea"
  grade-a: "#166534"
  grade-a-tint: "#dcfce7"
  grade-b: "#1e40af"
  grade-b-tint: "#e0e7ff"
  grade-c: "#92400e"
  grade-c-tint: "#fef3c7"
  grade-c-earned: "#a16207"
  grade-fail: "#b42318"
  grade-fail-tint: "#fde8e7"
typography:
  display:
    fontFamily: "\"Segoe UI\", system-ui, -apple-system, Roboto, \"Helvetica Neue\", Arial, sans-serif"
    fontSize: "clamp(1.75rem, 1.3rem + 1.4vw, 2.25rem)"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.015em"
  title:
    fontFamily: "\"Segoe UI\", system-ui, -apple-system, Roboto, \"Helvetica Neue\", Arial, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.5
  body:
    fontFamily: "\"Segoe UI\", system-ui, -apple-system, Roboto, \"Helvetica Neue\", Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "\"Segoe UI\", system-ui, -apple-system, Roboto, \"Helvetica Neue\", Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.5
  small:
    fontFamily: "\"Segoe UI\", system-ui, -apple-system, Roboto, \"Helvetica Neue\", Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 600
    lineHeight: 1.5
  mono:
    fontFamily: "Consolas, \"Cascadia Mono\", monospace"
    fontSize: "0.95em"
rounded:
  control: "6px"
  surface: "8px"
  pill: "999px"
  bubble: "50%"
spacing:
  xs: "6px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.sheet}"
    rounded: "{rounded.control}"
    padding: "0 18px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.ink-hover}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 18px"
    height: "44px"
  button-ghost-hover:
    backgroundColor: "{colors.ink-tint}"
  button-small:
    padding: "0 14px"
    height: "38px"
  input-text:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "46px"
  answer-bubble:
    backgroundColor: "transparent"
    textColor: "{colors.omr-vermilion}"
    rounded: "{rounded.bubble}"
    size: "32px"
  answer-bubble-filled:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.sheet}"
  answer-bubble-small:
    size: "26px"
  grade-chip-a:
    backgroundColor: "{colors.grade-a-tint}"
    textColor: "{colors.grade-a}"
    rounded: "{rounded.pill}"
    padding: "1px 10px"
  grade-chip-b:
    backgroundColor: "{colors.grade-b-tint}"
    textColor: "{colors.grade-b}"
    rounded: "{rounded.pill}"
    padding: "1px 10px"
  grade-chip-c:
    backgroundColor: "{colors.grade-c-tint}"
    textColor: "{colors.grade-c}"
    rounded: "{rounded.pill}"
    padding: "1px 10px"
  grade-chip-fail:
    backgroundColor: "{colors.grade-fail-tint}"
    textColor: "{colors.grade-fail}"
    rounded: "{rounded.pill}"
    padding: "1px 10px"
  grade-bubble:
    backgroundColor: "transparent"
    textColor: "{colors.omr-vermilion}"
    rounded: "{rounded.pill}"
    padding: "0 14px"
    height: "52px"
  sheet-panel:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.control}"
    padding: "20px 22px"
  topbar:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.sheet}"
---

# Design System: Online Quiz Portal

## Overview

**Creative North Star: "The Self-Marking Answer Sheet"**

Every surface is a printed OMR answer sheet. White sheets lie on a cool grey-blue ground; the sheet's own printed furniture (bubble rings and their letters, question numbers, panel headings, dashed row rules) is in OMR vermilion, and everything the person does or acts with (the header bar, primary buttons, filled bubbles) is in blue-black ballpoint ink. A choice is a lettered bubble filled with ink; a result comes back as the same sheet, marked, with the arithmetic written out.

Density is calm and legible at projector distance: one column of questions at most 840px wide, generous 44 to 48px targets, tabular numerals wherever a number is read. The system is flat paper with one soft lift reserved for data tables. It is offline by construction: system fonts only, no images, no JavaScript, so state lives in native form controls and CSS selectors.

The world refuses the category default of blue-button LMS cards: there are no card grids, no gradient heroes, no icon tiles.

**Key Characteristics:**
- Two inks with fixed jobs: blue-black for action and marks, vermilion for print.
- Lettered circular bubbles as the single interaction signature.
- Dashed vermilion rules divide rows on any sheet; solid cool lines divide data tables.
- Grade colours appear only where a grade is stated.
- System sans throughout, tabular numerals for every score.

## Colors

A restrained two-ink palette on cool paper, with four semantic grade colours that never decorate.

### Primary
- **Ballpoint Blue-Black** (ink): the header bar, primary buttons, filled answer bubbles, the filled "Attempted" badge, the total rule above the working's footer, links and body text. Hover deepens toward Ink Hover; ghost hovers wash in Ink Tint.

### Secondary
- **OMR Vermilion** (omr-vermilion): printed furniture only. Bubble rings and unfilled letters, question numbers (Q1, Q2), sheet-panel headings, the examiner's ring on the answer key, focus outlines. Its pale companions are **Vermilion Wash** (omr-tint), the option hover fill, and **Vermilion Rule** (omr-line), the 1.5px sheet borders and 1px dashed row rules. On the ink header the vermilion lifts to a lighter coral (#f08a5d for the active menu underline, #f6b08f for focus) so it stays visible on dark.

### Tertiary (grade semantics)
- **Pass Green** (grade-a), **Ledger Blue** (grade-b), **Amber Brown** (grade-c), **Fail Red** (grade-fail), each with a pale tint for chip backgrounds. On the result's grade row the earned grade bubble fills solid with its grade colour; C fills with **Ochre** (grade-c-earned) rather than its chip text colour, kept clear of the vermilion print.

### Neutral
- **Cool Ground** (ground): page background and scrollbar track.
- **Sheet White** (sheet): every sheet, table, panel and input.
- **Soft Ink** (ink-soft): secondary text, ledes, table header labels, notes.
- **Hairline** (line) and **Firm Line** (line-strong): table dividers, input and ghost-button strokes, the dashed skip-bubble ring.
- **Error** (error, error-tint): alerts and the note under a wrong answer on the marked sheet.

### Named Rules
**The Two Inks Rule.** Blue-black is what a person writes or presses; vermilion is what the sheet printed. A filled bubble is never vermilion and a button is never vermilion.

**The Grade-Only Colour Rule.** Green, blue, amber and red appear only on a grade chip or grade bubble. They never colour a button, heading or panel.

## Typography

**Display Font:** Segoe UI (with system-ui, -apple-system, Roboto, Helvetica Neue, Arial, sans-serif)
**Body Font:** the same system stack
**Label/Mono Font:** Consolas / Cascadia Mono, only for inline code such as demo usernames

**Character:** A plain, form-like system sans that reads as the print on an official sheet; weight, not a second family, carries hierarchy.

### Hierarchy
- **Display** (700, clamp 1.75 to 2.25rem, 1.15, -0.015em, balanced wrap): one page heading per view.
- **Title** (600, 1.0625rem): question stems; ledes use the same size at 400 in Soft Ink, capped at 70ch.
- **Body** (400, 1rem, 1.5): table cells and running text.
- **Label** (600 to 700, 0.9375rem): form labels, badges, sheet-panel headings (700, vermilion), small buttons.
- **Small** (0.875rem to 0.8125rem): table header labels, grade chips (700), bubble letters, sub-lines under names.

### Named Rules
**The Tabular Score Rule.** Every number that is read as a score, count or mark (question numbers included) uses tabular numerals and sits right-aligned in its column.

**The System Face Rule.** Only the system stack ships. The exam laptop is offline; no web font is ever loaded.

## Layout

A centred 1200px container with 24px side padding (16px under 640px) and 40px top / 72px bottom page padding. Pages pair a primary sheet with a narrower companion sheet: the quiz list is a fluid table beside a 340px marking-scheme panel, login is a 440px sheet beside a 380px demo-accounts sheet, the result is a 420px working panel beside the marked sheet. All pairs collapse to one column at 960px. The quiz attempt is a single sheet capped at 840px with options in two columns, one column under 640px. Spacing steps are 6, 12, 16, 24 and 40px; gaps between paired sheets are 24px (32px on login).

## Elevation & Depth

Flat paper. Sheets are separated from the ground by colour and a 1.5px vermilion-rule border, not by shadow. One soft two-layer shadow lifts data tables only.

### Shadow Vocabulary
- **Table lift** (`box-shadow: 0 1px 2px rgb(23 32 51 / 0.06), 0 4px 12px rgb(23 32 51 / 0.06)`): the quiz table, attempts table and teacher score sheet.
- **Bubble halo** (`box-shadow: 0 0 0 2px #fff, 0 0 0 3.5px var(--omr)`): the ring round the 14px filled "Attempted" badge dot; a drawn ring, not depth.

### Named Rules
**The Printed-Not-Floating Rule.** Answer sheets and sheet panels carry no shadow; only tables of data lift.

## Shapes

Circles mean marks: answer bubbles, the badge dot and the skip bubble are true circles; grade bubbles and grade chips are full pills. Everything else is gently squared: controls, sheets and panels at 6px, the table wrapper and option hit-areas at 8px. Strokes are 1.5px for sheet and control borders, 2px for bubble rings, 1px dashed vermilion for row rules on a sheet, 1px solid hairline for data-table rows.

## Components

### Buttons
Solid, quiet, and unmistakably ink.
- **Shape:** gently squared (6px), 1.5px border, 44px minimum height (38px small).
- **Primary:** Ballpoint Blue-Black fill, white text, 600 weight, 0 18px padding.
- **Hover / Focus:** background eases to Ink Hover in 150ms; focus is a 3px vermilion outline, offset 2px.
- **Ghost:** transparent with a Firm Line border, Ink Tint on hover. On the header it becomes white text on a #6b7799 border with a 10% white hover.

### Chips
- **Grade chip:** full pill, 1px 10px padding, 0.875rem bold, grade colour on its tint. Used in attempts tables, the teacher score sheet and the marking scheme.

### Cards / Containers
- **Sheet panel:** Sheet White, 1.5px Vermilion Rule border, 6px corners, 20px 22px padding (login sheet 36px, 24px on phones), vermilion 700 heading, rows split by dashed Vermilion Rule. No shadow.
- **Table wrapper:** Sheet White, 1px Hairline border, 8px corners, Table lift shadow, horizontal scroll; header row on #f8f9fc in Soft Ink. On the teacher sheet the student column is sticky.

### Inputs / Fields
- **Style:** white, 1.5px Firm Line stroke, 6px corners, 46px tall, 0 14px padding, label above in 600.
- **Focus:** border turns to ink and the vermilion focus outline sits 1px off.

### Navigation
- **Topbar:** full-bleed ink bar; brand in white 700; menu links in #c9d0e3 that turn white on hover; the current page carries a 3px coral underline. Name and role sit at the right before a small ghost Log out. Under 640px the menu wraps to its own row and name/role stack.

### Answer Bubble (signature)
A 32px circle with a 2px vermilion ring holding its letter (A, B, C, D) in vermilion 700. Hovering the option washes the whole row in Vermilion Wash. Choosing fills the bubble with ink, letter turns white, in 120ms ease-out (instant under reduced motion), and the option text goes 600. The native radio stays in the DOM, visually hidden, and its focus draws the vermilion outline round the bubble. The skip option is a smaller 24px dashed Firm Line ring that fills Ink Tint when chosen.

### Marked Sheet (signature)
On the result, each question is a row: vermilion number, stem, a strip of 26px small bubbles, a note and the marks. The student's pick is filled with ink; the correct answer carries **the examiner's ring**, a 2px vermilion outline offset 2px round the bubble. Wrong-answer notes turn Error red. Beside it, grade bubbles (52px pills, vermilion ring) show every band and the earned one fills solid with its grade colour; the working table totals under a 2px ink rule.

## Do's and Don'ts

### Do:
- **Do** fill a chosen bubble with Ballpoint Blue-Black (#172033) and nothing else.
- **Do** print sheet furniture (rings, question numbers, panel headings, dashed rules) in OMR Vermilion (#c2410c).
- **Do** mark the answer key with the examiner's ring: a 2px vermilion outline offset 2px.
- **Do** use tabular, right-aligned numerals for every score and count.
- **Do** keep controls at 44px or taller and give every focus a 3px vermilion outline.
- **Do** honour prefers-reduced-motion by dropping all transitions.

### Don't:
- **Don't** load web fonts, images or scripts; the system stack and native controls are the whole toolkit.
- **Don't** use vermilion for buttons, filled bubbles or body text.
- **Don't** use grade green, blue, amber or red outside a grade chip or grade bubble.
- **Don't** put shadows on answer sheets or sheet panels; only data tables lift.
- **Don't** build card grids, gradient heroes or icon tiles; content lives on sheets and in tables.
