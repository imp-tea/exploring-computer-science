from __future__ import annotations

import html
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote, urlparse

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PDF = ROOT / "ECS.pdf"
OUTPUT = ROOT / "ecs-curriculum"
ASSETS = OUTPUT / "assets"
IMAGES = ASSETS / "images"


@dataclass(frozen=True)
class Lesson:
    number: int
    days: str
    title: str
    summary: str
    start_page: int
    end_page: int

    @property
    def filename(self) -> str:
        return f"lesson-{self.number:02d}-{slugify(self.title)}.html"


@dataclass(frozen=True)
class Project:
    title: str
    filename: str
    start_page: int
    end_page: int


@dataclass(frozen=True)
class Unit:
    number: int
    title: str
    weeks: int | None
    intro_pages: tuple[int, int] | None
    lessons: tuple[Lesson, ...]
    project: Project | None = None

    @property
    def dirname(self) -> str:
        return f"unit-{self.number:02d}-{slugify(self.title)}"


def lesson(
    number: int,
    days: str,
    title: str,
    summary: str,
    start_page: int,
    end_page: int,
) -> Lesson:
    return Lesson(number, days, title, summary, start_page, end_page)


UNITS: tuple[Unit, ...] = (
    Unit(
        1,
        "Human–Computer Interaction",
        7,
        (26, 26),
        (
            lesson(1, "1–5", "Computers, Computing, and Identity", "Define computers and computing, study diverse computer scientists, and connect identity to computing.", 28, 34),
            lesson(2, "6–7", "Computer Hardware and Access", "Choose computer components for different users while considering accessibility and the digital divide.", 35, 40),
            lesson(3, "8", "Devices, Materials, and Sustainability", "Trace the materials and supply chains behind modern devices and consider more sustainable choices.", 41, 42),
            lesson(4, "9–10", "How the Internet Works", "Model the internet as a network and follow messages, packets, addresses, and transmission errors.", 43, 46),
            lesson(5, "11–12", "Search and Source Evaluation", "Practice effective searches and develop criteria for judging the reliability of online sources.", 47, 50),
            lesson(6, "13", "Web Applications, Data, and Privacy", "Analyze interactive web applications, the data they collect, and the privacy tradeoffs involved.", 51, 52),
            lesson(7, "14–15", "Digital Communication and Data Exchange", "Compare digital communication methods, their data exchanges, and guidelines for responsible use.", 53, 55),
            lesson(8, "16–18", "Online Data, Privacy, and Society", "Examine permanence, privacy, and real-world consequences of data shared online.", 56, 58),
            lesson(9, "19–20", "Telling Stories with Data", "Compare representations of the same data and investigate bias in data and generative systems.", 59, 65),
            lesson(10, "21–23", "Artificial Intelligence and Machine Learning", "Explore intelligence, training data, machine learning, natural-language processing, and algorithmic bias.", 66, 70),
            lesson(11, "24–28", "Culturally Situated Design Tools", "Use culturally situated design tools to connect mathematics, design, identity, and cultural context.", 71, 77),
            lesson(12, "29–30", "Human and Computer Communication", "Compare human instructions with the precision required by computer programs and algorithms.", 78, 82),
            lesson(13, "31–34", "Societal Impact of Technology", "Research a computing innovation and evaluate its benefits, harms, and social consequences.", 83, 85),
        ),
        Project("Societal Impact of Technology", "final-project-societal-impact-of-technology.html", 86, 87),
    ),
    Unit(
        2,
        "Problem Solving",
        4,
        (89, 89),
        (
            lesson(1, "1–2", "Data, Communities, and Problem Solving", "Connect data collection and research questions to community problems and social consequences.", 91, 93),
            lesson(2, "3", "The Four-Phase Problem-Solving Process", "Introduce Polya’s four phases and relate algorithms to problems people and computers can solve.", 94, 96),
            lesson(3, "4–5", "Problem-Solving Strategies", "Apply multiple planning strategies and consider how smart devices can support community solutions.", 97, 99),
            lesson(4, "6–8", "Cornrows and the Problem-Solving Process", "Use culturally situated design and cornrow curves to connect algorithms, mathematics, history, and representation.", 100, 104),
            lesson(5, "9–10", "Binary Numbers", "Count in binary, convert between binary and decimal, and connect binary representations to computing.", 105, 107),
            lesson(6, "11", "Search Algorithms and Bias", "Apply search strategies and examine how algorithmic decisions can reproduce bias.", 108, 110),
            lesson(7, "12–13", "Sorting Algorithms and Privacy", "Compare sorting methods, their efficiency, and the social and privacy effects of sorting systems.", 111, 114),
            lesson(8, "14", "Graphs and Minimum Spanning Trees", "Represent a problem as a graph and use minimum spanning trees to compare possible solutions.", 115, 117),
            lesson(9, "15–21", "Community Problems Project", "Apply the complete problem-solving process to a community problem and present a modeled solution.", 118, 121),
        ),
        Project("Community Problems", "final-project-community-problems.html", 122, 123),
    ),
    Unit(
        3,
        "Programming",
        7,
        (125, 125),
        (
            lesson(1, "1–4", "Names, Identity, and Scratch", "Learn the Scratch environment by animating names and exploring the cultural meaning of names.", 128, 133),
            lesson(2, "5", "Dialogue Between Sprites", "Write and program dialogue between sprites with timing that supports a clear conversation.", 134, 135),
            lesson(3, "6–8", "Community Landmarks and Sprite Motion", "Map community landmarks and program sprites with move, go-to, and glide blocks.", 136, 140),
            lesson(4, "9–11", "Celebration Animation: Events", "Plan a culturally grounded celebration animation controlled by mouse and keyboard events.", 141, 145),
            lesson(5, "12–13", "Celebration Animation: Broadcasts and Scenes", "Use broadcasts, receivers, backdrops, and scene transitions to structure an animation.", 146, 150),
            lesson(6, "14–15", "Variables Through Clothing", "Introduce variables and calculations through an outfit-selection program.", 151, 153),
            lesson(7, "16–18", "Conditionals, Milestones, and Equity", "Use conditionals and variables to model age-based responsibilities and critique point systems.", 154, 157),
            lesson(8, "19–21", "Current-Event Story Project", "Create a Scratch story about a current event and evaluate the medium’s strengths and limits.", 158, 164),
            lesson(9, "22–24", "Logical Operators and AI Decisions", "Use AND and OR in decision-making programs and connect complex conditions to AI systems.", 165, 167),
            lesson(10, "25–26", "Custom Blocks and Dance Animation", "Use abstraction and custom blocks to create and customize a themed dance animation.", 168, 171),
            lesson(11, "27–28", "Parameters and Timers", "Add inputs to custom blocks, build a timer, and discuss cultural representation in technology.", 172, 176),
            lesson(12, "29–31", "Budgets and Limited Resources", "Build a budget-based event planner and discuss resource constraints and automated loan decisions.", 177, 180),
            lesson(13, "32", "Final Project Planning", "Plan a final Scratch project with Polya’s problem-solving process.", 181, 182),
            lesson(14, "33–35", "Final Project Development and Peer Review", "Complete the project, test it, and revise it through structured peer review.", 187, 190),
            lesson(15, "36–37", "Presentations and Reflection", "Present final projects and reflect on growth across the programming unit.", 191, 192),
        ),
        Project("Scratch Final Project", "final-project-scratch.html", 183, 186),
    ),
    Unit(
        4,
        "Data and Computing",
        5,
        (194, 194),
        (
            lesson(1, "1", "Understanding Big Data", "Define big data through the five Vs and consider the benefits, costs, and sustainability of data centers.", 197, 200),
            lesson(2, "2–3", "Data Collection and Merging", "Collect personal data, combine inconsistent data sets, and examine the choices required to standardize data.", 201, 204),
            lesson(3, "4–5", "Navigating and Filtering Large Data Sets", "Use data tools, census data, research questions, and surveys to investigate large data sets.", 205, 208),
            lesson(4, "6", "Designing Surveys", "Write effective survey questions, predict their usefulness, and build an electronic survey.", 209, 210),
            lesson(5, "7–8", "Photos as a Data Source", "Treat images as data and use them to compare cultures, communities, and lived experiences.", 211, 213),
            lesson(6, "9–10", "Data for Community Health Problems", "Compare rural and urban health data and use evidence to analyze a community problem.", 214, 216),
            lesson(7, "11–12", "Mapping Data", "Translate addresses, sort location data, and plot points on layered maps.", 217, 219),
            lesson(8, "13–14", "Bubble Maps", "Encode multiple variables with bubble size and color to reveal geographic patterns.", 220, 221),
            lesson(9, "15–17", "Bar and Mosaic Plots", "Create and interpret bar and mosaic plots for categorical data and relationships.", 222, 228),
            lesson(10, "18–19", "Big Data Stakeholders and Ethics", "Investigate why organizations collect data and debate ethical uses of big data.", 229, 231),
            lesson(11, "20–21", "Data Analytics, Machine Learning, and Ethics", "Extract useful information from data sets and evaluate helpful and harmful applications.", 232, 236),
            lesson(12, "22–26", "Final Project Development", "Analyze collected data, build a defensible story, present findings, and reflect on limitations.", 237, 239),
        ),
        Project("Analyzing Data", "final-project-analyzing-data.html", 240, 241),
    ),
    Unit(5, "Robotics", 7, None, (), None),
)


