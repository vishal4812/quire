"""Minimal book model for the engine comparison (the real parser and model come in Milestone 2).
Groups the acceptance manuscript's paragraphs into front matter, parts, chapters and blocks."""
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "samples"))
import acceptance_content as C  # noqa: E402

Run = tuple  # (text, frozenset(marks))


@dataclass
class Block:
    kind: str                      # para, subhead, quote, scene, lyric_stanza, credit
    runs: list = field(default_factory=list)
    lines: list = field(default_factory=list)   # lyric: [(indent, text)]
    first: bool = False            # no indent (first paragraph after a heading or scene break)


@dataclass
class Section:
    kind: str                      # chapter, front, back
    title: str
    number: str | None = None
    subtitle: str | None = None
    running_head: str | None = None
    blocks: list = field(default_factory=list)
    part: int | None = None


@dataclass
class Book:
    title: str = ""
    subtitle: str = ""
    author: str = ""
    publisher: str = ""
    half_title: bool = False
    copyright: list = field(default_factory=list)
    dedication: str = ""
    blank_after_copyright: int = 0
    epigraph: str = ""
    epigraph_source: str = ""
    front: list = field(default_factory=list)
    parts: list = field(default_factory=list)       # (number, title)
    chapters: list = field(default_factory=list)
    back: list = field(default_factory=list)


def runs_of(raw) -> list:
    return [(r, frozenset()) if isinstance(r, str) else (r[0], frozenset(r[1])) for r in raw]


def text_of(raw) -> str:
    return "".join(r if isinstance(r, str) else r[0] for r in raw)


def running_head(sec: Section) -> str:
    if sec.running_head:
        return sec.running_head
    if len(sec.title) > 45:
        return sec.title[:45].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return sec.title


def load() -> Book:
    b = Book()
    cur: Section | None = None
    pending_part_number = None
    pending_chapter_number = None
    lyric: list | None = None
    after_heading = True

    def flush_lyric():
        nonlocal lyric
        if lyric:
            cur.blocks.append(Block("lyric_stanza", lines=lyric))
        lyric = None

    for style, raw in C.book():
        text = text_of(raw)
        if style != "Lyric":
            flush_lyric()
        if style == "Half Title":
            b.half_title = True
        elif style == "Title":
            b.title = text
        elif style == "Subtitle":
            b.subtitle = text
        elif style == "Author":
            b.author = text
        elif style == "Publisher":
            b.publisher = text
        elif style == "Copyright":
            b.copyright.append(text)
        elif style == "Dedication":
            b.dedication = text
        elif style == "Blank Page":
            b.blank_after_copyright += 1
        elif style == "Epigraph":
            b.epigraph = text
        elif style == "Epigraph Source":
            b.epigraph_source = text
        elif style == "Contents Here":
            pass
        elif style in ("Front Matter Heading", "Back Matter Heading"):
            cur = Section("front" if style.startswith("Front") else "back", text)
            (b.front if cur.kind == "front" else b.back).append(cur)
            after_heading = True
        elif style == "Part Number":
            pending_part_number = text
        elif style == "Part Title":
            b.parts.append((pending_part_number, text))
            pending_part_number = None
        elif style == "Chapter Number":
            pending_chapter_number = text
        elif style == "Chapter Title":
            cur = Section("chapter", text, number=pending_chapter_number, part=len(b.parts) - 1 if b.parts else None)
            b.chapters.append(cur)
            pending_chapter_number = None
            after_heading = True
        elif style == "Chapter Subtitle":
            cur.subtitle = text
        elif style == "Running Head":
            cur.running_head = text
        elif style == "Body Text":
            cur.blocks.append(Block("para", runs_of(raw), first=after_heading))
            after_heading = False
        elif style == "Subhead":
            cur.blocks.append(Block("subhead", runs_of(raw)))
            after_heading = True
        elif style == "Block Quote":
            cur.blocks.append(Block("quote", runs_of(raw)))
            after_heading = True
        elif style == "Scene Break":
            cur.blocks.append(Block("scene"))
            after_heading = True
        elif style == "Lyric Credit":
            cur.blocks.append(Block("credit", runs_of(raw)))
            after_heading = True
        elif style == "Lyric":
            for line in text.split("\n"):
                if line == "":
                    flush_lyric()
                    continue
                stripped = line.lstrip("\t")
                lyric = (lyric or []) + [(len(line) - len(stripped), stripped)]
            if "\n" in text:
                flush_lyric()
        else:
            raise ValueError(f"unexpected style {style}")
    flush_lyric()
    return b
