# Layout specification: 6 × 9 paperback interior (template "Classic", v1)

Each rule has an ID that the QA checker and tests refer to. "Recto" is a right-hand page (odd number). "Verso" is a left-hand page (even number).

## Printer requirements we check against

These are from the KDP help pages, checked 2026-11-16. They must be re-checked before Quire's output is marketed as ready for submission.

| Requirement | KDP rule | Quire |
| --- | --- | --- |
| Trim | 6 × 9 in (15.24 × 22.86 cm); no bleed: page size equals trim | 432 × 648 pt pages, no bleed (G1) |
| Inside (gutter) margin by page count | 24–150 pages: 0.375 in; 151–300: 0.5 in; 301–500: 0.625 in; 501–700: 0.75 in; 701–828: 0.875 in | **0.875 in for every book**, which meets every range without repaginating when the page count crosses a threshold (G2) |
| Outside margins, no bleed | at least 0.25 in | Outside 0.625 in, top 0.75 in, bottom 0.875 in (G2) |
| Fonts | "fully embedded"; full embedding recommended over subsets | All fonts embedded as subsets (see "Known gaps") (P1) |
| Blank pages | No more than 4 consecutive blank pages at the beginning or middle, 10 at the end | Checked (B3) |
| Page numbers | Sequential; even numbers on left-hand pages | Roman, then arabic from 1, both on the correct parity (F1–F3) |
| Text size | at least 7 pt | The smallest text is the 8 pt copyright page (T6) |
| Files | Single pages, not spreads; no crop marks, bookmarks, comments or annotations; not encrypted | Checked (P2) |
| Page count | Rounded up to even | A final blank page is added when needed (B4) |

Sources: [KDP set trim size, bleed and margins](https://kdp.amazon.com/en_US/help/topic/G201834260), [KDP margins table](https://kdp.amazon.com/en_US/help/topic/G201723140), [KDP paperback manuscript guidelines](https://kdp.amazon.com/en_US/help/topic/G202145060).

## Geometry (G)

- **G1:** Page size is 432 × 648 pt (6 × 9 in), with no bleed and no crop marks.
- **G2:** Margins are inside 0.875 in, outside 0.625 in, top 0.75 in and bottom 0.875 in.
  - The text block is 4.5 in wide, with 37 lines of body text.
  - The running head sits 0.25 in above the text block.
  - The drop folio on opening pages sits 0.375 in below it.
- **G3:** Recto pages have the inside margin on the left. Verso pages have it on the right.

## Typography (T)

- **T1:** Body text is TeX Gyre Pagella 10.5/14 pt, justified, and hyphenated (US English, at least 3 letters before and after a break). First-line indent is 1.2 em. The first paragraph of a chapter, section or after a scene break has no indent.
- **T2:** Widows and orphans: no single line of a paragraph alone at the top or bottom of a page.
- **T3:** Chapter opening:
  - It is sunk 2 in from the top of the text block.
  - The chapter number is in small caps, letter-spaced.
  - The title is 18 pt, centred, at most 4 lines, never hyphenated.
  - The subtitle is italic.
  - The first two words of text are in small caps.
- **T4:** Scene break: a centred ornament (three spaced asterisks), with one blank line above and below. It is kept with the following two lines.
- **T5:** Block quote: indented 1.5 em on both sides, 10 pt type.
- **T6:** Copyright page: 8 pt, set at the foot of the page.

## Page sequence (S)

- **S1:** The front matter order, each item starting on a recto:
  1. half title (followed by a blank verso);
  2. title page;
  3. copyright page, on the verso of the title page;
  4. dedication (blank verso);
  5. epigraph (blank verso);
  6. contents;
  7. front matter sections.
- **S2:** The main matter starts on a recto numbered 1. With parts, each part page is a recto followed by a blank verso, and its first chapter starts on the next recto.
- **S3:** Every chapter starts on a recto (Q10).
- **S4:** Back matter sections each start on a recto. Numbering continues from the main matter.
- **S5:** An intentional `Blank Page` makes the next page blank (Q17). What follows still obeys its own recto rule, so a recto opening after it may need one more blank page. Example: after the copyright verso, a `Blank Page` gives a blank recto, then a blank verso, then the dedication on the next recto.

## Blank pages (B)

- **B1:** A blank page carries no text, no running head and no folio (Q11).
- **B2:** Blank pages appear only where needed:
  - to put the next opening on a recto;
  - where the author asked (S5);
  - at the end (B4).
- **B3:** Never more than 4 consecutive blank pages before the final page.
- **B4:** The total page count is even. A trailing blank page is added when needed.

## Running heads and folios (H, F)

- **H1:** The verso running head is the author name, in small caps, letter-spaced and centred.
- **H2:** The recto running head is the chapter's `Running Head`, or the chapter title shortened to 45 characters at a word boundary with "…". It is in italic and centred. In front and back matter sections, both pages show the section title.
- **H3:** There is no running head on blank pages, display pages (half title, title, copyright, dedication, epigraph, part pages) or opening pages (chapter and section first pages).
- **F1:** The folio sits at the outside edge of the running-head line (left on versos, right on rectos). On opening pages it is centred at the foot ("drop folio"). Blank and display pages have none.
- **F2:** Front matter is numbered i, ii, iii… from the first page; numbers on display and blank pages are counted but not printed. The main matter restarts at 1 on its first page, which is a recto.
- **F3:** Odd numbers are always on rectos (follows from F2 and S2).

## Contents (C)

- **C1:** The contents title is "Contents". The contents lists:
  - front matter sections after the contents;
  - parts (small caps, with the part page number);
  - chapters (number, then title);
  - back matter sections.
- **C2:** Page numbers are right-aligned with dot leaders. A long title wraps with a hanging indent, and its page number goes on the last line.
- **C3:** The numbers are the final page numbers. Layout is repeated until the contents and the page numbers agree, at most 5 passes; otherwise the job fails with an error (Q14).
- **C4:** The contents may span several pages. Continuation pages have the running head "Contents" on both sides.

## Lyrics (L)

- **L1:** Every manuscript line is one output line, never justified or hyphenated.
- **L2:** Indent levels are 1.5 em each.
- **L3:** A line wider than the measure wraps, and its continuation is indented 2 em more than the line itself.
- **L4:** Stanzas are separated by one blank line.
- **L5:** A stanza of up to 12 lines is never split across pages. Longer stanzas may break between lines, but never leave a single line alone.
- **L6:** The `Lyric Credit` is set right-aligned, in italic, after the lyric.

## Output (P)

- **P1:** PDF, with every font embedded, as subsets.
- **P2:** No bookmarks, links, annotations, form fields or encryption. Metadata is limited to title, author and the producer string.
- **P3:** Builds are reproducible. The same input, settings, template version and engine version give an identical PDF: a fixed creation date from the job's settings and a fixed document ID.

## Known gaps to resolve before claiming "print ready"

- **Subset embedding:** KDP *recommends* full embedding. Subset embedding is standard and widely accepted, but this is to be verified with a real KDP upload (Milestone 5).
- **PDF/X-1a:** KDP prefers it but does not require it. The output is plain PDF. This is to be evaluated in Milestone 5.
- **Licences:** fonts must be checked again for any template added later. TeX Gyre fonts are under the GUST Font License, which allows embedding and commercial use.
