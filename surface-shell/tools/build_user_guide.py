"""Build SurfaceShell_User_Guide.pdf (ReportLab), in the style of the Support-Fins FS user guide.

Run:  python3 surface-shell/tools/build_user_guide.py
"""
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Path as GPath, PolyLine, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (CondPageBreak, Flowable, KeepTogether, ListFlowable, ListItem, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = Path(__file__).resolve().parent.parent / "SurfaceShell_User_Guide.pdf"
NAME = "Surface Shell FS"
FOOTER = f"{NAME} — User Guide — Southeast Expedition Medical, LLC — 2026"

BLUE = colors.HexColor("#2e6c9e")
DARK = colors.HexColor("#1f4e79")
ALT = colors.HexColor("#edf2f7")
GRID = colors.HexColor("#c8d4e0")
NOTE_BG = colors.HexColor("#fdf3e3")
NOTE_FG = colors.HexColor("#a5690f")
GREY = colors.HexColor("#767676")
ICON = colors.HexColor("#4d4d4d")
TEXT = colors.HexColor("#1a1a1a")
WALL = colors.HexColor("#c8d4e0")
SURF = colors.HexColor("#e07b00")

W, H = letter
LM = RM = 0.75 * inch
CW = W - LM - RM

body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=14, textColor=TEXT,
                      alignment=TA_JUSTIFY, spaceAfter=7, leftIndent=12, rightIndent=12)
lead = ParagraphStyle("lead", parent=body, spaceAfter=4)
cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8, leading=10.5, textColor=TEXT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
cellh = ParagraphStyle("cellh", parent=cellb, textColor=colors.white, alignment=TA_CENTER)
sub = ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=BLUE,
                     spaceBefore=8, spaceAfter=3, leftIndent=12)
note = ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=8.5, leading=12, textColor=NOTE_FG)
cap = ParagraphStyle("cap", fontName="Helvetica-Oblique", fontSize=8, leading=10, textColor=GREY,
                     alignment=TA_CENTER, spaceBefore=2, spaceAfter=10)


# ---------------------------------------------------------------- building blocks

class SectionBar(Flowable):
    def __init__(self, text):
        super().__init__()
        self.text = text

    def wrap(self, aw, ah):
        self.width = aw
        return aw, 26

    def draw(self):
        c = self.canv
        c.setFillColor(BLUE)
        c.rect(0, 0, self.width, 26, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(9, 8.5, self.text)


def section(text):
    return [CondPageBreak(1.6 * inch), Spacer(1, 6), SectionBar(text), Spacer(1, 8)]


def p(text, style=body):
    return Paragraph(text, style)


def bullets(items):
    item = ParagraphStyle("item", parent=lead, leftIndent=40, bulletIndent=28, bulletFontName="Helvetica")
    return [Paragraph(t, item, bulletText="\u2022") for t in items] + [Spacer(1, 4)]


def note_box(text):
    t = Table([[Paragraph(f"<b>Note:</b> {text}", note)]], colWidths=[CW - 20])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NOTE_BG),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return KeepTogether([Spacer(1, 4), t, Spacer(1, 10)])


def grid_table(header, rows, widths, first_bold=True):
    data = [[Paragraph(h, cellh) for h in header]]
    for r in rows:
        data.append([Paragraph(v, cellb if (i == 0 and first_bold) else cell) for i, v in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    style = [("BACKGROUND", (0, 0), (-1, 0), BLUE),
             ("GRID", (0, 0), (-1, -1), 0.6, GRID),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
             ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6)]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ALT))
    t.setStyle(TableStyle(style))
    return t


