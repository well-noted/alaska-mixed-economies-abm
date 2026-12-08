"""Build alaska-mixed-economies.nlogox from src/: code.nls, info-body.md and the widget list below.
Run from anywhere: python tools/build_model.py   (--check fails if the model is stale)

The edge files are not in the model: it reads them at run time (see the Info tab).
"""
import pathlib
import sys
from xml.sax.saxutils import escape, quoteattr

here = pathlib.Path(__file__).resolve().parents[1]
src = here / "src"
OUT = here / "alaska-mixed-economies.nlogox"


def read(name):
    return (src / name).read_text(encoding="utf-8").replace("\r\n", "\n")


def button(x, y, w, h, display, code, forever=False):
    return (
        f'    <button x="{x}" y="{y}" height="{h}" disableUntilTicks="false" '
        f'forever="{str(forever).lower()}" kind="Observer" width="{w}" display={quoteattr(display)}>'
        f"{escape(code)}</button>"
    )


def slider(x, y, var, lo, hi, default, step, w=180, display=None):
    return (
        f'    <slider x="{x}" step="{step}" y="{y}" max="{hi}" width="{w}" display={quoteattr(display or var)} height="50" '
        f'min="{lo}" direction="Horizontal" default="{float(default)}" variable={quoteattr(var)}></slider>'
    )


def chooser(x, y, var, choices, current=0, w=180, display=None):
    cs = "\n".join(f'      <choice type="string" value={quoteattr(c)}></choice>' for c in choices)
    return (
        f'    <chooser x="{x}" y="{y}" height="60" variable={quoteattr(var)} current="{current}" width="{w}" '
        f"display={quoteattr(display or var)}>\n{cs}\n    </chooser>"
    )


def inputbox(x, y, var, value, w=180, h=60, kind="string"):
    return (
        f'    <input x="{x}" y="{y}" height="{h}" variable={quoteattr(var)} multiline="false" width="{w}" '
        f'type="{kind}">{escape(value)}</input>'
    )


def switch(x, y, var, on, w=150):
    return (
        f'    <switch x="{x}" y="{y}" height="40" on="{str(on).lower()}" variable={quoteattr(var)} width="{w}" '
        f"display={quoteattr(var)}></switch>"
    )


def monitor(x, y, w, display, code, precision=3):
    return (
        f'    <monitor x="{x}" precision="{precision}" y="{y}" height="60" fontSize="11" width="{w}" '
        f"display={quoteattr(display)}>{escape(code)}</monitor>"
    )


def note(x, y, w, h, text, size=11, background=0):
    return (
        f'    <note x="{x}" y="{y}" backgroundDark="0" fontSize="{size}" width="{w}" markdown="true" height="{h}" '
        f'textColorDark="-1" textColorLight="-16777216" backgroundLight="{background}">{escape(text)}</note>'
    )


def pen(display, color, mode=0):
    return (
        f'      <pen interval="0.01" mode="{mode}" display={quoteattr(display)} color="{color}" legend="true">\n'
        "        <setup></setup>\n        <update></update>\n      </pen>\n"
    )


def plot(x, y, w, h, display, xaxis, yaxis, ymin, ymax, pens, auto_y=False, xmax=1.0, auto_x=False):
    return (
        f'    <plot x="{x}" autoPlotX="{str(auto_x).lower()}" yMax="{ymax}" autoPlotY="{str(auto_y).lower()}" yAxis={quoteattr(yaxis)} y="{y}" '
        f'xMin="0.0" height="{h}" legend="true" xMax="{xmax}" yMin="{ymin}" width="{w}" xAxis={quoteattr(xaxis)} '
        f'display={quoteattr(display)}>\n'
        "      <setup></setup>\n      <update></update>\n" + "".join(pens) + "    </plot>"
    )


PALE = -2347          # a pale yellow behind the notes that say where to begin
RELATIONS = ["all", "sharing", "cooperative", "helper", "household-share", "trading", "small-feast",
             "contribution", "equipment-lending", "cash-sharing"]
UNITS = ["households", "relations", "species", "terrestrial species", "marine species", "riverine species"]