@dataclass(frozen=True)
class ImageSpec:
    page: int
    filtered_index: int
    filename: str
    alt: str
    caption: str


IMAGE_SPECS: tuple[ImageSpec, ...] = (
    ImageSpec(34, 0, "identity-chart.png", "Blank identity chart with a central name box and eleven surrounding boxes connected by arrows", "Identity chart organizer"),
    ImageSpec(45, 0, "internet-message-route.png", "A message route from a sending laptop through a router and server to a receiving laptop", "Message passing through the internet"),
    ImageSpec(63, 0, "room-picture-data-source.png", "A teenager seated in a room containing electronics, toys, awards, pictures, and other objects", "Picture used as a data source in the room activity"),
    ImageSpec(65, 0, "room-word-cloud-data-source.png", "A word cloud emphasizing car, ribbon, television, and toy among other objects", "Word-cloud version of the room data"),
    ImageSpec(139, 0, "scratch-move-block.png", "Scratch block: move 10 steps", "Scratch move block"),
    ImageSpec(139, 1, "scratch-go-to-block.png", "Scratch block: go to x 120 y 113", "Scratch go-to block"),
    ImageSpec(139, 2, "scratch-glide-block.png", "Scratch block: glide 1 second to x 120 y 113", "Scratch glide block"),
    ImageSpec(148, 0, "scratch-broadcast-blocks.png", "Scratch script that responds to the space key, speaks, then broadcasts a scene message and waits", "Scratch broadcast example"),
    ImageSpec(155, 0, "scratch-age-conditional.png", "Scratch if block checking whether age is greater than 12 and announcing three responsibilities", "Scratch conditional based on age"),
    ImageSpec(157, 0, "scratch-points-variable.png", "Scratch if block that checks a job, sets points, and reports the points earned", "Scratch variable and conditional example"),
    ImageSpec(175, 0, "scratch-custom-block-input.png", "Scratch custom block definition with an input controlling the number of repeated turns", "Custom Scratch block with an input"),
    ImageSpec(221, 0, "bubble-map.png", "Map of Chicago farmers markets using colored bubbles of different sizes", "Bubble map example"),
    ImageSpec(226, 0, "birth-month-bar-plot.png", "Bar plot showing counts for each birth month in a sample class", "Sample birth-month bar plot"),
)


RESOURCE_PAGE_TITLES = {
    34: "Identity Chart Activity",
    38: "Computer Buying Project",
    40: "Computer Buying Project Sample Rubric",
    50: "Sample Scavenger Hunt",
    58: "Privacy Activity",
    63: "Group A: Room Activity — Picture",
    64: "Group B: Room Activity — Entire Word List",
    65: "Group C: Room Activity — Word Cloud",
    81: "Following Directions Quiz",
    82: "Drawing Pictures Activity",
    87: "Final Project Sample Rubric",
    110: "Tower Building Activity",
    123: "Final Project Sample Rubric",
    133: "Name Sample Rubric",
    139: "Moving Project",
    140: "Map Route Activity",
    144: "Create Your Own Party Animation",
    145: "Create Your Own Party Animation Sample Rubric",
    149: "Scratch Broadcast Role Play",
    157: "Enhance the Jobs Program Project",
    162: "Create Your Own Story",
    163: "Story Project Sample Rubric",
    164: "Peer Review Sheet",
    171: "Dance Animation Project",
    175: "Role Play of Custom Blocks with Inputs",
    176: "How to Make a Timer in Scratch",
    180: "Plan a Celebration Project",
    185: "Final Project Teacher Sample Rubric",
    189: "Sample Peer/Student Review Sheet",
    200: "Big Data Search Activity",
    208: "US Census Scavenger Hunt Notes",
    226: "Sample Birth Month Bar Plot",
    227: "Public Agenda Bar Plot Activity",
    228: "Public Agenda Mosaic Plot Activity",
    241: "Final Project Sample Rubric",
}


STANDALONE_HEADINGS = {
    "Course Overview",
    "Historical Context",
    "Co-redesign of ECS v. 10",
    "Standards",
    "Prerequisites",
    "Hardware",
    "Software",
    "The Instructional Philosophy of Exploring Computer Science",
    "Curricular Approach",
    "Concrete Instructional Strategies",
    "Pedagogy and Professional Development",
    "Assessment",
    "Overview of the Instructional Materials",
    "Recommendations for Curriculum Adoption",
    "Unifying Themes, Practices, and Literacies",
    "The three themes are:",
    "Topic Description and Objectives",
    "Student Activities",
    "Student Activities:",
    "Teaching/Learning Strategies",
    "Teaching/Learning Strategies:",
    "Teaching and Learning Strategies",
    "Teaching & learning strategies:",
    "Resources",
    "Resources:",
    "Supplemental Resources",
    "Preparation",
    "Materials",
    "Presentation Requirements:",
    "Suggestions:",
}


def slugify(value: str) -> str:
    value = value.lower().replace("–", "-").replace("—", "-").replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def relative_href(source_file: Path, target: Path) -> str:
    return Path(os.path.relpath(target, source_file.parent)).as_posix()


def is_pdf_footer(text: str) -> bool:
    stripped = text.strip()
    if stripped.startswith("©University of Oregon"):
        return True
    if stripped in {"Version 10", "Version 10.0"}:
        return True
    return stripped.startswith("Exploring Computer Science") and bool(re.search(r"\s{2,}\d+\s*$", text))


def clean_page_lines(reader: PdfReader, page_number: int) -> list[str]:
    raw = reader.pages[page_number - 1].extract_text(extraction_mode="layout") or ""
    lines: list[str] = []
    blank = False
    for raw_line in raw.splitlines():
        line = raw_line.replace("\u00a0", " ").replace("\u200b", "").rstrip()
        if is_pdf_footer(line):
            continue
        if not line.strip():
            if lines and not blank:
                lines.append("")
            blank = True
            continue
        blank = False
        lines.append(line)
    while lines and not lines[-1]:
        lines.pop()
    return lines


URL_REWRITES = {
    "https://csdt.rpi": "https://csdt.rpi.edu/culture/legacy/index2.html",
    "https://csdt.rpi.": "https://csdt.rpi.edu/culture/legacy/index2.html",
    "https://csdt.rpi./": "https://csdt.rpi.edu/culture/legacy/index2.html",
    "https://support.google.com/surveys/answer/2372144?h": "https://support.google.com/surveys/answer/2372144?hl=en",
    "https://www.cdc.gov/mmwr/volumes/72/su/su7201a6.htm": "https://www.cdc.gov/mmwr/volumes/72/su/su7201a6.html",
    "https://data.hrsa.gov/maps/health-equihttps://youtu.be/k_-Z_TkHMqA?si=1Q1RldBpk3DwCT6O)ty": "https://data.hrsa.gov/maps/health-equity",
    "http://scratched@media.mit.edu": "mailto:scratched@media.mit.edu",
}