def steps_table(steps):
    data = [[Paragraph(f"<b>{i}</b>", cell), Paragraph(s, cell)] for i, s in enumerate(steps, 1)]
    t = Table(data, colWidths=[0.3 * inch, CW - 0.6 * inch], hAlign="CENTER")
    style = [("GRID", (0, 0), (-1, -1), 0.6, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
             ("LEFTPADDING", (0, 0), (-1, -1), 7)]
    for i in range(len(data)):
        if i % 2 == 1:
            style.append(("BACKGROUND", (0, i), (-1, i), ALT))
    t.setStyle(TableStyle(style))
    return t


# ---------------------------------------------------------------- figures

def cup_panel(x0, title, outer_off, inner_off):
    """One cross-section panel. Part: a block whose top face is removed. Offsets in drawing units, + = outward."""
    g = []
    bw, bh = 120.0, 95.0
    left, base = x0 + 24, 48.0
    right, top = left + bw, base + bh

    def rect_u(off):
        return left - off, right + off, base - off

    ol, orr, ob = rect_u(outer_off)
    il, ir, ib = rect_u(inner_off)
    band = GPath(fillColor=WALL, strokeColor=None)
    band.moveTo(ol, top)
    for pt in ((ol, ob), (orr, ob), (orr, top), (ir, top), (ir, ib), (il, ib), (il, top)):
        band.lineTo(*pt)
    band.closePath()
    g.append(band)
    g.append(Polygon([left, base, right, base, right, top, left, top], fillColor=None,
                     strokeColor=GREY, strokeWidth=0.8, strokeDashArray=[3, 2]))
    g.append(PolyLine([ol, top, ol, ob, orr, ob, orr, top], strokeColor=SURF, strokeWidth=2.2))
    g.append(PolyLine([il, top, il, ib, ir, ib, ir, top], strokeColor=DARK, strokeWidth=2.2))
    g.append(String(left + bw / 2, top + 6, "removed face (opening)", fontName="Helvetica", fontSize=6.5,
                    fillColor=GREY, textAnchor="middle"))
    g.append(String(left + bw / 2, 14, title, fontName="Helvetica-Bold", fontSize=7.5, fillColor=TEXT,
                    textAnchor="middle"))
    return g


def figure_locations():
    t = 16.0
    d = Drawing(CW, 180)
    panels = (("Inside the part (default)", 0, -t), ("Outside the part", t, 0), ("Symmetric", t / 2, -t / 2))
    for i, (title, o, n) in enumerate(panels):
        for s in cup_panel(4 + i * 168, title, o, n):
            d.add(s)
    ly = 172
    items = [("line", SURF, "outer surface"), ("line", DARK, "inner surface"),
             ("rect", WALL, "wall (thickness t)"), ("dash", GREY, "original part")]
    x = 30
    for kind, col, label in items:
        if kind == "rect":
            d.add(Rect(x, ly - 4, 20, 8, fillColor=col, strokeColor=None))
        else:
            d.add(Line(x, ly, x + 20, ly, strokeColor=col, strokeWidth=0.8 if kind == "dash" else 2.2,
                       strokeDashArray=[3, 2] if kind == "dash" else None))
        d.add(String(x + 25, ly - 2.5, label, fontName="Helvetica", fontSize=7, fillColor=TEXT))
        x += 120
    return d


def header_icon(c, x, y, s):
    """Draw surfaceShell-icon.svg (24 x 24 units, y down) at (x, y) = top-left, scale s."""
    def P(px, py):
        return x + px * s, y - py * s
    c.saveState()
    c.setFillColor(ICON)
    c.setFillAlpha(0.28)
    pth = c.beginPath()
    pts = [(3, 3), (3, 21), (21, 21), (21, 3), (17, 3), (17, 17), (7, 17), (7, 3)]
    pth.moveTo(*P(*pts[0]))
    for q in pts[1:]:
        pth.lineTo(*P(*q))
    pth.close()
    c.drawPath(pth, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setStrokeColor(ICON)
    c.setLineWidth(1.5 * s)
    c.setLineJoin(0)
    pth = c.beginPath()
    pth.moveTo(*P(5, 3))
    for q in [(5, 19), (19, 19), (19, 3)]:
        pth.lineTo(*P(*q))
    c.drawPath(pth, stroke=1, fill=0)
    c.restoreState()


# ---------------------------------------------------------------- page decoration

def first_page(c, doc):
    c.saveState()
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(W / 2, H - 95, NAME)
    c.setFillColor(BLUE)
    c.setFont("Helvetica", 10)
    c.drawString(LM + 2, H - 104, f"{NAME}  •  User Guide")
    header_icon(c, W - RM - 34, H - 72, 1.4)
    c.setStrokeColor(BLUE)
    c.setLineWidth(2.5)
    c.line(LM, H - 112, W - RM, H - 112)
    c.restoreState()
    footer(c, doc)


def footer(c, doc):
    c.saveState()
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    c.line(LM, 0.62 * inch, W - RM, 0.62 * inch)
    c.setFillColor(GREY)
    c.setFont("Helvetica", 7.5)
    c.drawCentredString(W / 2, 0.47 * inch, FOOTER)
    c.restoreState()


# ---------------------------------------------------------------- content

def story():
    s = []
    s.append(Spacer(1, 72))
    s.append(p("Copyright © 2026 Chris Lee, Southeast Expedition Medical, LLC. Released under the MIT License.",
               ParagraphStyle("cr", parent=body, fontSize=8.5, leading=12, alignment=0)))
    s.append(Spacer(1, 4))

    # 1 ------------------------------------------------------------------
    s += section("1  Overview")
    s.append(p(f"<b>{NAME}</b> is a custom feature for your Onshape Part Studio toolbar. It works like the standard "
               "<b>Shell</b> feature, but instead of a thin-walled solid it makes <b>zero-thickness surfaces</b> from "
               "the faces of the part you keep. Add the wall afterwards with <b>Thicken</b>."))
    s.append(p("It has two modes:"))
    s.extend(bullets([
        "<b>Original faces</b> — one surface on the part's own faces.",
        "<b>With wall thickness</b> — surfaces on the inner face, the outer face, or both faces of a wall of "
        "the thickness you enter. The wall can lie inside the part, as in a normal Shell, outside it, as with "
        "<i>Shell outward</i>, or centred on the part's faces.",
    ]))
    s.append(p("Typical uses:"))
    s.extend(bullets([
        "<b>Late thickness decisions</b> — the wall is made by Thicken, so its thickness can change without "
        "rebuilding the shell, and can be driven by a variable.",
        "<b>Surface edits before thickening</b> — split, trim, extend or patch the surface with Onshape's "
        "surface tools, then thicken once.",
        "<b>Both wall faces as references</b> — the inner and outer surfaces together, for example to place "
        "features against the inside of a housing before the wall exists.",
    ]))
    s.append(note_box("The feature needs solid parts: native Onshape parts or imported STEP, Parasolid and similar "
                      "CAD files. Surfaces, and mesh bodies from STL imports, cannot be selected."))

    # 2 ------------------------------------------------------------------
    s += section("2  Step-by-Step Workflow")
    s.append(p("Complete these steps in order:"))
    s.append(steps_table([
        "Add the feature to your toolbar once: <b>Custom features</b> (toolbar) → open the "
        f"<b>{NAME}</b> document → select <b>{NAME}</b>.",
        f"In your Part Studio, open <b>Custom features</b> → <b>{NAME}</b>. Under <b>Faces to remove and parts "
        "to shell</b>, select the faces to leave open. Select a whole part instead for a closed surface.",
        "Under <b>Surface</b>, choose <b>Original faces</b> for one surface on the part's faces, or <b>With wall "
        "thickness</b>.",
        "With wall thickness: enter the <b>Wall thickness</b>. Use the direction button beside it to put the wall "
        "inside (default) or outside the part, or turn on <b>Symmetric</b> to centre it on the part's faces. Under "
        "<b>Surfaces to create</b>, choose inner and outer, inner only or outer only.",
        "Click <b>OK</b>. The part is replaced by the surfaces. Turn on <b>Keep original part</b> to keep the "
        "solid.",
        "Make any surface edits. Then add a <b>Thicken</b> feature, select a surface, enter the thickness (or "
        "<i>#wallThickness</i>) and set the direction from Section 6.",
    ]))

    # 3 ------------------------------------------------------------------
    s += section("3  Feature Dialog Options")
    w = [1.55 * inch, CW - 1.55 * inch - 0.3 * inch]
    s.append(grid_table(["Option", "Description"], [
        ["Faces to remove and parts to shell",
         "Faces to leave open, as in Shell. Every other face of the same part becomes part of the surface. Select a "
         "whole part (with none of its faces) to make a closed surface. Several parts can be done at once."],
        ["Surface",
         "<b>Original faces</b>: one surface on the part's kept faces. <b>With wall thickness</b>: surfaces on the "
         "faces of a wall of thickness t; shows the options below. Default Original faces."],
        ["Symmetric",
         "With wall thickness only. Off by default. On: the wall is centred on the part's faces, t/2 inside and "
         "t/2 outside, and the direction button is hidden."],
        ["Wall thickness",
         "With wall thickness only. The wall thickness, t. Default 0.08 in (2 mm)."],
        ["Direction button (Wall outside the part)",
         "With wall thickness, not Symmetric. Default: the wall is inside the part, as in a normal Shell. Flipped: "
         "the wall is outside the part, as with <i>Shell outward</i>."],
        ["Surfaces to create",
         "With wall thickness only. <b>Inner and outer</b> (default), <b>Inner only</b> or <b>Outer only</b>. Inner "
         "is the wall face toward the inside of the part; outer is the face toward the outside."],
        ["Create thickness variable",
         "With wall thickness only. Off by default. Stores the wall thickness as a Part Studio variable, for use "
         "in Thicken and other features."],
        ["Variable name",
         "Shown when Create thickness variable is on. Default <i>wallThickness</i>, used as "
         "<i>#wallThickness</i>. Letters, digits and underscores, starting with a letter."],
        ["Keep original part",
         "Off by default: the solid is consumed, as by Shell. On: the solid stays. See Section 5 for how it is "
         "kept when an offset is applied."],
    ], w))

    # 4 ------------------------------------------------------------------
    s += section("4  How the Surfaces Are Built")
    s.append(p("For each selected part the feature runs these steps:"))
    s.extend(bullets([
        "<b>Kept faces.</b> All faces of the part minus the faces selected for removal. A part selected as a whole "
        "keeps every face.",
        "<b>Offset.</b> For each surface that is not on the part's own faces, the kept faces are offset to the "
        "surface's position. This is a solid offset, the same as <i>Move face → Offset</i>: neighbouring "
        "faces extend or trim so they still meet at every edge, with no gaps or overlaps. The outer surface is "
        "made first and the inner one by a second offset from there.",
        "<b>Openings stay put.</b> The removed faces are not offset. The edge of each surface at an opening stays "
        "on the opening face, where the walls of a Shell end, so the thickened wall finishes flush with the "
        "opening.",
        "<b>Extract.</b> At each position the kept faces are copied out as a surface. The solid is then deleted "
        "(or kept, Section 5).",
    ]))
    s.append(KeepTogether([
        Spacer(1, 4), figure_locations(),
        p("Figure 1. Section through a block with its top face removed, for each wall placement. Surfaces to "
          "create picks the outer surface, the inner surface, or both.", cap)]))
    s.append(grid_table(["Wall placement", "Outer surface", "Inner surface"], [
        ["Inside the part (default)", "on the part's faces (no offset)", "t inside the part's faces"],
        ["Outside the part", "t outside the part's faces", "on the part's faces (no offset)"],
        ["Symmetric", "t/2 outside the part's faces", "t/2 inside the part's faces"],
    ], [1.75 * inch, (CW - 2.05 * inch) / 2, (CW - 2.05 * inch) / 2]))
    s.append(Spacer(1, 6))
    s.append(note_box("An offset fails where it would make a face vanish, the same limit as Shell: an inner surface "
                      "further inside than the radius of an outside (convex) fillet or round, an outer surface "
                      "further outside than the radius of an inside (concave) fillet, or any offset wider than a "
                      "thin region of the part. Symmetric offsets each surface only t/2."))

    # 5 ------------------------------------------------------------------
    s += section("5  Output")
    s.append(grid_table(["Item", "Details"], [
        ["Surfaces", "One surface body per requested surface and part, made of the part's kept faces. With no "
                     "faces removed each surface is closed."],
        ["Original part", "Deleted, unless Keep original part is on."],
        ["Kept part", "When no offset is needed (Original faces, or a surface on the part's faces only), the part "
                      "itself is kept unchanged. Otherwise the part has to be offset to build the surfaces, so the "
                      "part kept is an identical copy made before the offset. The copy is a new part: later features "
                      "that referenced the original part must be re-selected, and its name and appearance may "
                      "differ."],
        ["Variable", "With Create thickness variable on: <i>#&lt;Variable name&gt;</i> = Wall thickness, available "
                     "to every feature after this one."],
    ], w))

    # 6 ------------------------------------------------------------------
    s += section("6  Thickening the Surface")
    s.append(p("Add a <b>Thicken</b> feature after the surfaces (and after any surface edits). Select one surface, "
               "set the result type (<i>New</i> for a separate part), and thicken it by the wall thickness toward "
               "the other face of the wall. Check the preview arrow and click the direction toggle if the wall "
               "grows the wrong way."))
    s.append(grid_table(["Surface thickened", "Direction", "Thickness"], [
        ["Outer surface", "Toward the inside of the original part", "t"],
        ["Inner surface", "Toward the outside of the original part", "t"],
        ["Original faces mode", "Inside for a normal shell, outside for a shell outward",
         "Your wall thickness; for a symmetric wall, t/2 each side (Thickness 1 and Thickness 2)"],
    ], [1.55 * inch, 2.5 * inch, CW - 4.05 * inch - 0.3 * inch]))
    s.append(Spacer(1, 8))
    s.append(p("With Create thickness variable on, enter <i>#wallThickness</i> as the thickness. Changing Wall "
               "thickness in this feature then moves the surfaces and resizes the thickened wall together. When "
               "both surfaces are made, thicken one and hide or delete the other, or keep it as a reference."))
    s.append(note_box("Thicken has the same limit as the offset: a wall thicker than the radius of a curved region "
                      "on the side it grows toward fails. If Thicken fails, try thickening the other surface toward "
                      "the opposite side, or use Symmetric."))

    # 7 ------------------------------------------------------------------
    s += section("7  Troubleshooting")
    s.append(p("The feature reports problems as an error on the feature. The table lists each message with its "
               "cause and what to do."))
    w3 = [1.85 * inch, 2.05 * inch, CW - 3.9 * inch - 0.3 * inch]
    s.append(grid_table(["Message", "Cause", "Remedy"], [
        ["Select faces to remove, or parts to convert to a closed surface.",
         "Faces to remove and parts to shell is empty.", "Select at least one face or part."],
        ["Every face of a part is selected for removal. Leave at least one face.",
         "No face of that part would be left for the surface. The offending faces are highlighted.",
         "Deselect at least one face of the part."],
        ["Offset error from Onshape (feature turns red in With wall thickness mode)",
         "An offset would make a face vanish: a fillet smaller than the offset, or a thin region (Section 4).",
         "Reduce Wall thickness, use Symmetric, enlarge or suppress the fillet, or use Original faces and "
         "thicken."],
        ["Error after turning on Create thickness variable",
         "The variable name is not a valid name.",
         "Use letters, digits and underscores, starting with a letter."],
        ["Wall ends up on the wrong side", "The direction button is set the other way from what was meant.",
         "Click the direction button, or flip the direction in Thicken."],
        ["Faces cannot be selected", "The face belongs to a surface or mesh body, or to a part from another "
                                     "Part Studio.", "Select faces of a solid part in this Part Studio."],
    ], w3))
    return s


def main():
    doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=LM, rightMargin=RM, topMargin=0.75 * inch,
                            bottomMargin=0.85 * inch, title=f"{NAME} - User Guide",
                            author="Chris Lee, Southeast Expedition Medical, LLC",
                            subject="Onshape custom feature: shell a part into zero-thickness surfaces for thickening")
    doc.build(story(), onFirstPage=first_page, onLaterPages=footer)
    print(OUT)


if __name__ == "__main__":
    main()
