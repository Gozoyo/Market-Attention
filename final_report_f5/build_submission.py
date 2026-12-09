"""Build the submission using the 24-page sector study as the Word template.

Requires python-docx, pypdf and LibreOffice (soffice). The original document
supplies the existing exhibits, styles, bookmarks, contents field and page setup.
"""
from collections import defaultdict, deque
from copy import deepcopy
from itertools import groupby
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, RGBColor
from docx.table import Table
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "final_report_f3"
SECTION_START = "## Executive summary"
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+`|https?://\S+)")


def blocks(markdown):
    for is_table, lines in groupby(markdown.splitlines(), lambda s: s.startswith("|")):
        if is_table:
            yield "\n".join(lines)
        else:
            yield from (line for line in lines if line.strip())


def write_inline(p, value):
    for token in INLINE.split(value):
        if token.startswith("https://") or token.startswith("http://"):
            link = OxmlElement("w:hyperlink")
            link.set(qn("r:id"), p.part.relate_to(token, RT.HYPERLINK, is_external=True))
            run = p.add_run(token)
            run.underline = True
            run.font.color.rgb = RGBColor.from_string("225C7C")
            link.append(run._r)
            p._p.append(link)
        elif token.startswith("**") and token.endswith("**"):
            p.add_run(token[2:-2]).bold = True
        elif token.startswith("*") and token.endswith("*"):
            p.add_run(token[1:-1]).italic = True
        elif token:
            p.add_run(token.strip("`") if token.startswith("`") else token)


def set_text(element, text):
    nodes = element.xpath(".//w:t")
    nodes[0].text = text
    for node in nodes[1:]:
        node.text = ""


def table_data(block):
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in block.splitlines() if not re.fullmatch(r"[|:\s-]+", line)]


def table_id(caption):
    match = re.match(r"\*\*Table (\d+[a-z]?)\.", caption)
    return match[1] if match else caption


def revise_table(doc, prototype, original, revised, widths=None):
    table = Table(deepcopy(prototype), doc._body)
    old = table_data(original)
    rows = [r._tr for r in table.rows]
    originals = dict(zip(map(tuple, old), rows, strict=True))
    for row in rows:
        table._tbl.remove(row)
    cells = table_data(revised)
    for i, values in enumerate(cells):
        if len(values) != len(table.columns):
            raise ValueError(f"Wrong number of cells: {values}")
        stored = originals.get(tuple(values))
        row = deepcopy(stored if stored is not None else rows[min(i, len(rows) - 1)])
        table._tbl.append(row)
        if stored is None:
            for cell, value in zip(table.rows[-1].cells, values, strict=True):
                p = cell.paragraphs[0]
                prior_style = deepcopy(p.runs[0]._r.rPr) if p.runs else None
                p.clear()
                run = p.add_run(value)
                if prior_style is not None:
                    run._r.insert(0, prior_style)
                if widths:
                    run.bold = i == 0
        for cell in table.rows[-1].cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = i in (0, len(cells) - 2)
    if widths:
        for j, width in enumerate(widths):
            table.columns[j].width = Inches(width)
            for cell in table.columns[j].cells:
                cell.width = Inches(width)
    return table._tbl


def build_word():
    doc = Document(BASE / "paper.docx")
    original = list(blocks((BASE / "paper.md").read_text(encoding="utf-8")))
    revised = list(blocks((HERE / "submission.md").read_text(encoding="utf-8")))
    body = doc.element.body
    first = next(p._p for p in doc.paragraphs
                 if p.style.name == "Heading 1" and p.text == SECTION_START[3:])
    old_content = list(body)[list(body).index(first):-1]
    lookup = defaultdict(deque)
    template_tables = {}
    headings = []
    caption = ""
    for src, elem in zip(original[original.index(SECTION_START):], old_content, strict=True):
        lookup[src].append(elem)
        if src.startswith("|"):
            template_tables[table_id(caption)] = (elem, src)
        if src.startswith("#"):
            headings.append(elem)
        caption = src
        body.remove(elem)

    # The cover and the linked contents occupy the part of the original document
    # before the executive summary. Only their text and cached page numbers change.
    cover = revised[:revised.index(SECTION_START)]
    for p, src in zip(doc.paragraphs[:len(cover)], cover, strict=True):
        set_text(p._p, src.lstrip("# ").strip("*"))
    contents = [p for p in doc.paragraphs if p._p.xpath(".//w:hyperlink[@w:anchor]")]
    revised_headings = [s.split(" ", 1)[1] for s in revised[revised.index(SECTION_START):] if s.startswith("#")]
    for p, name in zip(contents, revised_headings, strict=True):
        set_text(p._p.xpath(".//w:hyperlink")[0], name)

    heading_iter = iter(headings)
    table_layout = {"13a": ("8", [0.65, 2.58, 0.87, 0.87, 1.20]),
                    "15a": ("8", [1.52, 2.11, 0.97, 0.62, 0.95])}
    in_refs = False
    for src in revised[revised.index(SECTION_START):]:
        if src.startswith("#"):
            name = src.split(" ", 1)[1]
            elem = deepcopy(next(heading_iter))
            set_text(elem, name)
            in_refs = name == "References"
        elif lookup[src]:
            elem = deepcopy(lookup[src][0])
            if len(lookup[src]) > 1:
                lookup[src].popleft()
        elif src.startswith("|"):
            key = table_id(caption)
            prototype, widths = table_layout.get(key, (key, None))
            elem = revise_table(doc, *template_tables[prototype], src, widths)
        elif src.startswith("!["):
            fig = re.fullmatch(r"!\[.*\]\(([^)]+)\)", src)[1]
            old_link = f"](figures/{Path(fig).name})"
            saved = next((seq[0] for key, seq in lookup.items()
                          if seq and key.startswith("![") and key.endswith(old_link)
                          and (HERE / fig).resolve().parent == BASE / "figures"), None)
            if saved is not None:
                elem = deepcopy(saved)
            else:
                p = doc.add_paragraph(style="Captioned Figure")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(str(HERE / fig), width=Inches(6.10))
                elem = p._p
        else:
            if src.startswith("**Table "):
                style = "Table Caption"
            elif src.startswith("**Figure "):
                style = "Image Caption"
            elif src.startswith("*Source:"):
                style = "Table Note"
            else:
                style = "Body Text"
            p = doc.add_paragraph(style=style)
            p.paragraph_format.keep_together = False
            p.paragraph_format.keep_with_next = style == "Table Caption"
            if in_refs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            plain = src.removeprefix("- ").removeprefix("> ")
            write_inline(p, plain[1:-1] if style == "Table Note" else plain)
            elem = p._p
        body.insert_element_before(elem, "w:sectPr")
        caption = src
    # Cross-references inherited from the original point to named exhibit captions.
    next_id = 1 + max(int(i) for i in body.xpath(".//w:bookmarkStart/@w:id"))
    for p in doc.paragraphs:
        if p.style.name not in {"Table Caption", "Image Caption"}:
            continue
        match = re.match(r"(Table|Figure) (\d+[a-z]?)\.", p.text)
        if match and not p._p.xpath("./w:bookmarkStart"):
            start = OxmlElement("w:bookmarkStart")
            start.set(qn("w:id"), str(next_id))
            start.set(qn("w:name"), "".join(match.groups()))
            p._p.insert_element_before(start, "w:r")
            end = OxmlElement("w:bookmarkEnd")
            end.set(qn("w:id"), str(next_id))
            p._p.append(end)
            next_id += 1
    for index, drawing in enumerate(body.xpath(".//wp:docPr"), 1):
        drawing.set("id", str(index))
    embedded_images = set(body.xpath(".//a:blip/@r:embed"))
    for rid, rel in list(doc.part.rels.items()):
        if rel.reltype == RT.IMAGE and rid not in embedded_images:
            doc.part.drop_rel(rid)
    doc.core_properties.title = cover[0].removeprefix("# ") + " — F5"
    return doc, contents


def outline_pages(reader, items):
    pages = {}
    for item in items:
        if isinstance(item, list):
            pages.update(outline_pages(reader, item))
        else:
            pages[item.title] = reader.get_destination_page_number(item) + 1
    return pages


def main():
    doc, contents = build_word()
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        word = dest / "submission.docx"
        pdf = word.with_suffix(".pdf")
        for _ in range(4):
            doc.save(word)
            subprocess.run(["soffice", "-env:UserInstallation=" + (dest / "lo").as_uri(),
                            "--headless", "--convert-to", "pdf", "--outdir", str(dest), str(word)], check=True)
            reader = PdfReader(pdf)
            pages = outline_pages(reader, reader.outline)
            changed = False
            for p in contents:
                heading, cached = p.text.rsplit("\t", 1)
                actual = str(pages[heading])
                if actual != cached:
                    p._p.xpath("./w:r/w:t")[-1].text = actual
                    changed = True
            if not changed:
                for artifact in (word, pdf):
                    shutil.copyfile(artifact, HERE / artifact.name)
                return
        raise RuntimeError("The rendered table of contents did not converge")


if __name__ == "__main__":
    main()