def normalize_url(uri: str) -> str:
    uri = URL_REWRITES.get(uri, uri)
    parsed = urlparse(uri)
    if parsed.netloc in {"google.com", "www.google.com"} and parsed.path == "/search":
        return ""
    if parsed.netloc == "www.youtube-nocookie.com" and parsed.path.startswith("/embed/"):
        video_id = parsed.path.removeprefix("/embed/")
        return f"https://www.youtube.com/watch?v={video_id}"
    return uri


def page_uris(reader: PdfReader, page_number: int) -> list[str]:
    found: list[str] = []
    page = reader.pages[page_number - 1]
    for reference in page.get("/Annots", []):
        try:
            annotation = reference.get_object()
            action = annotation.get("/A")
            uri = str(action.get("/URI")) if action and action.get("/URI") else ""
        except Exception:
            continue
        uri = normalize_url(uri)
        if uri and uri not in found:
            found.append(uri)
    return found


def strip_url_punctuation(value: str) -> tuple[str, str]:
    trailing = ""
    while value and value[-1] in ".,;:!?)]}":
        trailing = value[-1] + trailing
        value = value[:-1]
    return value, trailing


URL_PATTERN = re.compile(r"https?://[^\s<>]+")


def inline_html(text: str) -> str:
    parts: list[str] = []
    cursor = 0
    for match in URL_PATTERN.finditer(text):
        parts.append(html.escape(text[cursor : match.start()]))
        url, trailing = strip_url_punctuation(match.group(0))
        normalized = normalize_url(url)
        if normalized:
            label = normalized.removeprefix("mailto:")
            parts.append(
                f'<a href="{html.escape(normalized, quote=True)}">{html.escape(label)}</a>{html.escape(trailing)}'
            )
        else:
            parts.append(f"{html.escape(url)}{html.escape(trailing)}")
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    return "".join(parts)


def normalize_text(parts: Iterable[str]) -> str:
    result = ""
    for raw in parts:
        part = re.sub(r"\s+", " ", raw.strip())
        if not part:
            continue
        if result and result[-1] in "-/":
            result += part
        elif result:
            result += " " + part
        else:
            result = part
    result = re.sub(r"\s+([,.;:?!])", r"\1", result)
    repairs = {
        "https://csdt.rpi. edu/culture/legacy/index2.html": "https://csdt.rpi.edu/culture/legacy/index2.html",
        "Materials_GR10_Iden tity_and_Survivance_Iceberg_Worksheet.pdf": "Materials_GR10_Identity_and_Survivance_Iceberg_Worksheet.pdf",
        "anna_rosling_ronnlund_see_how_the_rest_of_the_world_lives_organized_ by_income": "anna_rosling_ronnlund_see_how_the_rest_of_the_world_lives_organized_by_income",
        "su7201a6.htm l": "su7201a6.html",
        "&mo destbranding=1": "&modestbranding=1",
    }
    for broken, repaired in repairs.items():
        result = result.replace(broken, repaired)
    return result.strip()


def bullet_info(line: str) -> tuple[str, int, str] | None:
    indent = len(line) - len(line.lstrip())
    stripped = line.lstrip()
    bullet_match = re.match(r"^([●○■•▪§])\s*(.*)$", stripped)
    if bullet_match:
        return "ul", indent, bullet_match.group(2).strip()
    lower_o_match = re.match(r"^[oO]\s{2,}(.*)$", stripped)
    if lower_o_match:
        return "ul", indent, lower_o_match.group(1).strip()
    numbered_match = re.match(r"^(\d+|[A-Ja-j])\.\s+(.*)$", stripped)
    if numbered_match:
        return "ol", indent, numbered_match.group(2).strip()
    return None


def render_list(items: list[tuple[str, int, str]]) -> str:
    if not items:
        return ""
    base_indent = min(indent for _, indent, _ in items)
    normalized: list[tuple[str, int, str]] = []
    prior_level = 0
    for kind, indent, text in items:
        level = max(0, round((indent - base_indent) / 10))
        level = min(level, prior_level + 1, 4)
        normalized.append((kind, level, text))
        prior_level = level

    class ListNode:
        def __init__(self, kind: str, text: str):
            self.kind = kind
            self.text = text
            self.children: list[ListNode] = []

    roots: list[ListNode] = []
    latest_at_level: list[ListNode] = []
    for kind, level, text in normalized:
        node = ListNode(kind, text)
        if level == 0 or not latest_at_level:
            roots.append(node)
            level = 0
        else:
            level = min(level, len(latest_at_level))
            latest_at_level[level - 1].children.append(node)
        latest_at_level = latest_at_level[:level]
        latest_at_level.append(node)

    def render_nodes(nodes: list[ListNode]) -> str:
        chunks: list[str] = []
        index = 0
        while index < len(nodes):
            kind = nodes[index].kind
            siblings: list[ListNode] = []
            while index < len(nodes) and nodes[index].kind == kind:
                siblings.append(nodes[index])
                index += 1
            chunks.append(f"<{kind}>")
            for node in siblings:
                children = render_nodes(node.children) if node.children else ""
                chunks.append(f"<li>{inline_html(node.text)}{children}</li>")
            chunks.append(f"</{kind}>")
        return "\n".join(chunks)

    return render_nodes(roots)


def split_labeled_heading(text: str) -> tuple[str, str] | None:
    patterns = (
        (r"^Topic Description:\s*(.*)$", "Topic description"),
        (r"^Objectives(?:\s*:\s*(.*))?$", "Objectives"),
        (r"^Outline of the Lesson:?\s*(.*)$", "Outline of the lesson"),
        (r"^Student Activities:?\s*(.*)$", "Student activities"),
        (r"^Teaching/Learning Strategies:?\s*(.*)$", "Teaching and learning strategies"),
        (r"^Teaching and Learning Strategies:?\s*(.*)$", "Teaching and learning strategies"),
        (r"^Teaching & learning strategies:?\s*(.*)$", "Teaching and learning strategies"),
        (r"^Resources:?\s*(.*)$", "Resources"),
        (r"^Supplemental Resources:?\s*(.*)$", "Supplemental resources"),
    )
    for pattern, label in patterns:
        match = re.match(pattern, text, flags=re.IGNORECASE)
        if match:
            return label, (match.group(1) or "").strip()
    return None


def is_day_heading(text: str) -> tuple[str, str] | None:
    match = re.match(r"^(Day\s+\d+)\s*:?\s*(.*)$", text, flags=re.IGNORECASE)
    if not match:
        return None
    remainder = match.group(2).strip()
    if remainder and len(remainder) > 80:
        return None
    return match.group(1).title(), remainder


def linked_resource_label(uri: str) -> str:
    parsed = urlparse(uri)
    host = parsed.netloc.removeprefix("www.")
    tail = unquote(parsed.path.rstrip("/").split("/")[-1])
    tail = re.sub(r"[-_]+", " ", tail)
    tail = re.sub(r"\.(html?|pdf)$", "", tail, flags=re.IGNORECASE)
    if tail and len(tail) <= 60:
        return f"{host}: {tail}"
    return host or uri


def table_cell_html(value: str) -> str:
    return html.escape(value).replace("\n", "<br>")


def semantic_table(headers: tuple[str, ...], rows: tuple[tuple[str, ...], ...]) -> str:
    head = "".join(f'<th scope="col">{table_cell_html(value)}</th>' for value in headers)
    body: list[str] = []
    for row in rows:
        if len(row) == 1:
            body.append(f'<tr><th scope="rowgroup" colspan="{len(headers)}">{table_cell_html(row[0])}</th></tr>')
            continue
        padded = row + ("",) * (len(headers) - len(row))
        cells = f'<th scope="row">{table_cell_html(padded[0])}</th>'
        cells += "".join(f"<td>{table_cell_html(value)}</td>" for value in padded[1 : len(headers)])
        body.append(f"<tr>{cells}</tr>")
    return (
        "<table>\n"
        f"<thead><tr>{head}</tr></thead>\n"
        f"<tbody>{''.join(body)}</tbody>\n"
        "</table>"
    )


