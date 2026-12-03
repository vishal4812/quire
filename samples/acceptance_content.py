"""Content of the acceptance manuscript "The Night Ferry Songbook".

Entirely original, fictional text written for testing Quire; the author, publisher, places and songs are invented.
The book is a list of paragraphs (style, runs). A run is plain text or (text, {"italic"|"bold"|"smallcaps"|"superscript"}).
Prose filler is generated deterministically from hand-written sentences, so the book is long enough to exercise a
multi-page contents and many chapter endings, while staying identical on every build.
"""
import random

TITLE = "The Night Ferry Songbook"
SUBTITLE = "Stories and songs from a harbour town"
AUTHOR = "Elin Varga"
PUBLISHER = "Quire Sample Editions"

NUMBER_WORDS = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
                "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"]


def number_words(n: int) -> str:
    if n <= 20:
        return NUMBER_WORDS[n - 1]
    tens = {2: "Twenty", 3: "Thirty", 4: "Forty"}[n // 10]
    return tens if n % 10 == 0 else f"{tens}-{NUMBER_WORDS[n % 10 - 1].lower()}"


SENTENCES = [
    "The harbour lamps came on one by one, as if someone were counting them.",
    "Nobody in Port Wren trusted the timetable, least of all the ferry master.",
    "Gulls argued over the last of the herring boxes stacked by the customs shed.",
    "She kept the ticket in her coat pocket long after the crossing, folded into a small square.",
    "The tide had its own opinions and shared them twice a day.",
    "From the upper deck the town looked smaller, and somehow kinder.",
    "He hummed the tune under his breath, the way his grandmother had, a half-tone flat on the last bar.",
    "Rain arrived sideways, which was the only way it ever arrived on the quay.",
    "There were three bells on the ferry, and only one of them still meant anything.",
    "The café on the slipway sold tea in glasses and never asked where you were going.",
    "By the second winter the choir had learned to sing over the engine.",
    "Somewhere below, a radio played a song that nobody admitted to knowing.",
    "The night boat left when it was ready, and it was rarely ready.",
    "Old Mrs Halloran kept a list of every passenger who had ever missed it.",
    "Lanterns swung from the rigging like slow, patient metronomes.",
    "The far shore was only eleven miles away, but nobody measured it in miles.",
    "Her father had painted the hull blue every spring, and every autumn the sea took the colour back.",
    "They rehearsed in the waiting room, between the timetable and the lost-property cupboard.",
    "On clear nights you could hear the lighthouse keeper's gramophone across the water.",
    "The fog horn sounded a long low note, and the choir answered it in harmony.",
    "No one could remember who had written the first verse; everyone remembered who had ruined the second.",
    "Fishermen mended nets by the light of the chip-shop window.",
    "The ticket inspector punched each ticket twice, for luck.",
    "When the engine stopped mid-crossing, the silence was enormous.",
    "Children dared one another to touch the cold brass of the ship's bell.",
    "In summer the crossing smelled of diesel and strawberries.",
    "A single stubborn star stayed above the mast all the way across.",
    "The harbour wall had been rebuilt so often that it was mostly memory.",
    "Every song they sang was about leaving, and every one of them stayed.",
    "The ferry master wrote the departure time in chalk and then, very slowly, rubbed it out.",
    "Somebody always brought a flask of something stronger than tea.",
    "The oldest chart in the wheelhouse still showed an island that had washed away.",
    "Rope creaked against the bollards like an old door in a quiet house.",
    "The town band played on the pier every Sunday, whether or not anyone listened.",
    "Moonlight laid a road across the water that only the ferry was allowed to take.",
    "At the far quay the passengers stepped off as if waking from the same long dream.",
]

OPENINGS = [
    "It began, as most things in Port Wren began, with the ferry running late.",
    "The first time Ada sang on the night boat, she was nine years old and furious.",
    "Every town has a song it pretends not to know; ours had a whole book of them.",
    "That winter the harbour froze at the edges, which had not happened in forty years.",
    "The choir met on Thursdays, except when the weather made it Wednesday.",
]

CHAPTER_TITLES = [
    "The Last Boat", "Lamps on the Quay", "Mrs Halloran's List", "The Waiting Room Choir", "Herring and Hymns",
    "Three Bells", "A Ticket Folded Small", "Fog Horn in A Minor", "The Painted Hull", "Customs and Excise",
    "What the Tide Said", "The Lighthouse Gramophone", "Rehearsal in the Rain", "Leaving, Again",
    "In Which the Ferry Master Explains, at Considerable Length and to Nobody in Particular, Why the Night Boat Never Leaves on Time",
    "The Engine Stops", "A Song Nobody Admits to Knowing", "Strawberries and Diesel",
    "The Long and Patient Disagreement Between the Harbour Wall and the Sea, as Recorded by the Choir",
    "Halfway", "The Stubborn Star", "Brass and Cold Hands", "The Missing Island", "Below Deck",
    "Moonlight Road", "The Second Verse", "Sunday on the Pier", "Arrival",
    "The Far Quay", "Strangers with Familiar Songs", "A Map of Small Mercies", "The Return Ticket",
    "Ada's Solo", "The Winter It Froze", "Letters Never Sent", "The Ferry Master's Chalk",
    "Lost Property", "Night Crossing, Slowly", "The Last Rehearsal", "Every Song About Leaving",
    "Harbour Lights, Reprise", "Home Is a Tide",
]
RUNNING_HEADS = {19: "The Harbour Wall and the Sea"}      # chapter 19 has an explicit Running Head; chapter 15 relies on W020
PARTS = [("Part One", "The Harbour", 1), ("Part Two", "The Crossing", 15), ("Part Three", "The Far Shore", 29)]

# ---------------------------------------------------------------- songs (original)
SONG_OF_THE_NIGHT_BOAT = [
    ["\tThe night boat waits for no one,", "\tand no one waits for her;", "\twe sing her out past the harbour wall", "\t\twhere the lamps begin to blur."],
    ["Row, row, the chart is wrong,", "\tthe island's gone below,", "but every verse we never wrote", "\tis written on the snow."],
    ["\tSo here's to the bell that still means something,",
     "\tto the rope and the rain and the tide that keeps time better than any clock that ever hung in the waiting room,",
     "\t\tand here's to us, who stayed."],
]
LONG_STANZA = ["Count the lamps from the slipway down:", "one for the baker, one for the town,", "one for the gulls and one for the bell,",
               "one for the sailor who never could tell", "\tif the light that he followed was home or was sea,", "\tone for my mother and one left for me,",
               "one for the ferry, one for the quay,", "one for the choir that sings out of key,", "one for the chart with its island of ghosts,",
               "one for the teacups, one for the toasts,", "\tone for the winter the harbour went white,", "\tone for the passengers lost in the night,",
               "one for the fog and one for the horn,", "one for the morning the songbook was born,", "one for the tide and one for the stone,",
               "\tand the last one, the last one, the last one: alone."]
FOG_HORN_LYRIC = "Low note, long note,\nanswer from the shore;\n\tsomebody's coming home tonight\n\t\twho's never come before."

MULTILINGUAL = [
    "The passengers that night came from everywhere. A French cook muttered “Ça alors, encore en retard !” and went back to his crêpes.",
    "Two German hikers studied the timetable: „Die Fähre fährt um neun Uhr — vielleicht.“ They laughed, because they had learned.",
    "A Polish fiddler tuned her strings and whispered “Zażółć gęślą jaźń” to warm up her fingers, a sentence with every awkward letter in it.",
    "The Czech engineer wrote “Příliš žluťoučký kůň úpěl ďábelské ódy” on the steamed-up window, then wiped it away.",
    "An old Vietnamese sailor sang “Thuyền về bến cũ, trăng soi mặt nước” so softly that only the choir heard it.",
    "And the Turkish deckhand, coiling rope, shrugged: “Gemi yine geç kalacak, her zamanki gibi; ağlamaya değmez.”",
]


def _prose(rng: random.Random, paragraphs: int, opening: str | None = None) -> list[str]:
    out = []
    for i in range(paragraphs):
        n = rng.randint(3, 9)
        s = " ".join(rng.choice(SENTENCES) for _ in range(n))
        if i == 0 and opening:
            s = f"{opening} {s}"
        out.append(s)
    return out


def book() -> list[tuple[str, list]]:
    """The manuscript as (style, runs) paragraphs, in order."""
    rng = random.Random(20261116)
    P: list[tuple[str, list]] = []
    add = lambda style, *runs: P.append((style, list(runs)))

    add("Half Title", TITLE)
    add("Title", TITLE)
    add("Subtitle", SUBTITLE)
    add("Author", AUTHOR)
    add("Publisher", PUBLISHER)
    add("Copyright", f"Copyright © 2026 {AUTHOR}, a fictional author. This sample text is part of Quire and is released under the MIT licence.")
    add("Copyright", "This is a sample manuscript written to test the Quire publishing system. All characters, places, songs and events are invented; any resemblance to real people or places is coincidental.")
    add("Copyright", f"First sample edition. Typeset by Quire. Published by {PUBLISHER}.")
    add("Blank Page", "")  # after the copyright verso: observable as an extra blank recto (S5)
    add("Dedication", "For everyone who ever missed the last boat.")
    add("Epigraph", "“A harbour is only a promise that the sea will let you go, and a song is only a promise that you will come back.”")
    add("Epigraph Source", "— from the Port Wren waiting-room wall")
    add("Contents Here", "")
    add("Front Matter Heading", "A Note on the Songs")
    add("Body Text", "The songs in this book were collected, misremembered and argued over by the Port Wren Ferry Choir. Where two versions exist, both appear; where none exists, the choir made one up. Line breaks and indentation follow the choir's own handwritten book, ", ("which is held together with string", {"italic"}), " and stored in the lost-property cupboard.")
    add("Body Text", "Readers are encouraged to sing along, preferably out of key, and ideally over the noise of an engine.")

    part_starts = {start: (num, title) for num, title, start in PARTS}
    for n, title in enumerate(CHAPTER_TITLES, start=1):
        if n in part_starts:
            add("Part Number", part_starts[n][0])
            add("Part Title", part_starts[n][1])
        add("Chapter Number", f"Chapter {number_words(n)}")
        add("Chapter Title", title)
        if n == 8:
            add("Chapter Subtitle", "or, Harmony for Beginners")
        if n in RUNNING_HEADS:
            add("Running Head", RUNNING_HEADS[n])

        # Chapter bodies vary in length so that endings fall on both rectos and versos.
        length = [2, 9, 4, 14, 6, 3, 11, 5, 8, 2, 16, 7][n % 12]
        paras = _prose(rng, length, OPENINGS[n % len(OPENINGS)] if n % 3 == 1 else None)
        for i, text in enumerate(paras):
            add("Body Text", text)
            if n == 1 and i == 0:
                add("Body Text", "The timetable said ", ("21:15", {"bold"}), ", the ferry master said “", ("presently", {"italic"}),
                    "”, and the choir — all ", ("twenty-three", {"smallcaps"}), " of them — said nothing at all. It was the 1", ("st", {"superscript"}),
                    " of December, and the boat was already forty minutes late.")
            if i == len(paras) // 2 and n % 4 == 2:
                add("Scene Break", "* * *")
        if n == 2:
            add("Subhead", "The Waiting Room")
            add("Body Text", "The waiting room had a stove, a clock that ran fast, and a noticeboard that nobody had updated since the island washed away.")
            add("Block Quote", "Passengers are reminded that the ferry departs at the discretion of the master, the tide and the weather, in that order of importance, and that complaints should be addressed to the sea.")
            add("Body Text", "Ada read the notice aloud every Thursday, in a different voice each time.")
        if n == 4:  # one paragraph per line, indentation by tabs, a line long enough to wrap (L1–L4)
            add("Body Text", "That night they sang the song that gave the book its name.")
            for s, stanza in enumerate(SONG_OF_THE_NIGHT_BOAT):
                if s:
                    add("Lyric", "")
                for line in stanza:
                    add("Lyric", line)
            add("Lyric Credit", "Words and music by the Port Wren Ferry Choir")
            add("Body Text", "Nobody clapped. On the night boat, you showed approval by humming the last line again.")
        if n == 12:  # a stanza longer than 12 lines may break between lines (L5)
            add("Body Text", "The counting song had sixteen lines and no chorus, which was exactly how the children liked it.")
            for line in LONG_STANZA:
                add("Lyric", line)
            add("Lyric Credit", "Children's counting song, Port Wren")
        if n == 8:  # one paragraph per stanza with soft line breaks (L1)
            add("Body Text", "The fog horn gave the note, and the basses took it up:")
            add("Lyric", FOG_HORN_LYRIC)
            add("Body Text", "It was the shortest song they knew, and they sang it the longest.")
        if n == 25:
            for t in MULTILINGUAL:
                add("Body Text", t)
        if n == 30:  # a very long paragraph, to test widow/orphan control across pages (T2)
            add("Body Text", " ".join(rng.choice(SENTENCES) for _ in range(60)))

    add("Back Matter Heading", "Acknowledgements")
    add("Body Text", "Thanks are due to the ferry master, who never once left on time, and to the Port Wren Ferry Choir, who forgave him every night.")
    add("Back Matter Heading", "About the Author")
    add("Body Text", f"{AUTHOR} is an invented author, created to test book layout software. She has never missed a ferry, because she does not exist.")
    return P
