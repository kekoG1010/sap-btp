#!/usr/bin/env python3
"""
Builds IST_L0.drawio (BTP Solution Diagram, L0) using the EXACT visual idioms
of the official editable-diagram-examples (SAP_Task_Center_L0.drawio etc.):

  - Each system = a draw.io GROUP containing an icon child whose `value` holds
    the formatted label. Label appears below via verticalLabelPosition=bottom.
  - 49×49 icons in 130×95 group blocks (icon-top + label-below pattern).
  - BTP base layer = blue rounded rect (arcSize=32) with embedded SAP BTP
    wordmark SVG and a white inner sub-area (arcSize=16).
  - Text uses the official font;face=arial;size=Xpx pattern in HTML, with
    text;html=1;resizable=0;points=[];autosize=1 cell style.
  - Connectors: endArrow=blockThin;bendable=1;rounded=0;strokeWidth=1.5.

Source: prompts/prompt_ist_diagram_L0.md.
"""

import re, json, html
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LIB  = REPO / "assets" / "shape-libraries-and-editable-presets" / "draw.io"
GENERIC_M = LIB / "20-03-generic-icons" / "sap-generic-icons-size-M-200302.xml"
BTP_M     = LIB / "20-02-99-sap-btp-service-icons-all" / "20-02-99-02-sap-btp-service-icons-all-size-M.xml"
ESSENTIALS = LIB / "essentials.xml"

# ----------------------------------------------------------------------------
# Library loading
# ----------------------------------------------------------------------------

def load_library(path):
    text = path.read_text()
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    m = re.search(r"<mxlibrary>(.*)</mxlibrary>", text, re.DOTALL)
    return json.loads(m.group(1))

def normalize_data_url(url):
    """mxgraph styles use ; as key separator, so the standard
    data:image/svg+xml;base64,... URL would break parsing — strip ;base64 (the
    base64 content is auto-detected by draw.io)."""
    return url.replace("data:image/svg+xml;base64,", "data:image/svg+xml,")

def get_icon(lib, title):
    for item in lib:
        if item.get("title") != title:
            continue
        if "data" in item:
            return normalize_data_url(item["data"])
        if "xml" in item:
            x = html.unescape(item["xml"])
            m = re.search(r'image=(data:image/svg\+xml[,;][^;"]+)', x)
            if m:
                return normalize_data_url(m.group(1))
    raise KeyError(f"icon not found: {title}")

generic_m = load_library(GENERIC_M)
btp_m     = load_library(BTP_M)
ess       = load_library(ESSENTIALS)

ICON = {
    "on_prem_sap":       get_icon(generic_m, "On-Premise SAP Size M"),
    "on_prem_legacy":    get_icon(generic_m, "On-Premise Highlight Size M"),
    "cpi":               get_icon(btp_m,     "32134-cloud-integration_sd"),
    "sac":               get_icon(btp_m,     "20061-sap-analytics-cloud_sd"),
    "cloud_sap":         get_icon(generic_m, "Cloud SAP Size M"),
    "web_sap":           get_icon(generic_m, "Web SAP Size M"),
    "documents_non_sap": get_icon(generic_m, "Documents Non-SAP Size M"),
    "cloud_non_sap":     get_icon(generic_m, "Cloud Non-SAP Size M"),
    "sync_non_sap":      get_icon(generic_m, "Synchronize Non-SAP-Size M"),
    "link_non_sap":      get_icon(generic_m, "Link Non-SAP Size M"),
    "inspect_non_sap":   get_icon(generic_m, "Inspect Non-SAP-Size M"),
}

# Extract SAP BTP wordmark from the "BTP base layer" library item
def extract_btp_wordmark():
    for item in ess:
        if item.get("title") == "BTP base layer":
            x = html.unescape(item["xml"])
            m = re.search(r'image=(data:image/svg\+xml,[^"]+?)(?=;[a-zA-Z]+=|")', x)
            return m.group(1) if m else None
    return None

BTP_WORDMARK = extract_btp_wordmark()

# ----------------------------------------------------------------------------
# Cell builder
# ----------------------------------------------------------------------------

cells = []
_id = [10]

