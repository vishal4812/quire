# Product specification: Quire

Working name: **Quire** (a quire is a gathering of printed sheets). It needs a trademark check before any public launch. Written 2026-11-16 as our own scope. This document governs the product.

## Problem

Self-publishing authors and small presses write in Word. They then need a print-ready paperback interior. That means:
- chapters opening on right-hand pages;
- correct blank pages;
- running heads and page numbers on the right pages;
- a contents page whose numbers are right;
- embedded fonts;
- poetry and lyrics that keep their line breaks.

Doing this by hand in Word is slow and error-prone. Layout software is expensive and needs skill.

## What Quire does

1. Takes a **structured** Word manuscript. The author uses a small, documented set of paragraph styles (the [style contract](STYLE_CONTRACT.md)).
2. **Validates** it before any layout. Problems come back as a report naming the paragraph and saying how to fix it. Quire never silently drops text.
3. Converts it into an **intermediate book model**: front matter, parts, chapters, blocks and inline formatting.
4. Lays out a **6 × 9 inch paperback interior PDF** to the [layout rules](LAYOUT_SPEC.md):
   - recto chapter starts, the blank-page policy, running heads and folios;
   - the front, main and back matter sequence;
   - a contents page with final page numbers;
   - embedded fonts and preserved lyric lines.
5. **Inspects its own output**, independently of the layout engine. It checks:
   - page size;
   - chapter page parity;
   - blank pages;
   - headers;
   - contents numbers against the real chapter pages;
   - embedded fonts;
   - minimum text size.

   It ships these results with the PDF as a QA report.
6. **Is reproducible:** the same manuscript, settings, template version and engine version give the same PDF.

## What it deliberately does not promise

- **Arbitrary Word files are not supported.** Only manuscripts that follow the style contract are supported. Anything else is rejected with reasons, not "best effort".
- **Acceptance by a printer or KDP is not guaranteed.** Quire checks the requirements it can measure (KDP help pages, checked 2026-11-16; see LAYOUT_SPEC). The publisher's own review is final.
- **No images, tables, footnotes, endnotes, indexes or covers in v1.** Their presence is a validation error, so nothing is lost silently.
- **No right-to-left scripts, and no scripts the template font cannot show.** Every character is checked against the font.

## Users

| Who | What they do |
| --- | --- |
| Author or production editor | Uploads a manuscript, fixes validation problems, previews the interior, downloads the PDF and QA report, re-runs with new settings. |
| Operator (whoever runs the service) | Runs the job queue, manages templates and versions, sees failed jobs. |

## User stories and acceptance criteria

Story numbers are referenced from tests and evidence.

### Input

- **Q01** As an author, I format my manuscript with the documented styles. *The contract lists every supported style, with an example, in one page that I can follow in Word without plugins. Quire provides a template file with the styles already defined.*
- **Q02** As an author, I get a validation report before any layout. *Every problem names its paragraph (number and first words), says what is wrong, and says how to fix it. Errors block the conversion; warnings do not.*
- **Q03** As an author, nothing in my text disappears. *Each word of the manuscript appears in the PDF. Anything Quire cannot place (an image, a table, a footnote) is an error, not an omission. An automatic check compares manuscript text with PDF text.*

### Layout

- **Q10** Every chapter, part page and main front or back matter section opens on a right-hand (odd) page. A blank left page is inserted when needed.
- **Q11** Blank pages carry no running head and no page number. There are never more than 4 blank pages in a row before the last page (a KDP rule).
- **Q12** Running heads show the author on left-hand pages and the chapter title (or its short form) on right-hand pages. There are none on chapter openings, part pages, display pages or blank pages.
- **Q13** Page numbers: lower-case roman numerals in the front matter, then arabic from 1 on the first main-matter page. Even numbers are on left-hand pages throughout.
- **Q14** The contents page lists the front matter after it, the parts, chapters and back matter, with their **final** page numbers. This holds even when the contents itself runs to several pages and shifts everything after it.
- **Q15** Lyrics and poems keep every line break and their indentation. Long lines wrap with a hanging indent. Short stanzas are not split across pages.
- **Q16** Long chapter titles wrap cleanly on the opening page. The running head uses the author's short title if given, or a shortened title otherwise.
- **Q17** The author can ask for an intentional blank page (for example after the dedication). It is kept and counted in the blank-page rule.

### Output and workflow (Milestones 4–5)

- **Q20** I download the PDF and a QA report saying what was checked and the results.
- **Q21** Converting the same manuscript with the same settings again gives an identical PDF.
- **Q22** Jobs run in a queue. A failed job says why and can be retried, and the result is never half a PDF.
- **Q23** I can preview page spreads before downloading.
- **Q24** Templates are versioned. A job records the template version, the settings and the engine version, so a book can be rebuilt exactly.

## Sizes and targets

| Item | Target |
| --- | --- |
| Supported manuscript size | Up to 250,000 words, 800 pages (KDP's 6 × 9 black-and-white limit is 828) |
| Conversion time | Under 60 s for a 300-page novel on a 2-vCPU server, including all layout passes and QA |
| Input | `.docx` (Office Open XML) up to 20 MB, with no macros (`.docm` is rejected) |
| Output | A single-page PDF (not spreads), 6 × 9 in, no bleed, all fonts embedded, no bookmarks, annotations or crop marks |
| Browsers (upload and preview UI, Milestone 4) | The last two versions of Chrome, Edge, Firefox and Safari, on desktop. Preview works on tablets. |

## Milestones

1. Input contract
2. Parsing
3. Pagination
4. Product workflow
5. Release

See [BUILD_PLAN.md](../BUILD_PLAN.md).