def render_outline_table(lines: list[str]) -> str:
    clean = list(lines)
    while clean and not clean[0].strip():
        clean.pop(0)
    while clean and not clean[-1].strip():
        clean.pop()
    if not clean:
        return ""

    header_index = next(
        (index for index, line in enumerate(clean) if "Segment" in line and "Reason/Purpose" in line),
        None,
    )
    prefix: list[str] = []
    split_column: int | None = None
    if header_index is not None:
        prefix = [line.strip() for line in clean[:header_index] if line.strip()]
        split_column = clean[header_index].find("Reason/Purpose")
        clean = clean[header_index + 1 :]
    else:
        candidates: list[int] = []
        for line in clean:
            gaps = [
                match
                for match in re.finditer(r"\s{8,}", line)
                if match.start() > 15 and match.end() < len(line)
            ]
            if gaps:
                candidates.append(max(gaps, key=lambda match: len(match.group(0))).end())
        if candidates:
            candidates.sort()
            split_column = candidates[len(candidates) // 2]

    prefix_html = "".join(f"<p>{inline_html(text)}</p>" for text in prefix)
    if split_column is None:
        items = "".join(f"<li>{inline_html(line.strip())}</li>" for line in clean if line.strip())
        return prefix_html + (f"<ul>{items}</ul>" if items else "")

    groups: list[list[tuple[str, str]]] = []
    current: list[tuple[str, str]] = []
    for line in clean:
        if not line.strip():
            if current:
                groups.append(current)
                current = []
            continue
        left = line[:split_column].strip()
        right = line[split_column:].strip() if len(line) > split_column else ""
        if re.match(r"^Day\s+\d+", left, flags=re.IGNORECASE) and current:
            groups.append(current)
            current = []
        current.append((left, right))
    if current:
        groups.append(current)

    rows: list[tuple[str, str]] = []
    for group in groups:
        left_lines = tuple(value for value, _ in group if value)
        right_lines = tuple(value for _, value in group if value)
        left_text = "\n".join(left_lines)
        right_text = "\n".join(right_lines)
        if not left_text and rows:
            prior_left, prior_right = rows[-1]
            rows[-1] = (prior_left, normalize_text((prior_right, right_text)))
        else:
            rows.append((left_text, right_text))
    return prefix_html + semantic_table(("Segment", "Reason or purpose"), tuple(rows))


def render_special_page(page_number: int) -> str | None:
    if page_number == 38:
        components = (
            "Laptop or desktop",
            "Processor (CPU)",
            "Graphics",
            "Screen resolution",
            "Operating system",
            "Memory (RAM)",
            "Hard drive (storage)",
            "Optical drive",
            "Monitor or screen size",
            "Camera details, if applicable",
            "Battery life, if applicable",
            "Other accessories or details",
            "Cost",
        )
        rows = "\n".join(
            f'<tr><th scope="row">{html.escape(component)}</th><td></td><td></td><td></td><td></td></tr>'
            for component in components
        )
        return f"""<h2>Computer Buying Project</h2>
<p>Choose one interview about buying a new computer. Give the buyer at least four options, then recommend one. Present the project to the class.</p>
<p>The final product may be a presentation, debate, skit, video, or another approved format.</p>
<p>Include:</p>
<ul>
<li>A title and the group members’ names</li>
<li>The chosen or assigned scenario</li>
<li>A computer comparison chart</li>
<li>The selected computer</li>
<li>A justification for the selection, supported by the Computer Components Checklist</li>
</ul>
<p>Be prepared to answer questions about the group’s choices.</p>
<h3>Example computer comparison chart</h3>
<p>Add information or substitute different computers as appropriate for the scenario.</p>
<table>
<thead>
<tr><th scope="col">Component</th><th scope="col">Dell Inspiron</th><th scope="col">MacBook Pro</th><th scope="col">MacBook Air</th><th scope="col">Chromebook</th></tr>
</thead>
<tbody>
{rows}
</tbody>
</table>"""
    if page_number == 39:
        return """<h2>Computer Components Checklist</h2>
<p>Investigate these components with a group of up to four students:</p>
<ol>
<li>Processor</li>
<li>Graphics card</li>
<li>Screen resolution</li>
<li>Operating system</li>
<li>Memory</li>
<li>Hard drive</li>
<li>Optical drive</li>
<li>Monitor or screen size</li>
<li>Camera megapixels</li>
<li>Keyboard</li>
<li>Mouse</li>
<li>Speakers</li>
</ol>
<p>For each component, record:</p>
<ul>
<li>Its name</li>
<li>What it is used for</li>
<li>The available options or sizes</li>
<li>Why it belongs in the proposed computer</li>
</ul>"""
    if page_number == 40:
        rows = (
            ("Product",),
            ("Title with group members’ names", "5", "", "", ""),
            ("Scenario is described", "10", "", "", ""),
            ("Computer comparison chart with at least four options", "10", "", "", ""),
            ("Chart includes the options’ specifications", "5", "", "", ""),
            ("Options fit the scenario", "10", "", "", ""),
            ("Justification for the computer choice", "10", "", "", ""),
            ("Choice fits the scenario", "10", "", "", ""),
            ("Visuals of the choices", "10", "", "", ""),
            ("Computer Components Checklist", "5", "", "", ""),
            ("Presentation",),
            ("Present all required parts", "10", "", "", ""),
            ("All group members participate", "5", "", "", ""),
            ("Answer questions", "10", "", "", ""),
            ("Extension",),
            ("Creativity above and beyond the requirements", "Up to 10", "", "", ""),
            ("Total", "100 + 10", "", "", ""),
        )
        return (
            "<h2>Computer Buying Project Sample Rubric</h2>"
            "<p>Group members: ________________________________________________</p>"
            + semantic_table(("Requirement", "Points possible", "Yes", "No", "Points earned"), rows)
        )
    if page_number == 87:
        rows = (
            (
                "Research",
                "Limited or unreliable sources are used.",
                "Some credible sources are used, but not consistently.",
                "Mostly credible sources are used, with clear evaluation of credibility.",
                "All sources are credible, reputable, and well evaluated.",
            ),
            (
                "Benefits",
                "Benefits are limited or incorrect.",
                "Some benefits are identified, but lack depth or accuracy.",
                "Benefits are thoroughly researched and clearly explained.",
                "Benefits are analyzed in depth and supported by evidence from multiple sources.",
            ),
            (
                "Drawbacks",
                "Drawbacks are limited or incorrect.",
                "Some drawbacks are identified, but lack depth or accuracy.",
                "Drawbacks are thoroughly researched and clearly explained.",
                "Drawbacks are analyzed in depth and supported by evidence from multiple sources.",
            ),
            (
                "Strategies to minimize drawbacks",
                "Strategies are missing or irrelevant.",
                "Some strategies are suggested, but they are not well developed.",
                "Clear, relevant strategies are proposed.",
                "Strategies are comprehensive and well reasoned.",
            ),
            (
                "Presentation",
                "The visual aid is absent or irrelevant; preparation and polish are limited.",
                "A visual aid is present but does not strongly support the presentation.",
                "The visual aid improves understanding; the presentation is well prepared.",
                "The visual aid is engaging and highly relevant; content and delivery are exceptional.",
            ),
            (
                "Group interaction and participation",
                "Collaboration is limited, participation is uneven, and members are disengaged.",
                "Some members participate, but interaction is limited.",
                "Most members contribute and interact well.",
                "Collaboration and participation are strong and seamless.",
            ),
        )
        return "<h2>Final Project Sample Rubric</h2>" + semantic_table(("Criterion", "1", "2", "3", "4"), rows)
    if page_number == 123:
        rows = (
            ("Detailed plans",),
            ("Clearly identify the problem, overall plan, and strategies", "10", "", "", ""),
            ("Research",),
            (
                "Include each member’s research and identify who benefits from the problem and who is harmed by it",
                "20",
                "",
                "",
                "",
            ),
            ("Modeled project parts",),
            ("Graph or visualization 1 with summary statement", "10", "", "", ""),
            ("Graph or visualization 2 with summary statement", "10", "", "", ""),
            ("Solution labeled on the graphs or visualizations", "10", "", "", ""),
            ("Table showing an approach consistent with the visualizations", "10", "", "", ""),
            ("Other conditions to consider", "10", "", "", ""),
            ("Presentation",),
            ("All group members participate", "5", "", "", ""),
            ("Present all parts of the project", "10", "", "", ""),
            ("Answer audience questions", "5", "", "", ""),
            ("Total", "100", "", "", ""),
        )
        return (
            "<h2>Final Project Sample Rubric</h2>"
            "<p>Group members: ________________________________________________</p>"
            + semantic_table(("Requirement", "Points possible", "Yes", "No", "Points earned"), rows)
        )
    if page_number == 133:
        rows = (
            ("A separate sprite for each letter of the name", "5", "", "", ""),
            ("At least three different interesting behaviors", "5", "", "", ""),
            ("Every letter has a behavior", "4", "", "", ""),
            ("The forever block is used", "3", "", "", ""),
            ("The student can explain the meaning of the new name", "3", "", "", ""),
            ("Total", "20", "", "", ""),
        )
        return "<h2>Name Sample Rubric</h2>" + semantic_table(
            ("Requirement", "Points possible", "Yes", "No", "Points earned"), rows
        )
    if page_number == 145:
        rows = (
            ("Completed storyboard with backdrops, labeled events, sprites, and speech bubbles", "5", "", "", ""),
            ("At least three scenes", "4", "", "", ""),
            ("Two choices per conversation, excluding the final conversation", "3", "", "", ""),
            ("Backdrops or costumes change in response to clicks or key presses", "4", "", "", ""),
            ("Sprites change costume or move", "4", "", "", ""),
            ("Say-for-seconds blocks explain what each letter represents", "3", "", "", ""),
            ("Program can be reset", "2", "", "", ""),
            ("Total", "25", "", "", ""),
            ("Extra fun",),
            ("Recorded sounds play when selected sprites are clicked or typed", "2", "", "", ""),
            ("Total with extra fun", "27", "", "", ""),
        )
        return "<h2>Create Your Own Party Animation Sample Rubric</h2>" + semantic_table(
            ("Requirement", "Points possible", "Yes", "No", "Points earned"), rows
        )
    if page_number == 163:
        rows = (
            ("Detailed storyboard showing the story, programming elements, and action", "5", "", "", ""),
            ("At least three scenes", "10", "", "", ""),
            ("At least three different sprites", "10", "", "", ""),
            ("At least eight say or think boxes", "10", "", "", ""),
            ("Animated character movement", "5", "", "", ""),
            ("Broadcasts change scenes", "10", "", "", ""),
            ("Characters take turns speaking", "5", "", "", ""),
            ("At least one conversation between characters", "5", "", "", ""),
            ("A title scene with the presenter’s name", "5", "", "", ""),
            ("Story initializes itself", "4", "", "", ""),
            ("The entire story plays after one click", "4", "", "", ""),
            ("Explain how broadcasts transition between scenes", "10", "", "", ""),
            ("Peer-review sheets", "12", "", "", ""),
            ("Extra credit for creativity", "5", "", "", ""),
            ("Total", "", "", "", ""),
        )
        return (
            "<h2>Story Project Sample Rubric</h2>"
            "<p>Presenter names: ________________________________________________</p>"
            + semantic_table(("Requirement", "Points possible", "Yes", "No", "Points earned"), rows)
        )
    if page_number == 164:
        rows = (
            ("Detailed storyboard showing the story, programming elements, and action", "", "", ""),
            ("At least three scenes", "", "", ""),
            ("At least three different sprites", "", "", ""),
            ("At least eight say or think boxes", "", "", ""),
            ("Animated character movement", "", "", ""),
            ("Broadcasts change scenes", "", "", ""),
            ("Characters take turns speaking", "", "", ""),
            ("At least one conversation between characters", "", "", ""),
            ("A title scene with the presenter’s name", "", "", ""),
            ("Story initializes itself", "", "", ""),
            ("The entire story plays after one click", "", "", ""),
            ("Creativity", "", "", ""),
            ("Additional feedback", "", "", ""),
        )
        return (
            "<h2>Peer Review Sheet</h2>"
            "<p>Reviewer names: ________________________________________________</p>"
            + semantic_table(("Requirement", "Yes", "No", "Notes"), rows)
        )
    if page_number == 185:
        rows = (
            ("Plan",),
            ("The plan", "10", "", "", ""),
            ("Storyboard detailing the project choice", "5", "", "", ""),
            ("Peer review for the storyboard", "5", "", "", ""),
            ("Outline of Scratch blocks used to execute the project", "5", "", "", ""),
            ("Record of challenges encountered while executing the project", "5", "", "", ""),
            ("Content",),
            ("Three or more scenes", "10", "", "", ""),
            ("One or more topics discussed", "5", "", "", ""),
            ("Information cited", "5", "", "", ""),
            ("Statistics support the conclusions", "5", "", "", ""),
            ("A personal comment or recording", "5", "", "", ""),
            ("A personal picture", "5", "", "", ""),
            ("A peer observation from the class", "5", "", "", ""),
            ("Program",),
            ("At least six of eight block types, emphasizing control blocks and appropriate custom blocks", "10", "", "", ""),
            ("Scenes show only the sprites intended for that scene", "10", "", "", ""),
            ("Program starts and restarts when the green flag is clicked", "10", "", "", ""),
            ("Presentation",),
            ("Show and explain each scene and the Scratch blocks used", "9", "", "", ""),
            ("Explain how each scene changes and how the program works", "9", "", "", ""),
            ("Peer grading", "12", "", "", ""),
            ("Total", "130", "", "", ""),
        )
        return (
            "<h2>Final Project Teacher Sample Rubric</h2>"
            "<p>Name: ________________________________________________</p>"
            + semantic_table(("Requirement", "Points possible", "Yes", "No", "Points earned"), rows)
        )
    if page_number == 186:
        return ""
    if page_number == 189:
        rows = (
            ("Plan",),
            ("Who reviewed the storyboard?", "", "", ""),
            ("Is the record of challenges attached?", "", "", ""),
            ("Content",),
            ("Three or more scenes", "", "", ""),
            ("One or more topics discussed", "", "", ""),
            ("Information cited", "", "", ""),
            ("Statistics support the conclusions", "", "", ""),
            ("A personal comment or recording", "", "", ""),
            ("A personal picture", "", "", ""),
            ("A peer observation from the class", "", "", ""),
            ("Program",),
            ("At least six of eight block types, emphasizing control blocks and appropriate custom blocks", "", "", ""),
            ("Scenes show only the sprites intended for that scene", "", "", ""),
            ("Program starts and restarts when the green flag is clicked", "", "", ""),
            ("Presentation",),
            ("Show and explain each scene", "", "", ""),
            ("Explain how each scene changes and how the program works", "", "", ""),
            ("Feedback", "", "", ""),
        )
        return (
            "<h2>Sample Peer/Student Review Sheet</h2>"
            "<p>Name: ________________________________________________</p>"
            + semantic_table(("Requirement", "Yes", "No", "Notes"), rows)
        )
    if page_number == 190:
        return ""
    if page_number == 200:
        rows = tuple(
            (label, "", "", "", "", "", "")
            for label in (
                "Google searches per day",
                "Google document",
                "YouTube users per day",
                "Siri or Alexa daily requests",
                "Personal email",
                "Personal social-media account",
                "Textbook",
                "Airport website",
                "GPS app",
            )
        )
        return (
            "<h2>Big Data Search Activity</h2>"
            "<p>Complete the chart to decide whether each example is big data.</p>"
            + semantic_table(
                (
                    "Data",
                    "Variety\nFormat: text, images, video",
                    "Volume\nEnormous size or number of users",
                    "Velocity\nGenerated rapidly?",
                    "Veracity\nAccurate?",
                    "Value\nPotentially useful?",
                    "Big data?",
                ),
                rows,
            )
        )
    if page_number == 208:
        rows = (
            ("Type “USA” in the search bar, then select “View Profile” on the left.", "", ""),
            ("Education: search for “Education,” then select “Education Attainment.”", "", ""),
            ("Population: type “USA” in the search bar, then select “View Profile” on the left.", "", ""),
        )
        return (
            "<h2>US Census Scavenger Hunt Notes</h2>"
            '<p>Use <a href="https://data.census.gov/">data.census.gov</a>.</p>'
            + semantic_table(("Search step", "What does the data show?", "Data type and tool"), rows)
        )
    if page_number == 241:
        rows = (
            ("Project",),
            ("Title includes group members’ names", "5", "", ""),
            ("Clear purpose statements explain how the data supports the story", "10", "", ""),
            ("Two or more descriptive plots", "10", "", ""),
            ("Other types of visuals", "10", "", ""),
            ("Explanation of why each visual was chosen", "10", "", ""),
            ("Explanation of how the data can make a difference", "10", "", ""),
            ("Outside data supports the story", "10", "", ""),
            ("Presentation",),
            ("Number of items in each data set and an explanation of the story’s validity", "10", "", ""),
            ("Explanation of what was learned about analysis techniques", "10", "", ""),
            ("Appropriate features for the chosen medium", "15", "", ""),
            ("Total", "100", "", ""),
        )
        return "<h2>Final Project Sample Rubric</h2>" + semantic_table(
            ("Requirement", "Points possible", "Yes/No", "Points earned"), rows
        )
    return None


def render_page(
    reader: PdfReader,
    page_number: int,
    *,
    skip_first_heading: bool = False,
    scope_mode: bool = False,
    start_in_outline: bool = False,
) -> tuple[str, str, list[str]]:
    lines = clean_page_lines(reader, page_number)
    raw_text = "\n".join(lines)
    first_index = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first_index is None:
        return "", raw_text, page_uris(reader, page_number)

    if skip_first_heading:
        lines.pop(first_index)
        while lines and not lines[0]:
            lines.pop(0)
        first_index = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first_index is None:
        return "", raw_text, page_uris(reader, page_number)

    special = render_special_page(page_number)
    if special is not None:
        return special, raw_text, page_uris(reader, page_number)

    output: list[str] = []
    paragraph: list[str] = []
    list_items: list[tuple[str, int, str]] = []
    outline_lines: list[str] = []
    in_outline = start_in_outline
    prior_blank = True

    def flush_paragraph() -> None:
        nonlocal paragraph
        text = normalize_text(paragraph)
        if text:
            output.append(f"<p>{inline_html(text)}</p>")
        paragraph = []

    def flush_list_items() -> None:
        nonlocal list_items
        if list_items:
            output.append(render_list(list_items))
        list_items = []

    def flush_outline() -> None:
        nonlocal outline_lines
        rendered = render_outline_table(outline_lines)
        if rendered:
            output.append(rendered)
        outline_lines = []

    for index, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        if not stripped:
            if in_outline:
                outline_lines.append("")
            else:
                flush_paragraph()
                flush_list_items()
            prior_blank = True
            continue

        if stripped == "Teacher Reflection Notes":
            if in_outline:
                flush_outline()
                in_outline = False
            flush_paragraph()
            flush_list_items()
            prior_blank = True
            continue

        heading = split_labeled_heading(stripped)
        standalone = stripped in STANDALONE_HEADINGS
        if in_outline and (heading or standalone) and not stripped.lower().startswith("outline of the lesson"):
            flush_outline()
            in_outline = False

        if heading:
            flush_paragraph()
            flush_list_items()
            label, remainder = heading
            level = 4 if scope_mode and label.lower() in {"topic description", "objectives"} else 2
            output.append(f"<h{level}>{html.escape(label)}</h{level}>")
            if label == "Outline of the lesson":
                in_outline = True
                if remainder:
                    outline_lines.append(remainder)
            elif remainder:
                paragraph.append(remainder)
            prior_blank = False
            continue

        if in_outline:
            outline_lines.append(raw_line.rstrip())
            prior_blank = False
            continue

        if scope_mode and re.match(r"^Unit\s+\d+:", stripped):
            flush_paragraph()
            flush_list_items()
            output.append(f"<h3>{html.escape(stripped)}</h3>")
            prior_blank = False
            continue
        if scope_mode and stripped == "Topics to be addressed:":
            flush_paragraph()
            flush_list_items()
            output.append(f"<h4>{html.escape(stripped.rstrip(':'))}</h4>")
            prior_blank = False
            continue
        if scope_mode and stripped == "The student will be able to:":
            flush_paragraph()
            flush_list_items()
            output.append(f"<p>{html.escape(stripped)}</p>")
            prior_blank = False
            continue

        day = is_day_heading(stripped)
        if day:
            flush_paragraph()
            flush_list_items()
            label, remainder = day
            output.append(f"<h3>{html.escape(label)}</h3>")
            if remainder:
                paragraph.append(remainder)
            prior_blank = False
            continue

        if standalone:
            flush_paragraph()
            flush_list_items()
            label = stripped.rstrip(":")
            level = 4 if scope_mode and label == "Topics to be addressed" else 2
            output.append(f"<h{level}>{html.escape(label)}</h{level}>")
            prior_blank = False
            continue

        is_first_content = index == first_index
        if is_first_content and page_number in RESOURCE_PAGE_TITLES:
            flush_paragraph()
            flush_list_items()
            output.append(f"<h2>{html.escape(RESOURCE_PAGE_TITLES[page_number])}</h2>")
            prior_blank = False
            continue

        bullet = bullet_info(raw_line)
        if bullet:
            flush_paragraph()
            kind, indent, content = bullet
            list_items.append((kind, indent, content))
            prior_blank = False
            continue

        if list_items and not prior_blank:
            kind, indent, content = list_items[-1]
            list_items[-1] = (kind, indent, normalize_text((content, stripped)))
        else:
            flush_list_items()
            paragraph.append(stripped)
        prior_blank = False

    if in_outline:
        flush_outline()
    flush_paragraph()
    flush_list_items()
    return "\n".join(output), raw_text, page_uris(reader, page_number)


def outline_state_after(lines: list[str], initial_state: bool) -> bool:
    active = initial_state
    for raw_line in lines:
        stripped = raw_line.strip()
        heading = split_labeled_heading(stripped)
        if heading and heading[0] == "Outline of the lesson":
            active = True
        elif heading and heading[0] in {
            "Student activities",
            "Teaching and learning strategies",
            "Resources",
            "Supplemental resources",
        }:
            active = False
        elif stripped == "Teacher Reflection Notes":
            active = False
    return active


def extract_images(reader: PdfReader) -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    by_page: dict[int, list[ImageSpec]] = {}
    for spec in IMAGE_SPECS:
        by_page.setdefault(spec.page, []).append(spec)
    for page_number, specs in by_page.items():
        embedded = [image for image in reader.pages[page_number - 1].images if image.image.size[1] > 20]
        for spec in specs:
            image = embedded[spec.filtered_index]
            (IMAGES / spec.filename).write_bytes(image.data)


def figures_for_page(destination: Path, page_number: int) -> str:
    figures: list[str] = []
    for spec in IMAGE_SPECS:
        if spec.page != page_number:
            continue
        source = IMAGES / spec.filename
        href = relative_href(destination, source)
        figures.append(
            "\n".join(
                (
                    "<figure>",
                    f'  <img src="{html.escape(href, quote=True)}" alt="{html.escape(spec.alt, quote=True)}">',
                    f"  <figcaption>{html.escape(spec.caption)}</figcaption>",
                    "</figure>",
                )
            )
        )
    return "\n".join(figures)


def first_content_starts_lowercase(lines: list[str]) -> bool:
    first = next((line.strip() for line in lines if line.strip()), "")
    return bool(first and first[0].islower())


def append_paragraph_continuation(existing_html: str, continuation_html: str) -> str | None:
    last_paragraph = existing_html.rfind("<p>")
    last_item = existing_html.rfind("<li>")
    opening = max(last_paragraph, last_item)
    if opening < 0:
        return None
    closing_tag = "</p>" if opening == last_paragraph else "</li>"
    closing = existing_html.find(closing_tag, opening)
    if closing < 0:
        return None
    return existing_html[:closing].rstrip() + " " + continuation_html.lstrip() + existing_html[closing:]


def render_pages(
    reader: PdfReader,
    destination: Path,
    start_page: int,
    end_page: int,
    *,
    skip_first_heading: bool = False,
    scope_mode: bool = False,
) -> str:
    content: list[str] = []
    uris: list[str] = []
    outline_carry = False
    previous_text_index: int | None = None
    for page_number in range(start_page, end_page + 1):
        clean_lines = clean_page_lines(reader, page_number)
        page_html, _raw_text, page_links = render_page(
            reader,
            page_number,
            skip_first_heading=skip_first_heading and page_number == start_page,
            scope_mode=scope_mode,
            start_in_outline=outline_carry,
        )
        outline_carry = outline_state_after(clean_lines, outline_carry)
        if (
            page_html
            and previous_text_index is not None
            and first_content_starts_lowercase(clean_lines)
        ):
            first_paragraph = re.match(r"\s*<p>(.*?)</p>\s*", page_html, flags=re.DOTALL)
            if first_paragraph:
                merged = append_paragraph_continuation(content[previous_text_index], first_paragraph.group(1))
                if merged is not None:
                    content[previous_text_index] = merged
                    page_html = page_html[first_paragraph.end() :]
        if page_html:
            content.append(page_html)
            previous_text_index = len(content) - 1
        figures = figures_for_page(destination, page_number)
        if figures:
            content.append(figures)
        for uri in page_links:
            if uri not in uris:
                uris.append(uri)

    existing_hrefs = {
        html.unescape(value)
        for value in re.findall(r'href="([^"]+)"', "\n".join(content))
    }
    additional_links = [uri for uri in uris if uri not in existing_hrefs]
    if additional_links:
        items = "\n".join(
            f'<li><a href="{html.escape(uri, quote=True)}">{html.escape(linked_resource_label(uri))}</a></li>'
            for uri in additional_links
        )
        content.append(f"<section>\n<h2>Linked resources</h2>\n<ul>\n{items}\n</ul>\n</section>")
    return "\n".join(content)


def breadcrumb_html(destination: Path, crumbs: list[tuple[str, Path | None]]) -> str:
    parts: list[str] = []
    for label, target in crumbs:
        if target is None:
            parts.append(html.escape(label))
        else:
            href = relative_href(destination, target)
            parts.append(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>')
    return " / ".join(parts)


def page_shell(
    destination: Path,
    title: str,
    body: str,
    crumbs: list[tuple[str, Path | None]],
    *,
    description: str = "",
    sequence_links: tuple[tuple[str, Path] | None, tuple[str, Path] | None] | None = None,
) -> str:
    stylesheet = relative_href(destination, ASSETS / "style.css")
    description_tag = (
        f'\n<meta name="description" content="{html.escape(description, quote=True)}">' if description else ""
    )
    sequence = ""
    if sequence_links:
        previous, following = sequence_links
        links: list[str] = []
        if previous:
            links.append(
                f'<a rel="prev" href="{html.escape(relative_href(destination, previous[1]), quote=True)}">← {html.escape(previous[0])}</a>'
            )
        if following:
            links.append(
                f'<a rel="next" href="{html.escape(relative_href(destination, following[1]), quote=True)}">{html.escape(following[0])} →</a>'
            )
        sequence = f'\n<nav aria-label="Previous and next">\n<p>{" · ".join(links)}</p>\n</nav>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{description_tag}
<title>{html.escape(title)} · Exploring Computer Science</title>
<link rel="stylesheet" href="{html.escape(stylesheet, quote=True)}">
</head>
<body>
<header>
<nav aria-label="Breadcrumb">
<p>{breadcrumb_html(destination, crumbs)}</p>
</nav>
</header>
<main>
{body}
</main>{sequence}
</body>
</html>
"""


def write_page(
    destination: Path,
    title: str,
    body: str,
    crumbs: list[tuple[str, Path | None]],
    *,
    description: str = "",
    sequence_links: tuple[tuple[str, Path] | None, tuple[str, Path] | None] | None = None,
) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        page_shell(destination, title, body, crumbs, description=description, sequence_links=sequence_links),
        encoding="utf-8",
        newline="\n",
    )


def unit_directory(unit: Unit) -> Path:
    return OUTPUT / "units" / unit.dirname


def lesson_path(unit: Unit, item: Lesson) -> Path:
    return unit_directory(unit) / "lessons" / item.filename


def project_path(unit: Unit) -> Path:
    assert unit.project
    return unit_directory(unit) / unit.project.filename


def unit_sequence(unit: Unit) -> list[tuple[str, Path]]:
    sequence: list[tuple[str, Path]] = [(f"Unit {unit.number} overview", unit_directory(unit) / "index.html")]
    for item in unit.lessons:
        sequence.append((f"Lesson {item.number}: {item.title}", lesson_path(unit, item)))
        if unit.number == 3 and item.number == 13 and unit.project:
            sequence.append((unit.project.title, project_path(unit)))
    if unit.project and unit.number != 3:
        sequence.append((unit.project.title, project_path(unit)))
    return sequence


def sequence_neighbors(sequence: list[tuple[str, Path]], destination: Path):
    index = next(i for i, (_, path) in enumerate(sequence) if path == destination)
    previous = sequence[index - 1] if index > 0 else None
    following = sequence[index + 1] if index + 1 < len(sequence) else None
    return previous, following


def lesson_table(destination: Path, unit: Unit) -> str:
    rows: list[str] = []
    for item in unit.lessons:
        href = relative_href(destination, lesson_path(unit, item))
        rows.append(
            "<tr>"
            f'<th scope="row"><a href="{html.escape(href, quote=True)}">{item.number}. {html.escape(item.title)}</a></th>'
            f"<td>{html.escape(item.days)}</td>"
            f"<td>{html.escape(item.summary)}</td>"
            "</tr>"
        )
    if not rows:
        return "<p>No instructional lessons are included in this edition.</p>"
    return (
        "<table>\n"
        "<thead><tr><th scope=\"col\">Lesson</th><th scope=\"col\">Days</th><th scope=\"col\">Focus</th></tr></thead>\n"
        f"<tbody>\n{''.join(rows)}\n</tbody>\n"
        "</table>"
    )


def build_course_pages(reader: PdfReader) -> None:
    course_dir = OUTPUT / "course"
    course_index = course_dir / "index.html"
    overview = course_dir / "course-overview.html"
    philosophy = course_dir / "instructional-philosophy.html"
    themes = course_dir / "themes-practices-and-literacies.html"
    scope = course_dir / "scope-and-sequence.html"

    body = f"""<h1>Course materials</h1>
<p>Course-wide context, teaching guidance, recurring practices, and the unit sequence.</p>
<ul>
<li><a href="{relative_href(course_index, overview)}">Course overview</a></li>
<li><a href="{relative_href(course_index, philosophy)}">Instructional philosophy</a></li>
<li><a href="{relative_href(course_index, themes)}">Themes, practices, and literacies</a></li>
<li><a href="{relative_href(course_index, scope)}">Scope and sequence</a></li>
</ul>"""
    write_page(
        course_index,
        "Course materials",
        body,
        [("Home", OUTPUT / "index.html"), ("Course materials", None)],
        description="Course-wide materials for Exploring Computer Science.",
    )

    course_specs = (
        (overview, "Course Overview", 5, 7, "Historical context, standards, prerequisites, hardware, and software."),
        (philosophy, "Instructional Philosophy", 8, 12, "Curricular approach, concrete strategies, assessment, and adoption guidance."),
        (themes, "Themes, Practices, and Literacies", 13, 13, "Recurring themes, computational practices, and critical computational literacies."),
    )
    for destination, title, start, end, description in course_specs:
        extracted = render_pages(reader, destination, start, end, skip_first_heading=True)
        body = f"<h1>{html.escape(title)}</h1>\n{extracted}"
        write_page(
            destination,
            title,
            body,
            [("Home", OUTPUT / "index.html"), ("Course materials", course_index), (title, None)],
            description=description,
        )

    unit_links: list[str] = []
    for unit in UNITS:
        unit_href = relative_href(scope, unit_directory(unit) / "index.html")
        entry_parts: list[str] = []
        for item in unit.lessons:
            entry_parts.append(
                f'<li><a href="{html.escape(relative_href(scope, lesson_path(unit, item)), quote=True)}">'
                f"{item.number}. {html.escape(item.title)}</a> — days {html.escape(item.days)}</li>"
            )
            if unit.number == 3 and item.number == 13 and unit.project:
                entry_parts.append(
                    f'<li><a href="{html.escape(relative_href(scope, project_path(unit)), quote=True)}">'
                    f"{html.escape(unit.project.title)} final project</a></li>"
                )
        if unit.project and unit.number != 3:
            entry_parts.append(
                f'<li><a href="{html.escape(relative_href(scope, project_path(unit)), quote=True)}">'
                f"{html.escape(unit.project.title)} final project</a></li>"
            )
        entries = "\n".join(entry_parts)
        unit_links.append(
            f'<section><h2><a href="{html.escape(unit_href, quote=True)}">'
            f"Unit {unit.number}: {html.escape(unit.title)}</a></h2>"
            + (f"<ul>\n{entries}\n</ul>" if entries else "<p>No lessons are included in this edition.</p>")
            + "</section>"
        )
    descriptions = render_pages(reader, scope, 20, 24, skip_first_heading=True, scope_mode=True)
    body = (
        "<h1>Scope and Sequence</h1>\n"
        "<p>The directory below follows the course order and uses the same two-digit numbering for every unit and lesson.</p>\n"
        + "\n".join(unit_links)
        + "\n<section><h2>Unit descriptions and objectives</h2>\n"
        + descriptions
        + "\n</section>"
    )
    write_page(
        scope,
        "Scope and Sequence",
        body,
        [("Home", OUTPUT / "index.html"), ("Course materials", course_index), ("Scope and sequence", None)],
        description="Unit order, lesson directory, topic descriptions, and objectives.",
    )


def build_unit_pages(reader: PdfReader) -> None:
    for unit in UNITS:
        directory = unit_directory(unit)
        index = directory / "index.html"
        sequence = unit_sequence(unit)

        if unit.intro_pages:
            introduction = render_pages(
                reader,
                index,
                unit.intro_pages[0],
                unit.intro_pages[1],
                skip_first_heading=True,
            )
        else:
            introduction = (
                "<p>This edition does not include the robotics lessons. It directs teachers to "
                "Unit 6 of Exploring Computer Science version 9.0 for the 2024–25 academic year.</p>"
            )
        duration = f"<p><strong>Suggested duration:</strong> {unit.weeks} weeks</p>" if unit.weeks else ""
        project_link = ""
        if unit.project:
            project_link = (
                f'<p><strong>Final project:</strong> <a href="{html.escape(relative_href(index, project_path(unit)), quote=True)}">'
                f"{html.escape(unit.project.title)}</a></p>"
            )
        body = (
            f"<h1>Unit {unit.number}: {html.escape(unit.title)}</h1>\n"
            f"{duration}\n{introduction}\n"
            "<section>\n<h2>Lessons</h2>\n"
            f"{lesson_table(index, unit)}\n{project_link}\n"
            "</section>"
        )
        write_page(
            index,
            f"Unit {unit.number}: {unit.title}",
            body,
            [("Home", OUTPUT / "index.html"), (f"Unit {unit.number}: {unit.title}", None)],
            description=f"Overview and lessons for Unit {unit.number}, {unit.title}.",
            sequence_links=sequence_neighbors(sequence, index) if len(sequence) > 1 else None,
        )

        for item in unit.lessons:
            destination = lesson_path(unit, item)
            extracted = render_pages(
                reader,
                destination,
                item.start_page,
                item.end_page,
                skip_first_heading=True,
            )
            body = (
                f"<article>\n<h1>Lesson {item.number}: {html.escape(item.title)}</h1>\n"
                f"<p><strong>Instructional days:</strong> {html.escape(item.days)}</p>\n"
                f"{extracted}\n</article>"
            )
            write_page(
                destination,
                f"Lesson {item.number}: {item.title}",
                body,
                [
                    ("Home", OUTPUT / "index.html"),
                    (f"Unit {unit.number}: {unit.title}", index),
                    (f"Lesson {item.number}", None),
                ],
                description=item.summary,
                sequence_links=sequence_neighbors(sequence, destination),
            )

        if unit.project:
            destination = project_path(unit)
            extracted = render_pages(
                reader,
                destination,
                unit.project.start_page,
                unit.project.end_page,
                skip_first_heading=True,
            )
            body = f"<article>\n<h1>Final Project: {html.escape(unit.project.title)}</h1>\n{extracted}\n</article>"
            write_page(
                destination,
                f"Final Project: {unit.project.title}",
                body,
                [
                    ("Home", OUTPUT / "index.html"),
                    (f"Unit {unit.number}: {unit.title}", index),
                    ("Final project", None),
                ],
                description=f"Final project materials for Unit {unit.number}, {unit.title}.",
                sequence_links=sequence_neighbors(sequence, destination),
            )


def build_root_index() -> None:
    destination = OUTPUT / "index.html"
    course_index = OUTPUT / "course" / "index.html"
    sections: list[str] = []
    for unit in UNITS:
        unit_index = unit_directory(unit) / "index.html"
        entry_parts: list[str] = []
        for item in unit.lessons:
            entry_parts.append(
                f'<li><a href="{html.escape(relative_href(destination, lesson_path(unit, item)), quote=True)}">'
                f"{item.number}. {html.escape(item.title)}</a> <small>(days {html.escape(item.days)})</small></li>"
            )
            if unit.number == 3 and item.number == 13 and unit.project:
                entry_parts.append(
                    f'<li><a href="{html.escape(relative_href(destination, project_path(unit)), quote=True)}">'
                    f"Final project: {html.escape(unit.project.title)}</a></li>"
                )
        if unit.project and unit.number != 3:
            entry_parts.append(
                f'<li><a href="{html.escape(relative_href(destination, project_path(unit)), quote=True)}">'
                f"Final project: {html.escape(unit.project.title)}</a></li>"
            )
        list_html = f"<ul>\n{''.join(entry_parts)}\n</ul>" if entry_parts else "<p>No lesson text is included in version 10.0.</p>"
        sections.append(
            f'<section>\n<h2><a href="{html.escape(relative_href(destination, unit_index), quote=True)}">'
            f"Unit {unit.number}: {html.escape(unit.title)}</a></h2>\n{list_html}\n</section>"
        )

    body = f"""<h1>Exploring Computer Science</h1>
<p>A plain-HTML edition of the version 10.0 high-school curriculum, organized by course material, unit, lesson, and final project.</p>
<h2>Course materials</h2>
<ul>
<li><a href="{relative_href(destination, course_index)}">Course materials index</a></li>
<li><a href="{relative_href(destination, OUTPUT / 'course' / 'scope-and-sequence.html')}">Complete scope and sequence</a></li>
</ul>
{"".join(sections)}
<section>
<h2>Source and use</h2>
<p>Source: <cite>Exploring Computer Science</cite>, version 10.0, Joanna Goode and Gail Chapman, University of Oregon, 2024.</p>
<p>The source identifies the PDF as a teacher copy for individual classroom use and restricts redistribution without written permission.</p>
</section>"""
    write_page(
        destination,
        "Curriculum Index",
        body,
        [("Curriculum index", None)],
        description="Searchable HTML directory for the Exploring Computer Science version 10.0 curriculum.",
    )


def write_stylesheet() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "style.css").write_text(
        """/* A readable measure and line spacing are the only global typography changes. */
body {
  max-width: 76ch;
  margin: 2rem auto;
  padding: 0 1rem;
  line-height: 1.5;
}

/* Borders and padding keep curriculum tables legible without decorative styling. */
table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  border: 1px solid currentColor;
  padding: 0.35rem;
  text-align: left;
  vertical-align: top;
}

/* Source visuals must fit the reading column on narrow screens. */
img {
  max-width: 100%;
  height: auto;
}

/* Align essential figures with the surrounding text. */
figure {
  margin-left: 0;
  margin-right: 0;
}

""",
        encoding="utf-8",
        newline="\n",
    )


def main() -> None:
    if not SOURCE_PDF.exists():
        raise SystemExit(f"Source PDF not found: {SOURCE_PDF}")
    reader = PdfReader(SOURCE_PDF)
    if len(reader.pages) != 243:
        raise SystemExit(f"Expected 243 PDF pages, found {len(reader.pages)}")
    write_stylesheet()
    extract_images(reader)
    build_course_pages(reader)
    build_unit_pages(reader)
    build_root_index()
    html_count = len(list(OUTPUT.rglob("*.html")))
    print(f"Built {html_count} HTML files in {OUTPUT}")


if __name__ == "__main__":
    main()