def xa(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def next_id():
    rid = _id[0]
    _id[0] += 1
    return rid

def add(xml):
    cells.append(xml)

# Plain styled rectangle (used for zone backgrounds)
def rect(x, y, w, h, *, fill, stroke, dashed=False, arc=24, sw=1.5, parent=1):
    s = f"rounded=1;whiteSpace=wrap;html=1;strokeColor={stroke};fillColor={fill};arcSize={arc};absoluteArcSize=1;imageWidth=64;imageHeight=64;strokeWidth={sw};verticalAlign=top"
    if dashed:
        s += ";dashed=1;dashPattern=1 2"
    rid = next_id()
    add(f'<mxCell id="{rid}" value="" style="{xa(s)}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return rid

# Free-floating text label (zone titles, headings)
def text(x, y, value_html, *, w=200, h=30, parent=1, color="#1d2d3e", align="left"):
    s = f"text;html=1;align={align};verticalAlign=middle;resizable=0;points=[];autosize=1;strokeColor=none;fillColor=none;fontSize=12;fontColor={color};fontFamily=Arial"
    rid = next_id()
    add(f'<mxCell id="{rid}" value="{xa(value_html)}" style="{xa(s)}" vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return rid

# Group cell (container for system blocks)
def group(x, y, w, h, *, parent=1, extra_style=""):
    s = "group" + (";" + extra_style if extra_style else "")
    rid = next_id()
    add(f'<mxCell id="{rid}" value="" style="{xa(s)}" vertex="1" connectable="0" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    return rid

# ICON inside a group (with label baked into value, label appears below)
def icon_in_group(group_id, gw, name, subtitle, icon_key, *, icon_size=49, name_size=11, subtitle_size=9):
    icon_x = (gw - icon_size) / 2
    label_html = f'<font face="Arial" style="font-size: {name_size}px;"><b>{name}</b></font>'
    if subtitle:
        label_html += f'<br><font face="Arial" color="#556B82" style="font-size: {subtitle_size}px;">{subtitle}</font>'
    s = (
        f"shape=image;html=1;verticalLabelPosition=bottom;labelBackgroundColor=default;"
        f"verticalAlign=top;aspect=fixed;imageAspect=0;image={ICON[icon_key]};"
        f"strokeWidth=1.5;fontSize={name_size};fontFamily=Arial;fontColor=#1d2d3e;"
    )
    rid = next_id()
    add(f'<mxCell id="{rid}" value="{xa(label_html)}" style="{xa(s)}" vertex="1" parent="{group_id}"><mxGeometry x="{icon_x}" y="0" width="{icon_size}" height="{icon_size}" as="geometry"/></mxCell>')
    return rid

# Combined: a system block (group + icon child). Returns icon cell id (for edges)
def system_block(cx, cy, name, subtitle, icon_key, *, gw=130, gh=100, icon_size=49, parent=1):
    g = group(cx - gw // 2, cy - icon_size // 2, gw, gh, parent=parent)
    icon_id = icon_in_group(g, gw, name, subtitle, icon_key, icon_size=icon_size)
    return g, icon_id

# Generic edge — official styling
def edge(src, tgt, *, dashed=False, dotted=False, bidir=False, color="#475E75",
         exit_xy=None, entry_xy=None, ortho=True, label_text=None):
    s = ""
    if ortho:
        s += "edgeStyle=orthogonalEdgeStyle;orthogonalLoop=1;jettySize=auto;"
    s += "html=1;rounded=0;bendable=1;endArrow=blockThin;endFill=1;endSize=4;startSize=4;"
    s += "startArrow=blockThin;startFill=1;" if bidir else "startArrow=none;startFill=0;"
    if dashed: s += "dashed=1;dashPattern=8 4;"
    if dotted: s += "dashed=1;dashPattern=1 4;"
    s += f"strokeColor={color};strokeWidth=1.5;fontFamily=Arial;fontSize=10;fontColor=#1d2d3e;"
    if exit_xy:
        s += f"exitX={exit_xy[0]};exitY={exit_xy[1]};exitDx=0;exitDy=0;exitPerimeter=0;"
    if entry_xy:
        s += f"entryX={entry_xy[0]};entryY={entry_xy[1]};entryDx=0;entryDy=0;entryPerimeter=0;"
    rid = next_id()
    val = f' value="{xa(label_text)}"' if label_text else ""
    add(f'<mxCell id="{rid}"{val} style="{xa(s)}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry width="50" height="50" relative="1" as="geometry"/></mxCell>')
    return rid

# ============================================================================
# LAYOUT
# ============================================================================
# Compact A2-quer-ish canvas (1700×1080)
PAGE_W, PAGE_H = 1700, 1080

# ---- Title ----
text(40, 20,
     '<font color="#0070f2" face="arial" style="font-size: 18px;"><b>IST-Zustand der SAP CX-Integrationslandschaft (L0)</b></font>',
     w=900, h=28)
text(40, 50,
     '<font color="#556B82" face="arial" style="font-size: 11px;">Lapp Gruppe — Bachelorarbeit Abdul Kerim Kaya · Kapitel 4 · Stand 24.04.2026</font>',
     w=900, h=20)

# ---- Zone 1: On-Premise (top) ----
Z1_X, Z1_Y, Z1_W, Z1_H = 40, 90, 1240, 220
rect(Z1_X, Z1_Y, Z1_W, Z1_H, fill="#F5F6F7", stroke="#475E75", arc=24)
text(Z1_X + 18, Z1_Y + 12,
     '<font face="arial" style="font-size: 14px;"><b>On-Premise</b></font>',
     w=200, h=24, align="left")

# 3 systems horizontally inside Z1
ROW_Y = Z1_Y + 75
g_s4,   s4   = system_block(Z1_X + 240, ROW_Y, "SAP S/4HANA",  "ERP — Single Source of Truth", "on_prem_sap")
g_bw,   bw   = system_block(Z1_X + 620, ROW_Y, "SAP BW/4HANA", "Data Warehouse",                "on_prem_sap")
g_pipo, pipo = system_block(Z1_X + 1000, ROW_Y, "SAP PI/PO",    "Legacy-Middleware",            "on_prem_legacy")

# Tight orange dashed Legacy frame around the PI/PO group
ICON = ICON  # silence
LEGACY_X = Z1_X + 1000 - 65 - 6
LEGACY_Y = ROW_Y - 6
LEGACY_W = 130 + 12
LEGACY_H = 100 + 12
add(f'<mxCell id="{next_id()}" value="" style="{xa("rounded=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#C35500;strokeWidth=1.5;dashed=1;dashPattern=8 4;arcSize=10")}" vertex="1" parent="1"><mxGeometry x="{LEGACY_X}" y="{LEGACY_Y}" width="{LEGACY_W}" height="{LEGACY_H}" as="geometry"/></mxCell>')
text(LEGACY_X, LEGACY_Y - 22,
     '<font color="#C35500" face="arial" style="font-size: 10px;"><b>LEGACY · IN MIGRATION</b></font>',
     w=LEGACY_W, h=20, align="center")

# ---- Zone 2: SAP Cloud / BTP (middle, large) ----
Z2_X, Z2_Y, Z2_W, Z2_H = 40, 330, 1240, 480
rect(Z2_X, Z2_Y, Z2_W, Z2_H, fill="#EBF8FF", stroke="#0070F2", arc=32)

# SAP BTP wordmark image at top-left (68×19)
WORDMARK_X = Z2_X + 22
WORDMARK_Y = Z2_Y + 18
ws = f"shape=image;verticalLabelPosition=bottom;labelBackgroundColor=default;verticalAlign=top;aspect=fixed;imageAspect=0;image={BTP_WORDMARK};strokeWidth=1.5;"
add(f'<mxCell id="{next_id()}" value="" style="{xa(ws)}" vertex="1" parent="1"><mxGeometry x="{WORDMARK_X}" y="{WORDMARK_Y}" width="68" height="19" as="geometry"/></mxCell>')

# Inner white sub-area (alternating fill, arcSize=16) — gives the L0 example look
INNER_X = Z2_X + 24
INNER_Y = Z2_Y + 60
INNER_W = Z2_W - 48
INNER_H = Z2_H - 80
inner_style = "rounded=1;whiteSpace=wrap;html=1;strokeColor=#0070F2;strokeWidth=1.5;arcSize=16;fillColor=#FFFFFF;perimeterSpacing=0;absoluteArcSize=1;verticalAlign=top"
add(f'<mxCell id="{next_id()}" value="" style="{xa(inner_style)}" vertex="1" parent="1"><mxGeometry x="{INNER_X}" y="{INNER_Y}" width="{INNER_W}" height="{INNER_H}" as="geometry"/></mxCell>')

# 6 systems in 3 columns × 2 rows inside the inner area, CPI in center
COL_X = [INNER_X + 180, INNER_X + INNER_W // 2, INNER_X + INNER_W - 180]
ROW2_TOP = INNER_Y + 110
ROW2_BOT = INNER_Y + 270

g_c4c, c4c = system_block(COL_X[0], ROW2_TOP, "SAP Cloud for Customer",     "CRM-Hub",            "cloud_sap")
g_cdp, cdp = system_block(COL_X[0], ROW2_BOT, "SAP Customer Data Platform", "Profilanreicherung", "cloud_sap")

# CPI in center — slightly larger icon for hub emphasis
g_cpi, cpi = system_block(COL_X[1], (ROW2_TOP + ROW2_BOT) // 2,
                          "SAP Cloud Integration", "zentrale Middleware (CPI)",
                          "cpi", gw=160, gh=110, icon_size=64)

g_mc, mc = system_block(COL_X[1] - 90, ROW2_BOT + 40, "SAP Marketing Cloud", "Kampagnen / Leads", "cloud_sap")
g_cc, cc = system_block(COL_X[2], ROW2_TOP, "SAP Commerce Cloud",  "B2B-Shop",   "web_sap")
g_sac, sac = system_block(COL_X[2], ROW2_BOT, "SAP Analytics Cloud", "Dashboards (Mashup in C4C)", "sac")

# ---- Zone 3: Externe / Non-SAP (bottom) ----
Z3_X, Z3_Y, Z3_W, Z3_H = 40, 830, 1240, 200
rect(Z3_X, Z3_Y, Z3_W, Z3_H, fill="#FFFFFF", stroke="#475E75", dashed=True, arc=24)
text(Z3_X + 18, Z3_Y + 12,
     '<font face="arial" style="font-size: 14px;"><b>Externe / Non-SAP</b></font>',
     w=240, h=24, align="left")

EXT_Y = Z3_Y + 75
ext_xs = [Z3_X + 130, Z3_X + 320, Z3_X + 510, Z3_X + 700, Z3_X + 900, Z3_X + 1100]
g_rg,   rg    = system_block(ext_xs[0], EXT_Y, "Revenue Grid",       "", "sync_non_sap")
g_step, step  = system_block(ext_xs[1], EXT_Y, "Step (PIM)",         "", "documents_non_sap")
g_az,   azure = system_block(ext_xs[2], EXT_Y, "Azure Blob Storage", "", "cloud_non_sap")
g_dam,  dam   = system_block(ext_xs[3], EXT_Y, "DAM",                "", "documents_non_sap")
g_pay,  pay   = system_block(ext_xs[4], EXT_Y, "Payment Gateways",   "", "link_non_sap")
g_nice, nice  = system_block(ext_xs[5], EXT_Y, "NICE",               "", "inspect_non_sap")

# ============================================================================
# EDGES (two-hop CPI topology)
# ============================================================================
# Within Zone 1
edge(s4, bw,   dashed=True, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
edge(s4, pipo, bidir=True, dashed=True, color="#C35500", exit_xy=(1, 0.4), entry_xy=(0, 0.5))

# Hub: bidirectional CPI ↔ {S/4, C4C, CDP, MC, CC}
edge(s4,  cpi, bidir=True, exit_xy=(0.5, 1),   entry_xy=(0.3, 0))
edge(cpi, c4c, bidir=True, exit_xy=(0,   0.3), entry_xy=(1, 0.5))
edge(cpi, cdp, bidir=True, exit_xy=(0,   0.7), entry_xy=(1, 0.5))
edge(cpi, mc,  bidir=True, exit_xy=(0.3, 1),   entry_xy=(0.5, 0))
edge(cpi, cc,  bidir=True, exit_xy=(1,   0.3), entry_xy=(0, 0.5))

# Azure → CPI (PIM data path)
edge(azure, cpi, exit_xy=(0.5, 0), entry_xy=(0.7, 1))

# Direct external connections
edge(step, azure, exit_xy=(1, 0.5), entry_xy=(0, 0.5))
edge(cc, pay,  bidir=True, exit_xy=(0.4, 1), entry_xy=(0.5, 0))
edge(cc, dam,                exit_xy=(0.2, 1), entry_xy=(0.5, 0))
edge(cc, nice, bidir=True, exit_xy=(0.7, 1), entry_xy=(0.5, 0))
edge(c4c, rg,  bidir=True, exit_xy=(0.5, 1), entry_xy=(0.5, 0))

# Analytics Cloud → C4C: dotted (Mashup-Embedding, in same row, short arrow)
edge(sac, c4c, dotted=True, exit_xy=(0, 0.5), entry_xy=(0.5, 1))

# ============================================================================
# LEGEND (right column, outside zones)
# ============================================================================
LX, LY, LW, LH = 1300, 90, 360, 740
# Light grey legend background (matches official Legend element style)
legend_bg = "rounded=1;whiteSpace=wrap;html=1;strokeColor=none;fillColor=#F5F6F7;arcSize=16;absoluteArcSize=1;verticalAlign=top"
add(f'<mxCell id="{next_id()}" value="" style="{xa(legend_bg)}" vertex="1" parent="1"><mxGeometry x="{LX}" y="{LY}" width="{LW}" height="{LH}" as="geometry"/></mxCell>')
text(LX + 20, LY + 14,
     '<font face="arial" style="font-size: 14px;"><b>Legende</b></font>',
     w=200, h=24, align="left")

def legend_swatch(y_off, fill, stroke, dashed, name, dash_pattern="1 2"):
    style = f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;arcSize=8;absoluteArcSize=1"
    if dashed:
        style += f";dashed=1;dashPattern={dash_pattern}"
    add(f'<mxCell id="{next_id()}" value="" style="{xa(style)}" vertex="1" parent="1"><mxGeometry x="{LX+20}" y="{LY+y_off}" width="40" height="22" as="geometry"/></mxCell>')
    text(LX + 70, LY + y_off - 1,
         f'<font face="arial" style="font-size: 11px;">{name}</font>',
         w=270, h=24)

def legend_arrow(y_off, color, dashed, dotted, name, bidir=False):
    s = "html=1;endArrow=blockThin;endFill=1;endSize=4;startSize=4;bendable=1;rounded=0;"
    s += "startArrow=blockThin;startFill=1;" if bidir else "startArrow=none;startFill=0;"
    if dashed: s += "dashed=1;dashPattern=8 4;"
    if dotted: s += "dashed=1;dashPattern=1 4;"
    s += f"strokeColor={color};strokeWidth=1.5;"
    rid = next_id()
    x1, x2 = LX + 20, LX + 60
    yc = LY + y_off
    add(f'<mxCell id="{rid}" value="" style="{xa(s)}" edge="1" parent="1"><mxGeometry width="50" height="50" relative="1" as="geometry"><mxPoint x="{x1}" y="{yc}" as="sourcePoint"/><mxPoint x="{x2}" y="{yc}" as="targetPoint"/></mxGeometry></mxCell>')
    text(LX + 70, LY + y_off - 12,
         f'<font face="arial" style="font-size: 11px;">{name}</font>',
         w=270, h=24)

# Section: Zonen
text(LX + 20, LY + 50,
     '<font face="arial" color="#556B82" style="font-size: 11px;"><b>ZONEN</b></font>', w=200, h=20)
legend_swatch(78,  "#EBF8FF", "#0070F2", False, "SAP Cloud / BTP")
legend_swatch(118, "#F5F6F7", "#475E75", False, "On-Premise")
legend_swatch(158, "#FFFFFF", "#475E75", True,  "Externe / Non-SAP")
legend_swatch(198, "#F5F6F7", "#C35500", True,  "Legacy (in Migration)", dash_pattern="8 4")

# Section: Datenflüsse
text(LX + 20, LY + 248,
     '<font face="arial" color="#556B82" style="font-size: 11px;"><b>DATENFLÜSSE</b></font>', w=200, h=20)
legend_arrow(286, "#475E75", False, False, "Standardfluss")
legend_arrow(318, "#475E75", True,  False, "Batch / asynchron (z.B. ETL)")
legend_arrow(350, "#475E75", False, True,  "Optional / Mashup-Embedding")
legend_arrow(382, "#C35500", True,  False, "Legacy-Pfad (in Migration)", bidir=True)

# Section: Hinweis
text(LX + 20, LY + 432,
     '<font face="arial" color="#556B82" style="font-size: 11px;"><b>HINWEIS</b></font>', w=200, h=20)
text(LX + 20, LY + 460,
     '<font face="arial" color="#1d2d3e" style="font-size: 11px; line-height: 140%;">Pfeile zwischen <b>SAP Cloud Integration (CPI)</b> und den verbundenen Systemen sind <b>überwiegend bidirektional</b>. CPI ist die zentrale Drehscheibe aller Stammdaten- und Bewegungsdatenflüsse zwischen ERP, CRM, Commerce und externen Systemen.</font>',
     w=LW - 40, h=200)

# ============================================================================
# ASSEMBLE
# ============================================================================
out = []
out.append('<mxfile host="app.diagrams.net" agent="claude-build" version="24.7.5" type="device">')
out.append('  <diagram id="L0" name="IST L0">')
out.append(f'    <mxGraphModel dx="1422" dy="803" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{PAGE_W}" pageHeight="{PAGE_H}" math="0" shadow="0">')
out.append('      <root>')
out.append('        <mxCell id="0"/>')
out.append('        <mxCell id="1" parent="0"/>')
for c in cells:
    out.append("        " + c)
out.append('      </root>')
out.append('    </mxGraphModel>')
out.append('  </diagram>')
out.append('</mxfile>')

target = REPO / "diagrams" / "IST_L0.drawio"
target.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"wrote {target.relative_to(REPO)} ({target.stat().st_size/1024:.1f} KB, {len(cells)} cells)")