# The groups, top to bottom as a newcomer uses them: (left) the view and how it is drawn; (middle) 1 set up,
# 2 remove by hand, 3 whole curves, 4 one household, 5 the decision hook; (right) the plots.
widgets = [
    # ---- left: the view
    note(10, 10, 490, 70,
         "**Start here.** Choose a **community**, press **setup**, then **go**. Households leave one at a "
         "time, the one that gives the most first, and the food-sharing network comes apart in front of "
         "you. Press **go** again to pause.", size=12, background=PALE),
    '    <view x="10" wrappingAllowedX="false" y="85" frameRate="30.0" minPycor="-24" height="490" '
    'showTickCounter="false" patchSize="10.0" fontSize="10" wrappingAllowedY="false" width="490" '
    'maxPycor="24" updateMode="1" maxPxcor="24" minPxcor="-24"></view>',
    note(10, 580, 490, 125,
         "**What to try.** Type a household's number in the **household** box (step 4, on the right) and "
         "press **redraw view**: the focus view shows only that household's flows, as arrows from giver "
         "to receiver. Then set **network-view** to ring to see the whole community on one circle. "
         "A circle is a household (bigger: more pounds given; fill: the group it gave most of); a "
         "line is a flow (colored by relation); red means removed. The top of the view says what share "
         "of the community's pounds the flows shown carry."),
    note(10, 710, 490, 40,
         "**How the view is drawn** (it changes no number). Press **redraw view** after changing a "
         "setting or the household. **view-layout**, **color-flows-by** and **flow-detail** apply to "
         "the current view only."),
    chooser(10, 750, "network-view", ["focus", "ring", "current"], w=160),
    slider(175, 750, "top-n-flows", 5, 300, 40, 1, w=160),
    button(340, 755, 160, 45, "redraw view", "draw-view"),
    chooser(10, 810, "view-layout", ["rings by giving", "force (fixed seed)"], w=160),
    chooser(175, 810, "show-relation", RELATIONS, w=160),
    chooser(340, 810, "show-species-group", ["all", "marine", "land", "river", "help (no species)"], w=160),
    chooser(10, 875, "color-flows-by", ["relation", "species group"], w=160),
    chooser(175, 875, "flow-detail", ["main flows", "all flows", "top N flows"], w=160),
    # ---- middle, 1: set up
    note(510, 10, 380, 35, "**1 · Set up** a community. The **seed** repeats random orders exactly."),
    chooser(510, 45, "community", ["Wainwright", "Kaktovik", "Venetie"], w=185),
    slider(700, 45, "seed", 0, 100000, 42, 1, w=190),
    inputbox(510, 110, "data-folder", "data/alaska/", w=185),
    button(700, 110, 190, 45, "setup", "setup"),
    # ---- 2: remove by hand
    note(510, 180, 380, 65,
         "**2 · Take it apart by hand.** Pick what goes and in what order. **remove next** takes one; "
         "**go** keeps taking them, redrawing each time. Watch the view and the **flow** plot."),
    chooser(510, 245, "what-to-remove", UNITS, w=185),
    chooser(700, 245, "which-first", ["targeted", "random"], w=190),
    chooser(510, 310, "cascade-rule", ["none", "activity", "flow"], w=185),
    button(700, 315, 92, 45, "go", "go", forever=True),
    button(797, 315, 93, 45, "remove next", "remove-next"),
    monitor(510, 375, 90, "households left", "households-left", 0),
    monitor(605, 375, 90, "relative", "relative-i"),
    monitor(700, 375, 95, "lb moving", "pounds-moving", 0),
    monitor(800, 375, 90, "next removal", "next-removal", 0),
    # ---- 3: whole curves
    note(510, 443, 380, 67,
         "**3 · Whole curves.** **run curve** draws the full curve for your choice in the top plot, beside "
         "the published one, without touching the view. Random curves average **curve-runs** runs."),
    button(510, 510, 90, 50, "run curve", "run-curve"),
    slider(605, 510, "curve-runs", 1, 1000, 100, 1, w=140),
    slider(750, 510, "curve-steps", 2, 100, 20, 1, w=140),
    monitor(510, 565, 380, "curve", "curve-note", 0),
    # ---- 4: one household
    note(510, 640, 380, 45, "**4 · Look closer.** Type a household's number to read its numbers."),
    inputbox(510, 685, "household", "1", w=90, kind="number"),
    monitor(605, 685, 90, "its layers", "household-layers", 0),
    monitor(700, 685, 95, "participation", "household-participation"),
    monitor(800, 685, 90, "it gives (lb)", "household-gives", 0),
    # ---- 5: the decision hook
    note(510, 760, 380, 65,
         "**5 · Households that decide** (an illustration, not a result): choose \"rule\", then press "
         "**households decide**. The Info tab explains it."),
    chooser(510, 825, "decision-backend", ["none", "rule"], w=185),
    button(700, 830, 190, 45, "households decide", "decide-all"),
    monitor(510, 890, 380, "last decisions", "decision-counts", 0),
    # ---- right: where to look
    note(900, 10, 430, 75,
         "**Where to look.** The top plot answers the article's question: how much of the community's "
         "interconnection is left as parts go. Its legend names each line: this model's curves, your own "
         "removals, and the published curve of Baggio et al. 2016.", background=PALE),
    plot(900, 90, 430, 250, "relative interconnectedness", "fraction removed", "relative interconnectedness",
         0.0, 1.0, [pen("this model: targeted", -2674135), pen("this model: random (mean)", -13345367),
                    pen("your removals", -16777216, mode=2), pen("Baggio et al. 2016", -955883)]),
    plot(900, 345, 430, 160, "gap from Baggio", "fraction removed", "this model minus Baggio", -0.1, 0.1,
         [pen("zero (no gap)", -7500403), pen("gap: this model minus Baggio", -13345367)], auto_y=True),
    monitor(900, 510, 430, "reference", "reference-note", 0),
    monitor(900, 575, 140, "largest gap", "largest-gap", 4),
    monitor(1045, 575, 140, "gap at the end", "final-gap", 4),
    switch(1190, 585, "show-baggio?", True, w=140),
    plot(900, 645, 430, 210, "flow still moving", "fraction removed", "share of the intact community", 0.0, 1.0,
         [pen("pounds still shared", -10899396), pen("flows still there", -8630785),
          pen("relative interconnectedness", -16777216)], xmax=0.1, auto_x=True),
    note(900, 860, 430, 65,
         "The **flow** plot follows your removals by hand: pounds of food still moving, the flows still "
         "there, and the interconnectedness, each as a share of the intact community."),
]


