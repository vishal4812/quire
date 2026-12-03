# Manuscript style contract (v1)

This is what Quire accepts. A manuscript that follows it converts. One that doesn't gets a report saying exactly what to change. Quire never guesses or silently drops text (PRODUCT_SPEC Q02, Q03).

Write the book in Word using **these paragraph styles**. `samples/Quire-template.docx` has them already defined (Milestone 2). Style names are matched exactly, ignoring case. Built-in Word names shown as aliases are accepted too.

## Paragraph styles

### Front matter (before the first part or chapter, in this order; each is optional unless marked)

| Style | Use | Notes |
| --- | --- | --- |
| `Half Title` | Book title alone on the first page | |
| `Title` | Book title on the title page | **Required**, once |
| `Subtitle` | | |
| `Author` | Author name(s) on the title page | **Required**, at least one. It is also used for the left-hand running head. |
| `Publisher` | Imprint line at the foot of the title page | |
| `Copyright` | Each paragraph of the copyright page | |
| `Dedication` | | |
| `Epigraph` | Quotation | Can repeat |
| `Epigraph Source` | Attribution under an epigraph | |
| `Contents Here` | Marks where the contents goes | Optional. If absent, the contents goes after the dedication and epigraph, before any front matter section. Any text in it is ignored. |
| `Front Matter Heading` | Starts a front matter section: Foreword, Preface, Introduction | Followed by body styles |

### Main matter

| Style | Use | Notes |
| --- | --- | --- |
| `Part Title` | Starts a part, on its own right-hand page | Optional. If used, every chapter belongs to a part. |
| `Part Number` | "Part One", before a `Part Title` | |
| `Chapter Number` | "Chapter Seven" or "7", before a `Chapter Title` | Optional |
| `Chapter Title` (alias `Heading 1`) | Starts a chapter | **Required** for each chapter, and cannot be empty |
| `Chapter Subtitle` | | |
| `Running Head` | Short form of the chapter title for running heads | Directly after the title or subtitle. Use it when the title is longer than 45 characters (warning W020 otherwise). |
| `Body Text` (aliases `Normal`, `Body Text First`) | Prose paragraphs | The first paragraph after a heading or scene break is set without an indent automatically. |
| `Subhead` (alias `Heading 2`) | A heading inside a chapter | Not listed in the contents |
| `Block Quote` | Quoted prose, set indented | |
| `Scene Break` | A break between scenes | Its text is ignored; an ornament is set instead. |
| `Lyric` | Lines of a song or poem | See below |
| `Lyric Credit` | Attribution after a lyric | |
| `Blank Page` | The next page is left blank | Text in it is ignored. What follows keeps its own recto rule (LAYOUT_SPEC S5). Counted in the four-blank-pages rule. |

### Back matter (after the last chapter; each starts a section)

| Style | Use |
| --- | --- |
| `Back Matter Heading` | Acknowledgements, About the Author, Notes and so on, followed by body styles |

## Lyrics and verse (Q15)

There are two equivalent ways to write lyrics:
- **one `Lyric` paragraph per line**, with an empty `Lyric` paragraph between stanzas; or
- **one `Lyric` paragraph per stanza**, with line breaks (Shift+Enter) between lines.

Indentation is written with **leading tabs**: one tab is one indent level, up to four. Leading spaces are treated as 2 spaces = 1 level, with warning W031. Line breaks, indentation and the author's punctuation are kept exactly. Lyrics are never justified or hyphenated.

## Character formatting

These are kept: **italic**, **bold**, **small caps**, superscript and subscript. They can be applied directly or through the character styles `Emphasis`, `Strong` and `Small Caps`.

These are ignored with a warning, because typography comes from the template:
- font name, size and colour;
- highlighting;
- character spacing;
- direct paragraph formatting (alignment, indents, spacing).

Underline becomes italic (W012). Hyperlinks keep their text and drop the link (W013), because KDP does not want annotations.

## Text

- Text is normalised to Unicode NFC.
- Straight quotes and double hyphens are converted to typographic quotes and dashes. This can be turned off in the settings.
- Non-breaking spaces and non-breaking hyphens are kept.
- **Every character must exist in the template font.** v1 (TeX Gyre Pagella) covers Latin, including Central and Eastern European languages, Turkish and Vietnamese. It does **not** cover Greek with accents (for example ά), Cyrillic, CJK or emoji; the coverage check found the Greek gap while building the acceptance manuscript. An unsupported character is error E040, reported with its paragraph and character.

## Not supported in v1: these are errors, so nothing is lost silently

| Code | Found | Fix |
| --- | --- | --- |
| E001 | Paragraph style not in this contract | Apply one of the styles above. The report lists them. |
| E002 | No `Title`, or no `Author` | Add them to the title page. |
| E003 | No chapter | Mark each chapter title with `Chapter Title`. |
| E004 | Empty `Chapter Title` or `Part Title` | Type the title, or remove the empty paragraph. |
| E005 | Front matter style after the first chapter, or body text before any chapter outside a front matter section | Move it, or use the right section heading. |
| E006 | `Running Head` not directly after a chapter title or subtitle | Move it under its chapter title. |
| E007 | Parts used for some chapters but not others | Give every chapter a part, or use no parts. |
| E010 | Image, drawing or shape | Remove it. Images are not supported in v1. |
| E011 | Table | Convert it to text. |
| E012 | Footnote or endnote | Move the note into the text, or into a `Notes` back matter section. |
| E013 | Text box | Move its text into the body. |
| E014 | Tracked changes not accepted, or comments | Accept or reject all changes and delete comments. |
| E015 | Numbered or bulleted list | Write the items as paragraphs. |
| E016 | Embedded object, equation or field other than page breaks and hyperlinks | Remove it. |
| E017 | Macro-enabled file (`.docm`), encrypted or damaged file | Save as a normal `.docx`. |
| E040 | Character not in the template font | Replace it, or choose a template whose font covers it (Milestone 4). |
| E041 | Text after a `Back Matter Heading` that is not body text | |

## Warnings (conversion continues)

| Code | Found | What Quire does |
| --- | --- | --- |
| W010 | Direct font, size or colour formatting | Ignores it. |
| W011 | Direct paragraph formatting | Ignores it. |
| W012 | Underline | Sets it as italic. |
| W013 | Hyperlink | Keeps the text and drops the link. |
| W014 | Manual page or section break | Ignores it. Use `Blank Page` or the section styles instead. |
| W020 | Chapter title over 45 characters with no `Running Head` | Shortens the running head at a word boundary and adds "…". |
| W021 | Chapter with no text | Keeps the chapter page. |
| W030 | Empty `Body Text` paragraphs | Removes them. Use `Scene Break` for intentional space. |
| W031 | Lyric indented with spaces | Converts 2 spaces to 1 indent level. |
| W032 | Straight quotes or double hyphens | Converts them. This is a notice; no fix is needed. |
