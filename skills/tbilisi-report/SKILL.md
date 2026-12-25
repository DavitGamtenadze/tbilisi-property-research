---
name: tbilisi-report
description: Write up Tbilisi property findings for a non-specialist - a short chat answer, a notes file, or a one-page Georgian or English explainer with a permit timeline, version comparison, surroundings map and questions for the seller. Use when the user asks to explain the findings, wants it in Georgian, or wants a page, document or visual of a property check.
---

# Report

The reader is a buyer, not a planner. They want the verdict, what it rests on, and what to do next.

Glossary for plain-word explanations: `reference/glossary.md`, at the repository root (in a flat skills-directory install: inside the `tbilisi-property-research` skill folder).

## Chat answer

1. Verdict in one or two sentences.
2. One small table per source: registry, permits, surroundings. Facts with units and dates.
3. What it means for this buyer, in bullets.
4. "Not checked", as a short list.
5. Where the files are; sources as links.

Write in the language the user wrote in. Explain each planning term once, where it first appears, in the reader's words: "K2 is the floor area built per square metre of land".

## Notes file

One markdown file per property or project, kept beside the evidence. Append dated sections instead of rewriting: "Update 2026-12-22". Record AR numbers, decision numbers, document ids and figures exactly, so a later check can diff against it.

## Explainer page

One self-contained HTML page, readable on a phone. Sections in this order:

1. **Header**: project or address, cadastral code, date of the data.
2. **Verdict tiles**: three at most, each a short claim and one supporting line. Green for settled, amber for open, red for against.
3. **Permit timeline**: one horizontal line, a dot per decision with date and what it gave, a "we are here" marker, the term end at the right.
4. **What changed between versions**: three number tiles for the biggest deltas, then bars for total area per version.
5. **Height comparison**: columns drawn to one scale for the subject and its neighbours, with the not-yet-permitted part hatched.
6. **Density**: K2 bars against a familiar building.
7. **Who is who**: table of brand, permit holder, landowner, architect, builder, each with its source.
8. **Surroundings map**: north up, subject at the centre, distance rings, each neighbour as a labelled box at its real bearing and scaled distance. State that shapes are schematic.
9. **Neighbours table**: what, height, status, effect.
10. **Terms in plain words**: the glossary entries this page used.
11. **Questions for the seller**: numbered, each answerable with a document.
12. **Sources**: sites, document numbers, the date pulled, and a line that this is not legal advice.

Rules for the page:

- Every chart carries its numbers as text and a caption saying what the colours mean.
- Estimates are marked as estimates in the sentence that states them.
- Images of the building come from that project's own material only.
- Georgian text needs a font with Georgian glyphs (Noto Sans Georgian).
- Leave personal numbers and home addresses out; name owners and applicants only where the page needs them.

## Evidence folder

Save beside the report: extract PDF and page images, parcel map PNG, sweep JSON, decision PDFs, `filing.json` and its files, the notes file. Name the folder after the address.

Done when the reader can state the verdict, the open risks and the next action after one read, and every figure in the report traces to a saved file.