default_shape = (
    '    <shape name="default" rotatable="true" editableColorIndex="0">\n'
    '      <polygon color="-1920102913" filled="true" marked="true">\n'
    '        <point x="150" y="5"></point><point x="40" y="250"></point><point x="150" y="205"></point><point x="260" y="250"></point>\n'
    "      </polygon>\n    </shape>\n"
)
circle_shape = (
    '    <shape name="circle" rotatable="false" editableColorIndex="0">\n'
    '      <circle x="0" y="0" marked="true" color="-1920102913" diameter="300" filled="true"></circle>\n'
    '      <circle x="0" y="0" marked="false" color="255" diameter="300" filled="false"></circle>\n'
    "    </shape>\n"
)
dot_shape = (
    '    <shape name="dot" rotatable="false" editableColorIndex="0">\n'
    '      <circle x="0" y="0" marked="true" color="-1920102913" diameter="300" filled="true"></circle>\n'
    "    </shape>\n"
)
ring_shape = (
    '    <shape name="ring" rotatable="false" editableColorIndex="0">\n'
    '      <circle x="15" y="15" marked="true" color="-1920102913" diameter="270" filled="false"></circle>\n'
    '      <circle x="30" y="30" marked="true" color="-1920102913" diameter="240" filled="false"></circle>\n'
    '      <circle x="45" y="45" marked="true" color="-1920102913" diameter="210" filled="false"></circle>\n'
    "    </shape>\n"
)


