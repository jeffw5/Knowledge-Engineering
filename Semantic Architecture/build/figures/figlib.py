"""Small SVG helper for HSGA v7.0 figures, in the 6.2 palette."""
from xml.sax.saxutils import escape

INK = "#1F2937"
QUIET = "#4B5563"
EDGE = "#6B7280"
GREY_FILL = "#F3F4F6"
GREY_STROKE = "#D1D5DB"
CYAN_FILL = "#E0F3FA"
CYAN_STROKE = "#7CC4E4"
LBLUE_FILL = "#E3EEFB"
LBLUE_STROKE = "#8DBDEB"
GOV_FILL = "#E5E8EF"
GOV_STROKE = "#9AA3BE"
NAVY = "#0B1F5C"
GREEN = "#0A8A36"
BLUE = "#2F6DB5"
VEE = "#5BC8E5"
SPINE_FILL = "#EEF6DC"
SPINE_STROKE = "#B9DB7A"
WHITE = "#FFFFFF"
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"


def est_width(s, size, bold):
    return len(s) * size * (0.585 if bold else 0.53)


class Fig:
    def __init__(self, width, height, title=None):
        self.w, self.h = width, height
        self.parts = []
        self.title = title
        if title:
            self.text(24, 30, title, 15, True)

    def rect(self, x, y, w, h, fill="none", stroke=GREY_STROKE, sw=1.25, dash=False, rx=8):
        d = ' stroke-dasharray="5 4"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=13, bold=False, fill=INK, anchor="start", maxw=None, italic=False):
        if maxw is not None:
            ew = est_width(s, size, bold)
            if ew > maxw:
                raise ValueError(f"text too wide ({ew:.0f} > {maxw:.0f}): {s!r}")
        wt = ' font-weight="700"' if bold else ""
        it = ' font-style="italic"' if italic else ""
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}"{wt}{it} fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')

    def box(self, x, y, w, h, name, lines=(), fill=WHITE, stroke=GREY_STROKE, ink=INK, sub=QUIET,
            dash=False, sw=1.25, name_size=13, line_size=11.5, align="middle"):
        """A box with a bold name and up to a few lines, vertically centred."""
        self.rect(x, y, w, h, fill, stroke, sw, dash)
        n = 1 + len(lines)
        block = name_size + (len(lines) * (line_size + 4))
        y0 = y + (h - block) / 2 + name_size * 0.8
        tx = x + w / 2 if align == "middle" else x + 12
        anc = "middle" if align == "middle" else "start"
        self.text(tx, y0, name, name_size, True, ink, anc, maxw=w - 16)
        yy = y0
        for ln in lines:
            yy += line_size + 4
            self.text(tx, yy, ln, line_size, False, sub, anc, maxw=w - 16)

    def line(self, d, color=EDGE, sw=1.4, dash=False, arrow=True, both=False):
        dd = ' stroke-dasharray="5 4"' if dash else ""
        mid = "arrow-" + color.strip("#")
        self._marker(color)
        me = f' marker-end="url(#{mid})"' if arrow else ""
        ms = f' marker-start="url(#{mid})"' if both else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{dd}{me}{ms}/>')

    _markers = None

    def _marker(self, color):
        if self._markers is None:
            self._markers = set()
        self._markers.add(color)

    def diamond(self, cx, cy, r, fill, stroke=None):
        pts = f"{cx},{cy-r} {cx+r},{cy} {cx},{cy+r} {cx-r},{cy}"
        self.parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke or fill}" stroke-width="1"/>')

    def svg(self):
        defs = "".join(
            f'<marker id="arrow-{c.strip("#")}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
            for c in sorted(self._markers or []))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" font-family="{FONT}">'
                f'<rect width="100%" height="100%" fill="#FFFFFF"/><defs>{defs}</defs>'
                + "".join(self.parts) + "</svg>")

    def save(self, path):
        open(path, "w", encoding="utf8").write(self.svg())
