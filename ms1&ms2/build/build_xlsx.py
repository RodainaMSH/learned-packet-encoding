"""Build the literature-screening workbook from the research/*.json files."""
import glob
import json
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "research")
OUT = os.path.join(ROOT, "Literature_Screening_AI_Network_Monitoring.xlsx")

GROUPS = {
    "screen_A_nids.json": "ML-based NIDS & Evaluation Methodology",
    "screen_B_foundation.json": "Traffic Foundation Models & Classification",
    "screen_C_innetwork.json": "In-Network ML & Telemetry",
    "screen_D_llmops.json": "LLMs / Agents for Network Operations",
    "screen_E_kpi_drift.json": "KPI Anomaly Detection, Forecasting & Drift",
    "screen_F_extra.json": "Prior Art for Our Contribution",
}

FONT = "Arial"
HDR_FILL = PatternFill("solid", fgColor="1F3A5F")
GRP_FILL = {
    "ML-based NIDS & Evaluation Methodology": "EAF1FB",
    "Traffic Foundation Models & Classification": "EEF7EE",
    "In-Network ML & Telemetry": "FFF4E5",
    "LLMs / Agents for Network Operations": "F3EEFA",
    "KPI Anomaly Detection, Forecasting & Drift": "E9F6F7",
    "Prior Art for Our Contribution": "FDECEC",
}
thin = Side(style="thin", color="C9CED6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def key(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())[:50]


def load():
    papers = {}
    for f in sorted(glob.glob(os.path.join(RES, "screen_*.json"))):
        g = GROUPS.get(os.path.basename(f), "Other")
        for p in json.load(open(f)):
            k = key(p["title"])
            if k in papers:
                if g not in papers[k]["groups"]:
                    papers[k]["groups"].append(g)
                continue
            p["groups"] = [g]
            papers[k] = p
    order = list(GROUPS.values())
    rows = sorted(papers.values(), key=lambda p: (order.index(p["groups"][0]) if p["groups"][0] in order else 99, -int(p["year"]), p["title"]))
    return rows


def code_short(s):
    s = s or "Not verified"
    for k in ["Open source", "Partial", "Not released", "Not verified"]:
        if s.startswith(k):
            return "Partial (artifacts only)" if k == "Partial" else k
    return s


def status_short(s):
    return s.split(" (")[0] if s else "Not verified"


def main():
    rows = load()
    wb = Workbook()
    ws = wb.active
    ws.title = "Screening"
    headers = [
        "Paper Name", "Paper Link", "status", "year", "code status", "github repo",
        "Mechanism Summary", "Research Question", "Research Gap (left open)", "Results & Key Metrics",
        "#", "Sub-area", "Authors", "Venue", "Datasets", "Publication detail", "Verified from",
    ]
    widths = [42, 34, 13, 7, 15, 34, 60, 42, 55, 55, 5, 28, 22, 24, 34, 30, 34]
    ws.append(headers)
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=i)
        c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        c.fill = HDR_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        c.border = BORDER
        ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    ws.row_dimensions[1].height = 32

    for n, p in enumerate(rows, 1):
        repo = p.get("github_repo") or "N/A"
        vals = [
            p["title"], p["link"], status_short(p.get("status")), int(p["year"]),
            code_short(p.get("code_status")), repo,
            p.get("mechanism_summary", ""), p.get("research_question", ""),
            p.get("research_gap", ""), p.get("results_key_metrics", ""),
            n, " / ".join(p["groups"]), p.get("authors", ""), p.get("venue", ""),
            ", ".join(p.get("datasets", []) or []), p.get("status", ""),
            p.get("verified_from", "") if isinstance(p.get("verified_from"), str) else "; ".join(p.get("verified_from") or []),
        ]
        ws.append(vals)
        r = ws.max_row
        fill = PatternFill("solid", fgColor=GRP_FILL.get(p["groups"][0], "FFFFFF"))
        for i in range(1, len(headers) + 1):
            c = ws.cell(row=r, column=i)
            c.font = Font(name=FONT, size=9)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDER
            if i in (1, 11, 12):
                c.fill = fill
        ws.cell(row=r, column=1).font = Font(name=FONT, size=9, bold=True)
        for col in (2, 6):
            v = ws.cell(row=r, column=col).value
            if isinstance(v, str) and v.startswith("http"):
                ws.cell(row=r, column=col).hyperlink = v
                ws.cell(row=r, column=col).font = Font(name=FONT, size=9, color="1F5FBF", underline="single")
        for col in (3, 4, 5, 11):
            ws.cell(row=r, column=col).alignment = Alignment(wrap_text=True, vertical="top", horizontal="center")
    last = ws.max_row
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{last}"
    dv = DataValidation(type="list", formula1='"Open source,Partial (artifacts only),Not released,Not verified"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"E2:E{last}")

    # ---- Summary sheet (formulas) ----
    sm = wb.create_sheet("Summary")
    sm["A1"] = "Screening summary (live formulas over the Screening sheet)"
    sm["A1"].font = Font(name=FONT, bold=True, size=13)
    sm.append([])
    sm.append(["Sub-area", "Papers", "Open source", "Published", "Preprint", "2024–2026"])
    for c in sm[3]:
        c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        c.fill = HDR_FILL
        c.border = BORDER
    rng = lambda col: f"Screening!${col}$2:${col}${last}"
    groups_present = [g for g in GROUPS.values() if any(g in p["groups"] for p in rows)]
    start = 4
    for i, g in enumerate(groups_present):
        r = start + i
        crit = f'"*{g}*"'
        sm.cell(row=r, column=1, value=g)
        sm.cell(row=r, column=2, value=f"=COUNTIF({rng('L')},{crit})")
        sm.cell(row=r, column=3, value=f'=COUNTIFS({rng("L")},{crit},{rng("E")},"Open source")')
        sm.cell(row=r, column=4, value=f'=COUNTIFS({rng("L")},{crit},{rng("C")},"Published")+COUNTIFS({rng("L")},{crit},{rng("C")},"Accepted")')
        sm.cell(row=r, column=5, value=f'=COUNTIFS({rng("L")},{crit},{rng("C")},"Preprint")')
        sm.cell(row=r, column=6, value=f'=COUNTIFS({rng("L")},{crit},{rng("D")},">=2024")')
    tr = start + len(groups_present)
    sm.cell(row=tr, column=1, value="Total unique papers")
    sm.cell(row=tr, column=2, value=f"=COUNTA({rng('A')})")
    sm.cell(row=tr, column=3, value=f'=COUNTIF({rng("E")},"Open source")')
    sm.cell(row=tr, column=4, value=f'=COUNTIF({rng("C")},"Published")+COUNTIF({rng("C")},"Accepted")')
    sm.cell(row=tr, column=5, value=f'=COUNTIF({rng("C")},"Preprint")')
    sm.cell(row=tr, column=6, value=f'=COUNTIF({rng("D")},">=2024")')
    for r in range(start, tr + 1):
        for c in range(1, 7):
            cell = sm.cell(row=r, column=c)
            cell.font = Font(name=FONT, size=10, bold=(r == tr))
            cell.border = BORDER
    sm.cell(row=tr + 2, column=1, value="Note: papers that belong to two sub-areas are counted in both rows, so sub-area rows can sum to more than the total.").font = Font(name=FONT, size=9, italic=True)
    sm.cell(row=tr + 3, column=1, value="Status: Published = peer-reviewed venue; Accepted = accepted, not yet in proceedings; Preprint = arXiv only. Code status 'Not verified' = no official repository could be confirmed.").font = Font(name=FONT, size=9, italic=True)
    sm.column_dimensions["A"].width = 46
    for col in "BCDEF":
        sm.column_dimensions[col].width = 13

    # ---- optional extra sheets ----
    extra = os.path.join(RES, "extra_sheets.json")
    if os.path.exists(extra):
        for sheet in json.load(open(extra)):
            xs = wb.create_sheet(sheet["name"])
            xs.append(sheet["headers"])
            for c in xs[1]:
                c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
                c.fill = HDR_FILL
                c.alignment = Alignment(wrap_text=True, vertical="center")
                c.border = BORDER
            for row in sheet["rows"]:
                xs.append(row)
            for row in xs.iter_rows(min_row=2):
                for c in row:
                    c.font = Font(name=FONT, size=9, bold=bool(isinstance(c.value, str) and c.column == 1))
                    c.alignment = Alignment(wrap_text=True, vertical="top")
                    c.border = BORDER
            for i, w in enumerate(sheet.get("widths", []), 1):
                xs.column_dimensions[get_column_letter(i)].width = w
            xs.freeze_panes = "B2"

    wb.save(OUT)
    print(f"wrote {OUT} with {len(rows)} papers")


if __name__ == "__main__":
    main()