def land_acknowledgement_html(text):
    """Thomas's land acknowledgement as one HTML block, the same in every model (Thomas, 2026-11-17: "Use the same
    style for all land acknowledgements"; NetLogo and Logos both render HTML). A rule above and below, then a one-cell
    table with its own background and text color (so it reads in light and dark themes), a left accent bar, a bold
    heading and the statement in italics. The words are the file's, exactly: only &, <, >, " and ' are written as
    entities, and line breaks inside a paragraph become <br>. One line, so Markdown keeps it as one HTML block."""
    def esc(s):
        return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                 .replace('"', "&quot;").replace("'", "&#39;"))
    paragraphs = [p.strip() for p in text.replace("\r\n", "\n").strip("\n").split("\n\n")]
    body = "<br><br>".join("<i>" + esc(p).replace("\n", "<br>") + "</i>" for p in paragraphs)
    cell = ('<td style="background-color:#f3eee4;color:#2b2b2b;border-left:4px solid #8a6d3b;padding:10px 14px;">'
            '<b>Land acknowledgement</b><br><br>' + body + '</td>')
    return '---\n\n<table style="width:100%;border-collapse:collapse;"><tr>' + cell + '</tr></table>\n\n---\n\n'


def land_acknowledgement_words(info):
    """The acknowledgement's words as the Info holds them, entities and markup taken off (for the tests)."""
    import re
    a = info.index("<b>Land acknowledgement</b><br><br>") + len("<b>Land acknowledgement</b><br><br>")
    b = info.index("</td></tr></table>", a)
    paras = [re.sub(r"^<i>|</i>$", "", p) for p in info[a:b].split("<br><br>")]
    un = lambda s: (s.replace("<br>", "\n").replace("&#39;", "'").replace("&quot;", '"').replace("&lt;", "<")
                     .replace("&gt;", ">").replace("&amp;", "&"))
    return "\n\n".join(un(p) for p in paras)


def info_text():
    """The Info tab, in this order: the communities, the author's land acknowledgement (the shared HTML block of
    land_acknowledgement_html), then the body."""
    ack = (src / "land-acknowledgement.txt").read_text(encoding="utf-8")
    return read("communities.md") + "\n" + land_acknowledgement_html(ack) + read("info-body.md")


def model_text():
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<model version="NetLogo 7.0.4" snapToGrid="true">\n'
        "  <code><![CDATA[" + read("code.nls") + "]]></code>\n  <widgets>\n" + "\n".join(widgets) + "\n  </widgets>\n"
        "  <info><![CDATA[" + info_text() + "]]></info>\n  <turtleShapes>\n" + default_shape + circle_shape + dot_shape + ring_shape
        + "  </turtleShapes>\n  <linkShapes>\n"
        '    <shape name="default" curviness="0.0">\n      <lines>\n        <line x="0.0" visible="true">\n'
        '          <dash value="1.0"></dash>\n          <dash value="0.0"></dash>\n        </line>\n      </lines>\n'
        "      <indicator>\n"
        '        <shape name="link direction" rotatable="true" editableColorIndex="0">\n'
        '          <line endX="90" startY="150" marked="true" color="-1920102913" endY="180" startX="150"></line>\n'
        "        </shape>\n      </indicator>\n    </shape>\n"
        # The view's flows: a plain line, no arrowhead (an empty indicator).
        '    <shape name="flow" curviness="0.0">\n      <lines>\n        <line x="0.0" visible="true">\n'
        '          <dash value="1.0"></dash>\n          <dash value="0.0"></dash>\n        </line>\n      </lines>\n'
        "      <indicator>\n"
        '        <shape name="link direction" rotatable="true" editableColorIndex="0"></shape>\n'
        "      </indicator>\n    </shape>\n  </linkShapes>\n</model>\n"
    )


if __name__ == "__main__":
    doc = model_text()
    if "--check" in sys.argv:
        if not OUT.is_file() or OUT.read_text(encoding="utf-8") != doc:
            raise SystemExit("stale, run tools/build_model.py: alaska-mixed-economies.nlogox")
        print("alaska-mixed-economies.nlogox is what src/ gives")
    else:
        OUT.write_text(doc, encoding="utf-8", newline="\n")
        print("wrote", OUT, len(doc))
