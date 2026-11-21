"""Build templates/template_market_improvement_v3.xlsx = v2 summary sheet + 'Own Win-Lose Map' sheet.

Sheet 2 is written as raw OOXML so sheet 1 (text boxes, donut chart, data bars) is untouched.
The map is a native Excel XY-scatter chart whose plot area is filled with a basemap PNG; the
Win / Lose / Tie bubbles are driven by formulas, so they move when outlet rows change.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import winlose_geo as g  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "templates" / "template_market_improvement_v2.xlsx"
DST = ROOT / "templates" / "template_market_improvement_v3.xlsx"
SHEET2 = "Own Win-Lose Map"

FIRST, LAST = 58, 137          # outlet rows (80 slots)
HDR = 57
PRODUCT_COLS = ["H", "I", "J", "K"]
PRODUCT_TITLES = [
    "CB LITE vs GB SNOW (7 : 10)",
    "CAMBODIA WATER 500ml vs Vital 500mL (7 : 10)",
    "EXPREZ Can vs Idol Can 330ml (10 : 8)",
    "WURKZ vs Boostrong (10 : 9)",
]
PRODUCT_SHORT = ["CB LITE", "WATER 500", "EXPREZ Can", "WURKZ"]

COL_WIDTHS = {  # col letter -> width (chars)
    "A": 2, "B": 5, "C": 24, "D": 13, "E": 15, "F": 10, "G": 10, "H": 9, "I": 9, "J": 10, "K": 9,
    "L": 7, "M": 7, "N": 10, "O": 3, "P": 38, "Q": 8, "R": 8, "S": 8, "T": 9, "U": 12,
}
HELPER_COLS = ["AA", "AB", "AC", "AD", "AE", "AF"]


# ------------------------------------------------------------------ styles
class Styles:
    def __init__(self, xml: str):
        self.xml = xml
        self.n_fonts = int(re.search(r'<fonts count="(\d+)"', xml).group(1))
        self.n_fills = int(re.search(r'<fills count="(\d+)"', xml).group(1))
        self.n_borders = int(re.search(r'<borders count="(\d+)"', xml).group(1))
        self.n_xfs = int(re.search(r'<cellXfs count="(\d+)"', xml).group(1))
        self.fonts, self.fills, self.borders, self.xfs = [], [], [], []
        self._cache: dict = {}

    def font(self, size=10, bold=False, italic=False, color="1E293B"):
        key = ("f", size, bold, italic, color)
        if key not in self._cache:
            self.fonts.append(
                f'<font>{"<b/>" if bold else ""}{"<i/>" if italic else ""}<sz val="{size}"/>'
                f'<color rgb="FF{color}"/><name val="Arial"/><family val="2"/></font>')
            self._cache[key] = self.n_fonts + len(self.fonts) - 1
        return self._cache[key]

    def fill(self, rgb):
        key = ("fl", rgb)
        if key not in self._cache:
            self.fills.append(f'<fill><patternFill patternType="solid"><fgColor rgb="FF{rgb}"/>'
                              f'<bgColor indexed="64"/></patternFill></fill>')
            self._cache[key] = self.n_fills + len(self.fills) - 1
        return self._cache[key]

    def border(self, color="CBD5E1", sides="lrtb", weight="thin"):
        key = ("b", color, sides, weight)
        if key not in self._cache:
            def side(tag, on):
                return f'<{tag} style="{weight}"><color rgb="FF{color}"/></{tag}>' if on else f"<{tag}/>"
            self.borders.append("<border>" + side("left", "l" in sides) + side("right", "r" in sides) +
                                side("top", "t" in sides) + side("bottom", "b" in sides) + "<diagonal/></border>")
            self._cache[key] = self.n_borders + len(self.borders) - 1
        return self._cache[key]

    def xf(self, font, fill=0, border=0, num=0, h=None, v="center", wrap=False, indent=0):
        key = ("x", font, fill, border, num, h, v, wrap, indent)
        if key not in self._cache:
            al = f'<alignment{f" horizontal=\"{h}\"" if h else ""} vertical="{v}"' \
                 f'{" wrapText=\"1\"" if wrap else ""}{f" indent=\"{indent}\"" if indent else ""}/>'
            self.xfs.append(
                f'<xf numFmtId="{num}" fontId="{font}" fillId="{fill}" borderId="{border}" xfId="0" '
                f'applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">{al}</xf>')
            self._cache[key] = self.n_xfs + len(self.xfs) - 1
        return self._cache[key]

    def render(self) -> str:
        x = self.xml
        x = re.sub(r'<fonts count="\d+"', f'<fonts count="{self.n_fonts + len(self.fonts)}"', x, 1)
        x = x.replace("</fonts>", "".join(self.fonts) + "</fonts>", 1)
        x = re.sub(r'<fills count="\d+"', f'<fills count="{self.n_fills + len(self.fills)}"', x, 1)
        x = x.replace("</fills>", "".join(self.fills) + "</fills>", 1)
        x = re.sub(r'<borders count="\d+"', f'<borders count="{self.n_borders + len(self.borders)}"', x, 1)
        x = x.replace("</borders>", "".join(self.borders) + "</borders>", 1)
        x = re.sub(r'<cellXfs count="\d+"', f'<cellXfs count="{self.n_xfs + len(self.xfs)}"', x, 1)
        x = x.replace("</cellXfs>", "".join(self.xfs) + "</cellXfs>", 1)
        if 'numFmtId="165"' not in x:
            x = re.sub(r'<numFmts count="(\d+)">', lambda m: f'<numFmts count="{int(m.group(1)) + 1}">', x, 1)
            x = x.replace("</numFmts>", '<numFmt numFmtId="165" formatCode="0.0000"/></numFmts>', 1)
        dxfs = (
            '<dxfs count="4">'
            '<dxf><font><b/><color rgb="FF0B8043"/></font><fill><patternFill><bgColor rgb="FFD6F0DE"/></patternFill></fill></dxf>'
            '<dxf><font><b/><color rgb="FFC62828"/></font><fill><patternFill><bgColor rgb="FFF9D9D9"/></patternFill></fill></dxf>'
            '<dxf><font><b/><color rgb="FFB7791F"/></font><fill><patternFill><bgColor rgb="FFFDF0C8"/></patternFill></fill></dxf>'
            '<dxf><font><color rgb="FF94A3B8"/></font></dxf>'
            '</dxfs>')
        x = x.replace('<dxfs count="0"/>', dxfs, 1)
        return x


# ------------------------------------------------------------------ cell helpers
def col_idx(letters: str) -> int:
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


class Sheet:
    def __init__(self):
        self.cells: dict[int, dict[int, str]] = {}
        self.merges: list[str] = []
        self.row_ht: dict[int, float] = {}

    def _put(self, ref: str, xml: str):
        m = re.match(r"([A-Z]+)(\d+)$", ref)
        self.cells.setdefault(int(m.group(2)), {})[col_idx(m.group(1))] = xml

    def blank(self, ref, s):
        self._put(ref, f'<c r="{ref}" s="{s}"/>')

    def text(self, ref, val, s):
        self._put(ref, f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(str(val))}</t></is></c>')

    def num(self, ref, val, s):
        self._put(ref, f'<c r="{ref}" s="{s}"><v>{val}</v></c>')

    def fnum(self, ref, formula, cached, s):
        v = "" if cached is None else f"<v>{cached}</v>"
        self._put(ref, f'<c r="{ref}" s="{s}"><f>{escape(formula)}</f>{v}</c>')

    def fstr(self, ref, formula, cached, s):
        self._put(ref, f'<c r="{ref}" s="{s}" t="str"><f>{escape(formula)}</f><v>{escape(str(cached))}</v></c>')

    def ferr(self, ref, formula, s):
        self._put(ref, f'<c r="{ref}" s="{s}" t="e"><f>{escape(formula)}</f><v>#N/A</v></c>')

    def merge(self, rng, s):
        """merge + style every cell of the range so borders / fills render."""
        self.merges.append(rng)
        a, b = rng.split(":")
        ma, mb = re.match(r"([A-Z]+)(\d+)", a), re.match(r"([A-Z]+)(\d+)", b)
        for r in range(int(ma.group(2)), int(mb.group(2)) + 1):
            for c in range(col_idx(ma.group(1)), col_idx(mb.group(1)) + 1):
                letters = ""
                n = c
                while n:
                    n, rem = divmod(n - 1, 26)
                    letters = chr(65 + rem) + letters
                ref = f"{letters}{r}"
                if r != int(ma.group(2)) or c != col_idx(ma.group(1)):
                    if c not in self.cells.get(r, {}):
                        self.blank(ref, s)

    def sheet_data(self) -> str:
        out = []
        for r in sorted(set(self.cells) | set(self.row_ht)):
            ht = f' ht="{self.row_ht[r]}" customHeight="1"' if r in self.row_ht else ""
            cs = "".join(self.cells.get(r, {})[c] for c in sorted(self.cells.get(r, {})))
            out.append(f'<row r="{r}"{ht}>{cs}</row>')
        return "<sheetData>" + "".join(out) + "</sheetData>"


# ------------------------------------------------------------------ main builder
def build_sheet2(st: Styles, outlets: list[dict], provs: list[dict], title: str, subtitle: str):
    S = Sheet()
    GREEN, LGREEN, CARD, STRIPE = "0D6832", "E9F5EE", "F7FBF9", "F8FAFC"

    # fonts / fills / borders / xfs
    f_title = st.font(18, True, color="FFFFFF")
    f_sub = st.font(10, color="D1FAE5")
    f_hdr = st.font(10, True, color="FFFFFF")
    f_body = st.font(10)
    f_bold = st.font(10, True)
    f_sec = st.font(11, True, color=GREEN)
    f_note = st.font(9, italic=True, color="64748B")
    f_klbl = st.font(9, True, color="64748B")
    f_ksub = st.font(9, color="64748B")
    f_kval = st.font(24, True, color="17394B")
    f_kwin = st.font(24, True, color="0B8043")
    f_klose = st.font(24, True, color="C62828")
    f_ktie = st.font(24, True, color="B7791F")
    f_win, f_lose, f_tie = st.font(11, True, color="0B8043"), st.font(11, True, color="C62828"), st.font(11, True, color="B7791F")

    fl_g, fl_w, fl_lg, fl_card, fl_stripe = (st.fill(GREEN), st.fill("FFFFFF"), st.fill(LGREEN), st.fill(CARD), st.fill(STRIPE))
    b_box = st.border()
    b_card_bot = st.border("0D6832", "lrtb", "thin")

    x_title = st.xf(f_title, fl_g, 0, h="left", indent=1)
    x_sub = st.xf(f_sub, fl_g, 0, h="left", indent=1)
    x_logo = st.xf(f_body, fl_w, 0)
    x_hdr = st.xf(f_hdr, fl_g, b_box, h="center", wrap=True)
    x_hdr_l = st.xf(f_hdr, fl_g, b_box, h="left", indent=1)
    x_sec = st.xf(f_sec, fl_lg, b_box, h="left", indent=1)
    x_txt = st.xf(f_body, fl_w, b_box, h="left", indent=1)
    x_txt_s = st.xf(f_body, fl_stripe, b_box, h="left", indent=1)
    x_ctr = st.xf(f_body, fl_w, b_box, h="center")
    x_ctr_s = st.xf(f_body, fl_stripe, b_box, h="center")
    x_bctr = st.xf(f_bold, fl_w, b_box, h="center")
    x_coord = st.xf(f_body, fl_w, b_box, num=165, h="center")
    x_coord_s = st.xf(f_body, fl_stripe, b_box, num=165, h="center")
    x_pct = st.xf(f_bold, fl_w, b_box, num=9, h="center")
    x_note = st.xf(f_note, fl_w, 0, h="left", v="top", wrap=True)
    x_klbl = st.xf(f_klbl, fl_card, b_card_bot, h="center")
    x_ksub = st.xf(f_ksub, fl_card, b_card_bot, h="center")
    x_kval = st.xf(f_kval, fl_card, b_card_bot, h="center")
    x_kwin = st.xf(f_kwin, fl_card, b_card_bot, h="center")
    x_klose = st.xf(f_klose, fl_card, b_card_bot, h="center")
    x_ktie = st.xf(f_ktie, fl_card, b_card_bot, h="center")
    x_kpct = st.xf(f_kval, fl_card, b_card_bot, num=9, h="center")
    x_leg_win = st.xf(f_win, fl_w, b_box, h="left", indent=1)
    x_leg_lose = st.xf(f_lose, fl_w, b_box, h="left", indent=1)
    x_leg_tie = st.xf(f_tie, fl_w, b_box, h="left", indent=1)
    x_leg_nd = st.xf(st.font(11, True, color="94A3B8"), fl_w, b_box, h="left", indent=1)
    x_helper = st.xf(st.font(8, color="94A3B8"), 0, 0)

    for c, w in COL_WIDTHS.items():
        pass

    # ---- banner (rows 2-4)
    for r in (2, 3, 4):
        S.row_ht[r] = 22
    S.merge("B2:C4", x_logo)
    S.text("D2", title, x_title)
    S.merge("D2:U3", x_title)
    S.text("D4", subtitle, x_sub)
    S.merge("D4:U4", x_sub)

    # ---- KPI cards (rows 6-9)
    N_RNG = f"$N${FIRST}:$N${LAST}"
    S.row_ht[6], S.row_ht[7], S.row_ht[8], S.row_ht[9] = 18, 22, 22, 18
    res = [g.outlet_result(o["pairs"]) for o in outlets]
    n_win, n_lose, n_tie = res.count("Win"), res.count("Lose"), res.count("Tie")
    mapped = n_win + n_lose + n_tie
    cards = [
        ("B", "C", "OUTLETS MAPPED", f'COUNTIF({N_RNG},"Win")+COUNTIF({N_RNG},"Lose")+COUNTIF({N_RNG},"Tie")', mapped,
         x_kval, "with GPS + product data"),
        ("D", "E", "WIN OUTLETS", f'COUNTIF({N_RNG},"Win")', n_win, x_kwin, "own products lead"),
        ("F", "G", "LOSE OUTLETS", f'COUNTIF({N_RNG},"Lose")', n_lose, x_klose, "competitor leads"),
        ("H", "J", "TIE OUTLETS", f'COUNTIF({N_RNG},"Tie")', n_tie, x_ktie, "equal movement"),
        ("K", "N", "WIN RATE", f'IFERROR(COUNTIF({N_RNG},"Win")/(COUNTIF({N_RNG},"Win")+COUNTIF({N_RNG},"Lose")+COUNTIF({N_RNG},"Tie")),0)',
         (n_win / mapped if mapped else 0), x_kpct, "win / mapped outlets"),
    ]
    for a, b, lbl, fml, val, sty, sub in cards:
        S.text(f"{a}6", lbl, x_klbl)
        S.merge(f"{a}6:{b}6", x_klbl)
        S.fnum(f"{a}7", fml, val, sty)
        S.merge(f"{a}7:{b}8", sty)
        S.text(f"{a}9", sub, x_ksub)
        S.merge(f"{a}9:{b}9", x_ksub)

    # ---- right panel: Win / Lose by product (rows 11-17)
    S.text("P11", "Win / Lose by Product", x_hdr_l)
    S.merge("P11:U11", x_hdr_l)
    for ref, t in zip("PQRSTU", ["Own product", "Win", "Lose", "Tie", "No data", "Win rate"]):
        S.text(f"{ref}12", t, x_hdr if ref != "P" else x_hdr_l)
    for i, (col, name) in enumerate(zip(PRODUCT_COLS, PRODUCT_TITLES)):
        r = 13 + i
        vals = [o["pairs"][i] for o in outlets]
        cnt = {k: vals.count(k) for k in ("W", "L", "T", "—")}
        rng = f"${col}${FIRST}:${col}${LAST}"
        S.text(f"P{r}", name, x_txt)
        for ref, key in zip("QRST", ("W", "L", "T", "—")):
            S.fnum(f"{ref}{r}", f'COUNTIF({rng},"{key}")', cnt[key], x_ctr)
        denom = cnt["W"] + cnt["L"] + cnt["T"]
        S.fnum(f"U{r}", f"IFERROR(Q{r}/(Q{r}+R{r}+S{r}),0)", (cnt["W"] / denom if denom else 0), x_pct)
    tot = {k: sum(o["pairs"][i] == k for o in outlets for i in range(4)) for k in ("W", "L", "T", "—")}
    S.text("P17", "All own products", st.xf(f_bold, fl_lg, b_box, h="left", indent=1))
    x_tot = st.xf(f_bold, fl_lg, b_box, h="center")
    for ref, key in zip("QRST", ("W", "L", "T", "—")):
        S.fnum(f"{ref}17", f"SUM({ref}13:{ref}16)", tot[key], x_tot)
    d = tot["W"] + tot["L"] + tot["T"]
    S.fnum("U17", "IFERROR(Q17/(Q17+R17+S17),0)", (tot["W"] / d if d else 0), st.xf(f_bold, fl_lg, b_box, num=9, h="center"))

    # ---- legend (rows 19-25)
    S.text("P19", "Legend / How to read", x_hdr_l)
    S.merge("P19:U19", x_hdr_l)
    for r, (sym, sty, txt) in enumerate([
        ("●  Win", x_leg_win, "own movement beats the strongest competitor"),
        ("●  Lose", x_leg_lose, "competitor movement beats own product"),
        ("●  Tie", x_leg_tie, "own and competitor movement are equal"),
        ("●  No data", x_leg_nd, "neither side sold the product (not plotted)"),
    ], start=20):
        S.text(f"P{r}", sym, sty)
        S.text(f"Q{r}", txt, x_txt)
        S.merge(f"Q{r}:U{r}", x_txt)
    S.text("P24", "Each outlet is compared on 4 key products (CB LITE, CAMBODIA WATER 500ml, EXPREZ Can, WURKZ): "
                  "W = own movement higher than the best competitor in the same group, L = lower, T = equal. "
                  "Outlet result = more W than L -> Win, more L than W -> Lose, otherwise Tie. "
                  "Bubble position comes from the outlet GPS (Latitude / Longitude columns).", x_note)
    S.merge("P24:U26", x_note)

    # ---- by province (rows 28-53)
    S.text("P28", "Win / Lose by Province", x_hdr_l)
    S.merge("P28:U28", x_hdr_l)
    for ref, t in zip("PQRSTU", ["Province", "Win", "Lose", "Tie", "Outlets", "Win rate"]):
        S.text(f"{ref}29", t, x_hdr if ref != "P" else x_hdr_l)
    P_RNG, N_ = f"$E${FIRST}:$E${LAST}", f"$N${FIRST}:$N${LAST}"
    for i, p in enumerate(provs):
        r = 30 + i
        sty_t, sty_c = (x_txt, x_ctr) if i % 2 == 0 else (x_txt_s, x_ctr_s)
        S.text(f"P{r}", p["name"], sty_t)
        cnt = {k: sum(1 for o, rr in zip(outlets, res) if o["province"] == p["name"] and rr == k) for k in ("Win", "Lose", "Tie")}
        for ref, key in zip("QRS", ("Win", "Lose", "Tie")):
            S.fnum(f"{ref}{r}", f'COUNTIFS({P_RNG},$P{r},{N_},"{key}")', cnt[key], sty_c)
        S.fnum(f"T{r}", f"SUM(Q{r}:S{r})", sum(cnt.values()), sty_c)
        dd = sum(cnt.values())
        S.fnum(f"U{r}", f"IFERROR(Q{r}/T{r},0)", (cnt["Win"] / dd if dd else 0),
               st.xf(f_bold, fl_w if i % 2 == 0 else fl_stripe, b_box, num=9, h="center"))
    prov_last = 30 + len(provs) - 1

    # ---- outlet table (rows 56..137)
    S.text("B56", "Outlet Win / Lose Detail  (edit the W / L / T cells or paste survey results - map and KPIs update automatically)", x_hdr_l)
    S.merge("B56:N56", x_hdr_l)
    heads = ["#", "Outlet", "Outlet type", "Province", "Latitude", "Longitude", *PRODUCT_SHORT, "Wins", "Loses", "Result"]
    for c, h in zip("BCDEFGHIJKLMN", heads):
        S.text(f"{c}{HDR}", h, x_hdr)
    S.row_ht[HDR] = 30
    for k in range(LAST - FIRST + 1):
        r = FIRST + k
        o = outlets[k] if k < len(outlets) else None
        stripe = k % 2 == 1
        t_, c_, cd_ = (x_txt_s, x_ctr_s, x_coord_s) if stripe else (x_txt, x_ctr, x_coord)
        if o:
            S.num(f"B{r}", k + 1, c_)
            S.text(f"C{r}", o["name"], t_)
            S.text(f"D{r}", o["type"], c_)
            S.text(f"E{r}", o["province"], c_)
            S.num(f"F{r}", o["lat"], cd_)
            S.num(f"G{r}", o["lon"], cd_)
            for col, v in zip(PRODUCT_COLS, o["pairs"]):
                S.text(f"{col}{r}", v, c_)
            w, l = o["pairs"].count("W"), o["pairs"].count("L")
            result = g.outlet_result(o["pairs"])
        else:
            for c in "BCDEFG" + "".join(PRODUCT_COLS):
                S.blank(f"{c}{r}", cd_ if c in "FG" else (t_ if c == "C" else c_))
            w = l = 0
            result = ""
        S.fnum(f"L{r}", f'COUNTIF($H{r}:$K{r},"W")', w, c_)
        S.fnum(f"M{r}", f'COUNTIF($H{r}:$K{r},"L")', l, c_)
        S.fstr(f"N{r}", f'IF($C{r}="","",IF(L{r}+M{r}=0,"No data",IF(L{r}>M{r},"Win",IF(M{r}>L{r},"Lose","Tie"))))',
               result, st.xf(f_bold, fl_w if not stripe else fl_stripe, b_box, h="center"))
        # chart helper columns (hidden): lon / lat per result series
        for (cx, cy), key in zip((("AA", "AB"), ("AC", "AD"), ("AE", "AF")), ("Win", "Lose", "Tie")):
            if o and result == key:
                S.fnum(f"{cx}{r}", f'IF($N{r}="{key}",$G{r},NA())', o["lon"], x_helper)
                S.fnum(f"{cy}{r}", f'IF($N{r}="{key}",$F{r},NA())', o["lat"], x_helper)
            else:
                S.ferr(f"{cx}{r}", f'IF($N{r}="{key}",$G{r},NA())', x_helper)
                S.ferr(f"{cy}{r}", f'IF($N{r}="{key}",$F{r},NA())', x_helper)
    S.text(f"AA{HDR - 1}", "Chart helper columns (hidden, do not edit): Win lon/lat | Lose lon/lat | Tie lon/lat", x_helper)

    return S, prov_last, res


def sheet_xml(S: Sheet, prov_last: int) -> str:
    cols = "".join(f'<col min="{col_idx(c)}" max="{col_idx(c)}" width="{w}" customWidth="1"/>' for c, w in COL_WIDTHS.items())
    cols += f'<col min="{col_idx("AA")}" max="{col_idx("AF")}" width="9" hidden="1" customWidth="1"/>'
    N_RNG = f"N{FIRST}:N{LAST}"
    cf = (
        f'<conditionalFormatting sqref="{N_RNG}">'
        '<cfRule type="cellIs" dxfId="0" priority="1" operator="equal"><formula>"Win"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="1" priority="2" operator="equal"><formula>"Lose"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="2" priority="3" operator="equal"><formula>"Tie"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="3" priority="4" operator="equal"><formula>"No data"</formula></cfRule></conditionalFormatting>'
        f'<conditionalFormatting sqref="H{FIRST}:K{LAST}">'
        '<cfRule type="cellIs" dxfId="0" priority="5" operator="equal"><formula>"W"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="1" priority="6" operator="equal"><formula>"L"</formula></cfRule>'
        '<cfRule type="cellIs" dxfId="2" priority="7" operator="equal"><formula>"T"</formula></cfRule></conditionalFormatting>'
        f'<conditionalFormatting sqref="U13:U16 U30:U{prov_last}">'
        '<cfRule type="dataBar" priority="8"><dataBar><cfvo type="num" val="0"/><cfvo type="num" val="1"/>'
        '<color rgb="FF5CB874"/></dataBar></cfRule></conditionalFormatting>'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheetPr><tabColor rgb="FF0D6832"/><pageSetUpPr fitToPage="1"/></sheetPr>'
        f'<dimension ref="B2:AF{LAST}"/>'
        '<sheetViews><sheetView showGridLines="0" zoomScale="85" zoomScaleNormal="85" workbookViewId="0">'
        '<selection activeCell="B2" sqref="B2"/></sheetView></sheetViews>'
        '<sheetFormatPr defaultRowHeight="15"/>'
        f'<cols>{cols}</cols>'
        f'{S.sheet_data()}'
        f'<mergeCells count="{len(S.merges)}">' + "".join(f'<mergeCell ref="{m}"/>' for m in S.merges) + "</mergeCells>"
        f'{cf}'
        '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/>'
        '<pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>'
        '<drawing r:id="rId1"/>'
        '</worksheet>'
    )


def chart_xml(outlets: list[dict]) -> str:
    res = [g.outlet_result(o["pairs"]) for o in outlets]

    def cache(vals):
        pts = "".join(f'<c:pt idx="{i}"><c:v>{v}</c:v></c:pt>' for i, v in vals)
        return f'<c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="{LAST - FIRST + 1}"/>{pts}</c:numCache>'

    def ser(idx, name, cx, cy, key, fill, edge):
        xs = [(i, o["lon"]) for i, (o, r) in enumerate(zip(outlets, res)) if r == key]
        ys = [(i, o["lat"]) for i, (o, r) in enumerate(zip(outlets, res)) if r == key]
        q = f"'{SHEET2}'!"
        return (
            f'<c:ser><c:idx val="{idx}"/><c:order val="{idx}"/><c:tx><c:v>{name}</c:v></c:tx>'
            '<c:spPr><a:ln w="19050"><a:noFill/></a:ln></c:spPr>'
            f'<c:marker><c:symbol val="circle"/><c:size val="15"/><c:spPr><a:solidFill><a:srgbClr val="{fill}"><a:alpha val="68000"/></a:srgbClr></a:solidFill>'
            f'<a:ln w="22225"><a:solidFill><a:srgbClr val="{edge}"/></a:solidFill></a:ln></c:spPr></c:marker>'
            f'<c:xVal><c:numRef><c:f>{q}${cx}${FIRST}:${cx}${LAST}</c:f>{cache(xs)}</c:numRef></c:xVal>'
            f'<c:yVal><c:numRef><c:f>{q}${cy}${FIRST}:${cy}${LAST}</c:f>{cache(ys)}</c:numRef></c:yVal>'
            '<c:smooth val="0"/></c:ser>')

    def axis(ax_id, cross_id, pos, lo, hi):
        return (
            f'<c:valAx><c:axId val="{ax_id}"/><c:scaling><c:orientation val="minMax"/><c:max val="{hi}"/><c:min val="{lo}"/></c:scaling>'
            f'<c:delete val="1"/><c:axPos val="{pos}"/><c:numFmt formatCode="General" sourceLinked="0"/>'
            '<c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="none"/>'
            f'<c:crossAx val="{cross_id}"/><c:crosses val="min"/><c:crossBetween val="midCat"/></c:valAx>')

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<c:date1904 val="0"/><c:roundedCorners val="0"/>'
        '<c:chart><c:autoTitleDeleted val="1"/><c:plotArea>'
        '<c:layout><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/>'
        '<c:x val="0"/><c:y val="0"/><c:w val="1"/><c:h val="1"/></c:manualLayout></c:layout>'
        '<c:scatterChart><c:scatterStyle val="lineMarker"/><c:varyColors val="0"/>'
        + ser(0, "Win", "AA", "AB", "Win", "34A853", "14692F")
        + ser(1, "Lose", "AC", "AD", "Lose", "C0392B", "7A1818")
        + ser(2, "Tie", "AE", "AF", "Tie", "F5B400", "A06E00")
        + '<c:dLbls><c:showLegendKey val="0"/><c:showVal val="0"/><c:showCatName val="0"/><c:showSerName val="0"/>'
          '<c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>'
          '<c:axId val="510010001"/><c:axId val="510010002"/></c:scatterChart>'
        + axis(510010001, 510010002, "b", g.LON0, g.LON1)
        + axis(510010002, 510010001, "l", g.LAT0, g.LAT1)
        + '<c:spPr><a:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:ln><a:noFill/></a:ln></c:spPr>'
          '</c:plotArea><c:plotVisOnly val="0"/><c:dispBlanksAs val="gap"/></c:chart>'
          '<c:spPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln w="12700"><a:solidFill><a:srgbClr val="B7C4D1"/></a:solidFill></a:ln></c:spPr>'
          '</c:chartSpace>')


DRAWING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
    'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
    'xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart">'
    '<xdr:oneCellAnchor><xdr:from><xdr:col>2</xdr:col><xdr:colOff>238125</xdr:colOff><xdr:row>1</xdr:row><xdr:rowOff>38100</xdr:rowOff></xdr:from>'
    '<xdr:ext cx="762000" cy="734000"/>'
    '<xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="CMFB Logo" descr="Chip Mong FoodBev"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
    '<xdr:blipFill><a:blip r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
    '<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="762000" cy="734000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic>'
    '<xdr:clientData/></xdr:oneCellAnchor>'
    '<xdr:twoCellAnchor editAs="oneCell"><xdr:from><xdr:col>1</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>10</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
    '<xdr:to><xdr:col>14</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>54</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:to>'
    '<xdr:graphicFrame macro=""><xdr:nvGraphicFramePr><xdr:cNvPr id="3" name="Own Product Win Lose Map" descr="Win / Lose bubble map"/><xdr:cNvGraphicFramePr/></xdr:nvGraphicFramePr>'
    '<xdr:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/></xdr:xfrm>'
    '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:chart r:id="rId2"/></a:graphicData></a:graphic>'
    '</xdr:graphicFrame><xdr:clientData/></xdr:twoCellAnchor></xdr:wsDr>'
)


def rels(items: list[tuple[str, str, str]]) -> str:
    base = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(f'<Relationship Id="{i}" Type="{base}{t}" Target="{tg}"/>' for i, t, tg in items)
            + "</Relationships>")


def build(geojson: Path, title: str, subtitle: str) -> list[dict]:
    provs = g.load_provinces(geojson)
    scratch = ROOT / "scratch"
    scratch.mkdir(exist_ok=True)
    basemap = scratch / "basemap.png"
    g.render_basemap(provs, basemap)
    outlets = g.sample_outlets(provs)
    g.render_preview(basemap, outlets, scratch / "preview.png")

    with zipfile.ZipFile(SRC) as zin:
        parts = {i.filename: zin.read(i.filename) for i in zin.infolist()}

    st = Styles(parts["xl/styles.xml"].decode("utf-8"))
    S, prov_last, _ = build_sheet2(st, outlets, provs, title, subtitle)
    parts["xl/styles.xml"] = st.render().encode("utf-8")
    parts["xl/worksheets/sheet2.xml"] = sheet_xml(S, prov_last).encode("utf-8")
    parts["xl/worksheets/_rels/sheet2.xml.rels"] = rels([("rId1", "drawing", "../drawings/drawing2.xml")]).encode()
    parts["xl/drawings/drawing2.xml"] = DRAWING.encode("utf-8")
    parts["xl/drawings/_rels/drawing2.xml.rels"] = rels(
        [("rId1", "image", "../media/image1.png"), ("rId2", "chart", "../charts/chart2.xml")]).encode()
    parts["xl/charts/chart2.xml"] = chart_xml(outlets).encode("utf-8")
    parts["xl/charts/_rels/chart2.xml.rels"] = rels([("rId1", "image", "../media/image2.png")]).encode()
    parts["xl/media/image2.png"] = basemap.read_bytes()

    ct = parts["[Content_Types].xml"].decode("utf-8")
    if "/xl/worksheets/sheet2.xml" not in ct:
        ct = ct.replace("</Types>",
                        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                        '<Override PartName="/xl/drawings/drawing2.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>'
                        '<Override PartName="/xl/charts/chart2.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/></Types>')
        parts["[Content_Types].xml"] = ct.encode("utf-8")

    wb = parts["xl/workbook.xml"].decode("utf-8")
    if f'name="{SHEET2}"' not in wb:
        wb = wb.replace("</sheets>", f'<sheet name="{SHEET2}" sheetId="2" r:id="rId9"/></sheets>', 1)
        parts["xl/workbook.xml"] = wb.encode("utf-8")
    wr = parts["xl/_rels/workbook.xml.rels"].decode("utf-8")
    if 'Id="rId9"' not in wr:
        wr = wr.replace("</Relationships>",
                        '<Relationship Id="rId9" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/></Relationships>')
        parts["xl/_rels/workbook.xml.rels"] = wr.encode("utf-8")

    app = parts["docProps/app.xml"].decode("utf-8")
    app = re.sub(r"<HeadingPairs>.*?</HeadingPairs>", "", app, flags=re.S)
    app = re.sub(r"<TitlesOfParts>.*?</TitlesOfParts>", "", app, flags=re.S)
    parts["docProps/app.xml"] = app.encode("utf-8")

    order = [n for n in parts if n == "[Content_Types].xml"] + [n for n in parts if n != "[Content_Types].xml"]
    with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in order:
            zout.writestr(n, parts[n])
    return outlets


if __name__ == "__main__":
    out = build(
        ROOT / "scratch_kh.json",
        "Own Product Win / Lose Map: R1-PTM6",
        "Own = CB LITE · CAMBODIA WATER 500ml · EXPREZ Can · WURKZ     |     Win = own movement beats the strongest competitor     |     SAMPLE GPS DATA",
    )
    print("built", DST, DST.stat().st_size, "bytes;", len(out), "sample outlets")
