"""Build results/ms3_first_results/MS3_explained_A_to_Z.pdf: the whole experiment (steps 1-6) and its
results, in plain words. Numbers are read from the result files where possible.
Needs reportlab and pandas: <python with reportlab> -I build_explainer_pdf.py"""
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

EXP = Path(__file__).resolve().parent.parent
RES = EXP / "results"
OUT = RES / "ms3_first_results" / "MS3_explained_A_to_Z.pdf"
FIG = RES / "ms3_first_results" / "figures"

FONTS = Path("/System/Library/Fonts/Supplemental")
pdfmetrics.registerFont(TTFont("Body", str(FONTS / "Arial Unicode.ttf")))
pdfmetrics.registerFont(TTFont("Bold", str(FONTS / "Arial Bold.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold", italic="Body", boldItalic="Bold")

INK, INK2, LINE = colors.HexColor("#1a1a1a"), colors.HexColor("#555555"), colors.HexColor("#cccccc")
ORANGE, BLUE = colors.HexColor("#c4561a"), colors.HexColor("#1d5fae")
BOXBG, HEADBG = colors.HexColor("#f2f5fa"), colors.HexColor("#e6ebf2")

st = {
    "title": ParagraphStyle("title", fontName="Bold", fontSize=22, leading=27, textColor=INK, alignment=TA_CENTER),
    "sub": ParagraphStyle("sub", fontName="Body", fontSize=12, leading=16, textColor=INK2, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", fontName="Bold", fontSize=16, leading=20, textColor=BLUE, spaceBefore=6, spaceAfter=8,
                         keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="Bold", fontSize=12, leading=15, textColor=INK, spaceBefore=10, spaceAfter=4,
                         keepWithNext=1),
    "p": ParagraphStyle("p", fontName="Body", fontSize=10.2, leading=14.2, textColor=INK, spaceAfter=6),
    "li": ParagraphStyle("li", fontName="Body", fontSize=10.2, leading=14.2, textColor=INK, leftIndent=14,
                         bulletIndent=3, spaceAfter=3),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8.8, leading=11.2, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Bold", fontSize=8.8, leading=11.2, textColor=INK),
    "box": ParagraphStyle("box", fontName="Body", fontSize=10.2, leading=14.2, textColor=INK),
    "cap": ParagraphStyle("cap", fontName="Body", fontSize=8.8, leading=11.5, textColor=INK2, spaceAfter=8),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=9, leading=12, textColor=INK),
}

story = []
P = lambda text, s="p": story.append(Paragraph(text, st[s]))
H1 = lambda text: story.extend([CondPageBreak(7 * cm), Paragraph(text, st["h1"])])
H2 = lambda text: story.append(Paragraph(text, st["h2"]))
GAP = lambda h=6: story.append(Spacer(1, h))


def bullets(items):
    for it in items:
        story.append(Paragraph(it, st["li"], bulletText="•"))
    GAP(4)


def box(text, title=None):
    content = []
    if title:
        content.append([Paragraph(f"<b>{title}</b>", st["box"])])
    content.append([Paragraph(text, st["box"])])
    t = Table(content, colWidths=[16.4 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BOXBG),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, BLUE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story.append(t)
    GAP(8)


def table(rows, widths, bold_cols=(), caption=None):
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(c), st["cellb"] if (i == 0 or j in bold_cols) else st["cell"])
                     for j, c in enumerate(r)])
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), HEADBG), ("GRID", (0, 0), (-1, -1), 0.5, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    block = [t]
    if caption:
        block.append(Spacer(1, 3))
        block.append(Paragraph(caption, st["cap"]))
    else:
        block.append(Spacer(1, 8))
    story.append(KeepTogether(block))


def f(x):  # thousands separator
    return f"{x:,}"


def r(x):  # round half up, like a mark
    return int(x + 0.5)


# ---------------- numbers from the result files ----------------
S4 = pd.read_csv(RES / "step4_sampling" / "all_scores.csv")
S5 = pd.read_csv(RES / "step5_encoding" / "all_scores.csv")
ALLM = pd.read_csv(RES / "ms3_first_results" / "tables" / "simple_table_all_metrics.csv")
TOTAL = {"Bot": 353, "PortScan": 47534, "DDoS": 8387}
N_NORMAL = 57585
CAUGHT = {  # Table B of simple_tables.md (Random Forest, connections caught)
    ("today", 10): (174, 9054, 6517), ("ours", 10): (296, 47176, 8346),
    ("today", 100): (38, 1005, 1547), ("ours", 100): (207, 47084, 8326),
    ("today", 1000): (2, 92, 163), ("ours", 1000): (119, 47187, 8320),
}
ALARMS = {  # Table C: alarms raised, of these real attacks, of these normal
    ("today", 10): (23458, 15745, 7713), ("ours", 10): (62479, 55818, 6661),
    ("today", 100): (4523, 2590, 1933), ("ours", 100): (63155, 55617, 7538),
    ("today", 1000): (693, 257, 436), ("ours", 1000): (73929, 55626, 18303),
}
for k, (a, real, norm) in ALARMS.items():
    assert a == real + norm and real == sum(CAUGHT[k]), k
for (m, n), c in CAUGHT.items():
    src = S4[(S4.N == n) & (S4.model == "RandomForest")] if m == "today" else \
        S5[(S5.N == n) & (S5.model == "RandomForest") & (S5.record == "49B")]
    for att, cnt in zip(TOTAL, c):
        assert abs(src[f"{att}_caught_conn"].iloc[0] - cnt / TOTAL[att]) < 1e-3, (m, n, att)


def recall(k):
    return sum(c / t for c, t in zip(CAUGHT[k], TOTAL.values())) / 3 * 100


def prec(k):
    return ALARMS[k][1] / ALARMS[k][0] * 100


def auprc_types(m, n):
    src = S4[(S4.N == n) & (S4.model == "RandomForest")] if m == "today" else \
        S5[(S5.N == n) & (S5.model == "RandomForest") & (S5.record == "49B")]
    return [src[f"conn_auprc_{a}"].iloc[0] * 100 for a in TOTAL]


# ======================= TITLE =======================
story.append(Spacer(1, 3.2 * cm))
P("MS3 explained from A to Z", "title")
GAP(10)
P("Beyond 1-in-N: A Learned Packet Encoding for Attack Detection from Router Telemetry", "sub")
GAP(6)
P("Youssef Araby and Rodaina Hebishy, Nile University", "sub")
GAP(30)
box("This document walks through the whole experiment in order: the data, today's method, our method, "
    "how every number is scored, the results, what they mean, the problems we met and what is left for MS4. "
    "Every number comes from the result files in <b>experiment/results/</b>. "
    "Part D shows, step by step, how the 'out of 100' numbers in the figures are calculated.",
    "What this document is")
GAP(10)
table([["Part", "What it covers"],
       ["0", "The big idea in one page, and the words we use"],
       ["A", "The data (steps 1, 2, 3): one day of real traffic, every packet labelled"],
       ["B", "Today's method (step 4): keep 1 packet in N"],
       ["C", "Our method (step 5): keep every packet, add it into a few shared summaries"],
       ["D", "How we score: the 5 metrics and how each 'out of 100' is worked out"],
       ["E", "The results (step 6): figures and tables"],
       ["F", "What the results mean, and what is still uncertain"],
       ["G", "Problems we met and how we fixed them"],
       ["H", "Plan before MS4"],
       ["I", "Where every file is, and how to run everything again"]],
      [1.6, 14.8])
story.append(PageBreak())

# ======================= PART 0 =======================
H1("Part 0. The big idea in one page")
P("A router carries millions of packets. An AI detector somewhere else wants to know: <b>is any of this traffic "
  "an attack?</b> The router cannot send every packet to the detector (far too much). So every 5 seconds it "
  "sends a <b>small report</b>. The question is what to put in that small report.")
table([["", "Today's method (1-in-N sampling)", "Our method (learned encoding)"],
       ["What the router does", "Keeps only 1 packet in N (for example 1 in 100) and throws the rest away",
        "Keeps <b>every</b> packet: each packet adds a few numbers into one of a few shared summaries"],
       ["What it sends every 5 s", "One record per connection that had a kept packet: 8 counters",
        "A fixed number of shared summaries: 8 numbers + a count each"],
       ["Weak point", "Attacks whose packets were all thrown away are never seen",
        "Several connections share one summary, so normal traffic can be mixed with an attack"]],
      [3.4, 6.5, 6.5])
P("<b>The fair test:</b> both methods get <b>exactly the same report size</b> (bytes every 5 s). Then the same AI "
  "detectors read each report. Whoever lets the detector catch more attacks, with fewer false alarms, wins.")
H2("Words used in this document")
table([["Word", "Plain meaning"],
       ["Packet", "One small piece of data travelling through the network"],
       ["Connection", "All packets between the same two computers and the same two doors (ports), with the "
                      "same protocol. Written as source address:port → destination address:port"],
       ["Window", "A 5-second slice of time. The router sends one report per window"],
       ["Report", "What the router sends every 5 s. Today: records. Ours: shared summaries"],
       ["Record / shared summary", "One line of numbers in the report"],
       ["Detector", "The AI model that reads a record and says 'normal' or which attack"],
       ["Train / test", "70% of connections teach the detector; the other 30% (never seen before) grade it"],
       ["Caught", "An attack connection the detector flagged as an attack"],
       ["Vanished", "An attack connection that never appears in any report, so it can never be caught"],
       ["False alarm", "A normal connection the detector wrongly flagged as an attack"]],
      [3.6, 12.8])
story.append(PageBreak())

# ======================= PART A =======================
H1("Part A. The data (steps 1, 2 and 3)")
H2("Step 1: get one real day of traffic (01_get_data.py)")
P("We use <b>CIC-IDS2017</b>, a public dataset from the Canadian Institute for Cybersecurity. We take "
  "<b>Friday, 7 July 2017</b>: one file with every packet of the day, and a labels file that says which "
  "connections were attacks. We checked both files with the fingerprints (MD5) the authors published: both are complete.")
table([["Fact", "Value"],
       ["Packets in the file", "9,997,874 (8.51 GB, 8.05 hours of traffic)"],
       ["Connections in the labels file", "703,245"],
       ["Normal (BENIGN)", "414,322 connections (58.9%)"],
       ["PortScan", "158,930 (22.6%)"], ["DDoS", "128,027 (18.2%)"], ["Bot", "1,966 (0.3%)"]],
      [6, 10.4])
H2("The 4 kinds of traffic")
table([["Class", "What it is, simply", "What it looks like in packets"],
       ["Normal", "People browsing, downloading, email", "Mostly ACK packets, many large ones (downloads)"],
       ["Bot", "Infected computers quietly talking to their controller (205.174.165.73)",
        "Few, small, regular packets. The rarest and hardest class"],
       ["PortScan", "An attacker knocking on many doors to see which are open",
        "Tiny packets, about half SYN ('hello?'), half replies like RST ('closed')"],
       ["DDoS", "Many requests flooding one server to make it fall over",
        "Mostly small, fast ACK packets, some SYN, all to 192.168.10.50"]],
      [2.2, 6.6, 7.6])
H2("Step 2: read every packet (02_parse_packets.py)")
P("For each packet we keep only three things: <b>WHO</b> (addresses, ports, protocol), <b>WHAT KIND</b> "
  "(size, TCP flags) and <b>WHEN</b> (time, and the gap since that connection's previous packet). "
  "We drop packets that are not IPv4 TCP/UDP, and copies made by the recording setup.")
bullets(["Packets kept: <b>9,507,152</b> (95.1%). Removed: 82,194 not IPv4, 1,144 not TCP/UDP, 196 fragments, "
         "407,188 recording copies.",
         "Connections: <b>396,924</b> (both directions of a conversation count as one connection).",
         "Typical packet: 60 bytes; typical gap: 0.16 ms."])
H2("Step 3: give every packet a label (03_label.py)")
P("Each packet gets the label of its connection from the labels file. Every packet gets exactly one of the "
  "labels below, so the shares add up to 100%.")
table([["Label", "Packets", "Share"],
       ["Normal", "8,052,540", "84.70%"], ["Bot", "12,853", "0.14%"], ["PortScan", "320,934", "3.38%"],
       ["DDoS", "1,120,347", "11.78%"], ["Unknown (not found in the labels file)", "478", "0.01%"],
       ["<b>Total</b>", "<b>9,507,152</b>", "<b>100%</b>"]],
      [7, 4.5, 4.9])
box("When the same connection had different labels in the same minute, we do not guess: its packets are also "
    "marked <b>uncertain</b>. That is <b>308,345</b> packets (3.24%). They are already counted in the rows above; "
    "'uncertain' is an extra mark, not a fifth label. Uncertain packets are still used, but they never decide "
    "whether a record is an attack.", "Uncertain packets")
P("Sanity check: the attack times in our labels match the schedule the dataset authors published "
  "(for example DDoS 15:56 to 16:16).")
H2("The test connections (the same for every method)")
P("We split by <b>connection</b> (random, seed 42): 70% for training, 30% for testing. A connection is never in both. "
  "The test set has <b>57,585 normal, 353 Bot, 47,534 PortScan and 8,387 DDoS</b> connections "
  "(56,274 attack connections). <b>These four numbers are the 'total' in every 'out of 100' below.</b>")
GAP(10)

# ======================= PART B =======================
H1("Part B. Today's method: keep 1 packet in N (step 4)")
P("This is what routers do today (sFlow / NetFlow sampling). <b>04_sampling_baseline.py</b> does it for "
  "N = 1 (keep all, a reference), 10, 100 and 1000.")
table([["Step", "What happens"],
       ["1. Sample", "Keep each packet with chance 1 in N, throw the rest away (like the router)"],
       ["2. Window", "Cut time into 5-second windows"],
       ["3. Record", "One record per connection per window, built only from the KEPT packets: 8 counters = "
                     "packets, bytes, SYN, ACK, FIN, RST, PSH, duration. Plus a 13-byte key (who). "
                     "Size: 13 + 8 × 4 = <b>45 bytes</b>"],
       ["4. Label", "A record is an attack if any of its packets is an attack"],
       ["5. Detect", "Train 3 detectors on the training records: Random Forest (main), Gradient Boosting, "
                     "small neural network. They see the counters only, never addresses or ports, so they "
                     "cannot just memorise the attacker's address"],
       ["6. Score", "On the test connections (Part D)"]],
      [2.4, 14])
H2("The report size this gives (this becomes the budget for our method)")
table([["N (keep 1 in N)", "Packets kept", "Records per 5 s (average)", "Bytes per 5 s"],
       ["1 (all)", "9,507,152", "170", "7,665"], ["10", "950,606", "53", "2,378"],
       ["100", "94,962", "8", "372"], ["1000", "9,453", "1", "46"]],
      [3.6, 4, 4.6, 4.2])
H2("The problem: attacks vanish")
P("If none of a connection's packets is kept, that connection is simply not in any report. The detector cannot "
  "catch what it never sees. Most attack connections are short, so they vanish quickly:")
table([["N", "Bot vanished", "PortScan vanished", "DDoS vanished"],
       ["1", "0%", "0%", "0%"], ["10", "40.8%", "80.9%", "20.7%"],
       ["100", "88.7%", "97.9%", "80.6%"], ["1000", "99.4%", "99.8%", "98.1%"]],
      [3, 4.4, 4.6, 4.4],
      caption="Share of test attack connections with no kept packet. Example: at N = 100, 97.9 of every 100 "
              "PortScan connections never reach the detector.")
box("Why not just use N = 1 (keep everything)? Because the report would be too big: at N = 1 the report is "
    "7,665 bytes every 5 s for this small network, and a real router carries thousands of times more traffic. "
    "Sampling exists because the report must stay small. Our question is: <b>with the same small report, "
    "can we do better than throwing packets away?</b>")

# ======================= PART C =======================
H1("Part C. Our method: keep every packet, add it into a few shared summaries (step 5)")
P("<b>05_encoding.py</b>. The router keeps a few shared summaries (S of them). Each summary is a row of "
  "8 numbers plus a count. For every packet the router does three cheap things:")
table([["", "Question", "How", "Real example from the run"],
       ["1", "WHICH summary?", "Take the connection's WHO (addresses, ports, protocol), compute a standard "
                               "checksum (CRC32), divide by S, keep the remainder",
        "10.0.0.5:51000 → 93.184.216.34:443 TCP: CRC32 = 2,973,319,066; with S = 100 the remainder is <b>66</b>, "
        "so slot 66"],
       ["2", "WHAT KIND of packet?", "Look at 3 things: size, gap, flag (table below) → one of 18 kinds",
        "a 60-byte SYN, first of its connection → small · long · SYN"],
       ["3", "ADD", "Look up that kind's row of 8 numbers in the code table and add it into the summary; count + 1",
        "summary = summary + row of 'small · long · SYN'"]],
      [0.6, 2.8, 6.3, 6.7])
H2("The 18 kinds of packet")
table([["Feature", "Choices"],
       ["Size", "small (≤ 100 bytes) · medium (≤ 1000 bytes) · large (> 1000 bytes)"],
       ["Gap", "short (< 0.1 s since the connection's previous packet) · long (longer, or the first packet)"],
       ["Flag", "SYN (SYN set) · ACK (ACK set, no SYN, no RST) · other (RST, UDP, no flags)"]],
      [2.4, 14], caption="3 sizes × 2 gaps × 3 flags = 18 kinds. Example: PortScan packets are 49.5% "
                         "'small · short · other' and 49.6% 'small · long · SYN'; normal packets are mostly "
                         "'small · short · ACK' (40.9%) and 'large · short · ACK' (38.8%).")
H2("The code table and the running sum, with one example")
P("The <b>code table</b> has one row of 8 numbers for each of the 18 kinds. A summary is simply the sum of the "
  "rows of all packets that landed in it. Example (illustrative numbers, to show the adding):")
table([["", "8 numbers", "count"],
       ["Row for SYN", "9, 0, 0, 1, 0, 0, 0, 0", ""],
       ["Row for small ACK", "0, 1, 0, 0, 2, 0, 0, 0", ""],
       ["Row for large ACK", "0, 0, 5, 0, 0, 1, 0, 0", ""],
       ["A normal web visit: 1 SYN + 50 small ACK + 49 large ACK",
        "1×SYN + 50×small ACK + 49×large ACK = <b>9, 50, 245, 1, 100, 49, 0, 0</b>", "<b>100</b>"]],
      [5.6, 8.8, 2])
P("We checked in the run that adding packets one by one gives exactly the same summary as counting the kinds "
  "first and multiplying by the table (window 0, slot 7: both give 0.16, −0.02, −0.35, 1.37, −2.81, 1.29, 0.16, −0.26).")
H2("Where the numbers in the code table come from (learning)")
P("The table is <b>learned once, before use</b>, on the training traffic: the table and a small neural network "
  "(9 → 32 → 16 → 4) are trained together (20 rounds, Adam, learning rate 0.01) so that the summaries make "
  "attacks easy to tell apart. Then the table is <b>frozen</b> and given to the router. "
  "The router never learns anything; it only looks up a row and adds. Learned tables are saved in "
  "<b>results/step5_encoding/code_tables.csv</b>.")
H2("Same report size as today's method")
P("We choose S (how many shared summaries) so that the report has the same bytes as sampling. "
  "One summary = 13-byte key + 9 numbers × 4 bytes = <b>49 bytes</b>. We also tried a smaller "
  "<b>18-byte</b> summary (9 numbers × 2 bytes, no key, because the slot position already says which one it is).")
table([["N (today)", "Today's bytes per 5 s", "Our S (49 B)", "Our bytes (49 B)", "Our S (18 B)", "Our bytes (18 B)"],
       ["1", "7,665", "156", "7,644", "425", "7,650"], ["10", "2,378", "49", "2,401", "132", "2,376"],
       ["100", "372", "8", "392", "20", "360"], ["1000", "46", "1", "49", "2", "36"]],
      [2.3, 3.2, 2.5, 2.8, 2.6, 3])
H2("Labels and detectors")
bullets(["One record = one summary in one 5-s window. It is labelled 'attack' if any certain packet in it is an "
         "attack. Uncertain packets are still added to the sum, but they do not decide the label.",
         "The same 3 detectors as step 4 (imported from step 4) read the 9 numbers (8 + count). "
         "Same rule: no addresses or ports.",
         "No packet is ever thrown away, so <b>no attack connection ever vanishes</b> (0% at every size)."])
H2("The price: sharing (collisions)")
P("With few summaries, many connections land in the same one. That is why our method can raise false alarms: "
  "a normal connection sharing a summary with an attack gets flagged together with it.")
table([["S (49 B)", "Connections per used summary", "Connections alone in their summary",
         "Attack connections sharing with normal ones"],
       ["156", "7.1", "21.2%", "61.0%"], ["49", "20.4", "6.2%", "89.4%"],
       ["8", "119.6", "0.3%", "100%"], ["1", "952.0", "0%", "100%"]],
      [2.4, 4.4, 4.6, 5])
story.append(PageBreak())

# ======================= PART D =======================
H1("Part D. How we score: the 5 metrics, and how every 'out of 100' is calculated")
P("MS2 promised five metrics: recall, precision, F1, false-alarm rate and AUPRC. We score each "
  "<b>test connection</b>: the detector reads every record that holds the connection, and the connection is "
  "<b>flagged</b> if any of those records is called an attack. All examples on these pages use the Random Forest "
  "detector and the middle-to-large report (today N = 10 vs ours with 49 shared summaries, both about 2,400 bytes per 5 s).")

H2("1. Recall: out of 100 attacks, how many were caught?")
P("<b>Step 1.</b> For each attack type separately: caught ÷ total × 100 (like an exam mark).")
td, ou = CAUGHT[("today", 10)], CAUGHT[("ours", 10)]
rows = [["Attack type", "Total in test", "Today: caught", "Today: out of 100", "Ours: caught", "Ours: out of 100"]]
for i, a in enumerate(TOTAL):
    rows.append([a, f(TOTAL[a]), f(td[i]), f"{f(td[i])} ÷ {f(TOTAL[a])} × 100 = <b>{td[i] / TOTAL[a] * 100:.1f}</b>",
                 f(ou[i]), f"{f(ou[i])} ÷ {f(TOTAL[a])} × 100 = <b>{ou[i] / TOTAL[a] * 100:.1f}</b>"])
table(rows, [2.1, 2, 2, 3.8, 2.3, 4.2])
tvals = [td[i] / TOTAL[a] * 100 for i, a in enumerate(TOTAL)]
ovals = [ou[i] / TOTAL[a] * 100 for i, a in enumerate(TOTAL)]
P("<b>Step 2.</b> Average the three marks, so each attack type gets an equal vote:")
box(f"Today: ({tvals[0]:.1f} + {tvals[1]:.1f} + {tvals[2]:.1f}) ÷ 3 = {sum(tvals) / 3:.1f} → <b>{r(sum(tvals) / 3)} out of 100</b><br/>"
    f"Ours: ({ovals[0]:.1f} + {ovals[1]:.1f} + {ovals[2]:.1f}) ÷ 3 = {sum(ovals) / 3:.1f} → <b>{r(sum(ovals) / 3)} out of 100</b>",
    "The recall bar in the figure")
pooled = sum(td) / sum(TOTAL.values()) * 100
P(f"<b>Why the average, and not 'all caught ÷ all attacks'?</b> PortScan has {f(TOTAL['PortScan'])} of the "
  f"{f(sum(TOTAL.values()))} test attacks (84%). If we pooled them, PortScan would decide the number alone and Bot "
  f"({TOTAL['Bot']} connections) would count for almost nothing. Pooled, today's recall would be "
  f"{f(sum(td))} ÷ {f(sum(TOTAL.values()))} × 100 = {pooled:.1f}. Both numbers are in the files: the pooled one "
  f"is in the detailed Table 2 (0.280), the average is in the simple tables and figures.")
H2("The same calculation for every report size (Random Forest)")
rows = [["Report size", "Method", "Bot", "PortScan", "DDoS", "Average = recall"]]
names = {10: ("2,378 B", "keeps 1 in 10", "49 shared summaries"), 100: ("372 B", "keeps 1 in 100", "8 shared summaries"),
         1000: ("46 B", "keeps 1 in 1000", "1 shared summary")}
for n in (10, 100, 1000):
    for m in ("today", "ours"):
        c = CAUGHT[(m, n)]
        cells = [f"{f(c[i])} of {f(TOTAL[a])} = {c[i] / TOTAL[a] * 100:.1f}" for i, a in enumerate(TOTAL)]
        how = ("Today: " + names[n][1]) if m == "today" else ("Ours: " + names[n][2])
        rows.append([names[n][0], how] + cells + [f"<b>{recall((m, n)):.1f} → {r(recall((m, n)))}</b>"])
table(rows, [1.8, 3.4, 2.7, 3.4, 2.9, 2.2],
      caption="Today's method falls because the attacks vanish (Part B). Ours keeps PortScan and DDoS at about 99; "
              "only Bot drops when there are very few summaries, because its few small packets are drowned "
              "in the normal traffic that shares the same summary.")
story.append(PageBreak())

H2("2. Precision: out of 100 alarms, how many were real attacks?")
a, real, norm = ALARMS[("today", 10)]
a2, real2, norm2 = ALARMS[("ours", 10)]
P("Count every connection the detector flagged (alarms), then check how many of them really were attacks.")
box(f"Today (keep 1 in 10): {f(a)} alarms = {f(real)} real attacks + {f(norm)} normal. "
    f"{f(real)} ÷ {f(a)} × 100 = {prec(('today', 10)):.1f} → <b>{r(prec(('today', 10)))}</b><br/>"
    f"Ours (49 shared summaries): {f(a2)} alarms = {f(real2)} real attacks + {f(norm2)} normal. "
    f"{f(real2)} ÷ {f(a2)} × 100 = {prec(('ours', 10)):.1f} → <b>{r(prec(('ours', 10)))}</b>",
    "The precision bar")
P(f"Check: the real attacks among the alarms are exactly the caught connections from the recall table "
  f"({f(td[0])} + {f(td[1])} + {f(td[2])} = {f(real)}). Here we count all attacks together, because "
  f"an alarm is either right or wrong, whatever the attack type.")

H2("3. F1: recall and precision in one number")
R1, P1 = recall(("today", 10)), prec(("today", 10))
R2, P2 = recall(("ours", 10)), prec(("ours", 10))
F1a, F1b = 2 * P1 * R1 / (P1 + R1), 2 * P2 * R2 / (P2 + R2)
P("F1 = 2 × precision × recall ÷ (precision + recall). It is high only if <b>both</b> are high, so a method "
  "cannot score well by catching everything with endless alarms, or by raising very few alarms.")
box(f"Today: 2 × {P1:.1f} × {R1:.1f} ÷ ({P1:.1f} + {R1:.1f}) = {F1a:.1f} → <b>{r(F1a)}</b><br/>"
    f"Ours: 2 × {P2:.1f} × {R2:.1f} ÷ ({P2:.1f} + {R2:.1f}) = {F1b:.1f} → <b>{r(F1b)}</b>", "The F1 bar")

H2("4. False alarms: out of 100 normal connections, how many were wrongly flagged? (lower is better)")
box(f"Today: {f(norm)} ÷ {f(N_NORMAL)} × 100 = {norm / N_NORMAL * 100:.1f} → <b>{r(norm / N_NORMAL * 100)}</b><br/>"
    f"Ours: {f(norm2)} ÷ {f(N_NORMAL)} × 100 = {norm2 / N_NORMAL * 100:.1f} → <b>{r(norm2 / N_NORMAL * 100)}</b>",
    "The false-alarm bar")
n3 = ALARMS[("ours", 1000)][2]
n3t = ALARMS[("today", 1000)][2]
P(f"With only 1 shared summary, ours flags {f(n3)} normal connections: {n3 / N_NORMAL * 100:.1f} → "
  f"{r(n3 / N_NORMAL * 100)} out of 100. Today's method flags only {f(n3t)} ({n3t / N_NORMAL * 100:.1f} → "
  f"{r(n3t / N_NORMAL * 100)}), but it also catches almost nothing (recall 1).")

H2("5. AUPRC: overall quality, whatever alarm bar we choose")
P("The detector actually gives every connection a <b>score</b> from 0 to 1: how sure it is that this is an attack. "
  "Above a chosen bar we raise an alarm. A strict bar gives few but correct alarms; a loose bar catches more but "
  "with more mistakes. AUPRC tries <b>every</b> bar, draws precision against recall, and measures the area under "
  "that curve. 100 = perfect. A detector that guesses scores about the share of attacks in the group.")
P("We compute it separately for each attack type against the normal connections, then average the three "
  "(same equal vote as recall):")
ta, oa = auprc_types("today", 10), auprc_types("ours", 10)
g = [TOTAL[x] / (TOTAL[x] + N_NORMAL) * 100 for x in TOTAL]
table([["", "Bot vs normal", "PortScan vs normal", "DDoS vs normal", "Average"],
       ["Guessing", f"{TOTAL['Bot']} ÷ {f(TOTAL['Bot'] + N_NORMAL)} = {g[0]:.1f}",
        f"{f(TOTAL['PortScan'])} ÷ {f(TOTAL['PortScan'] + N_NORMAL)} = {g[1]:.1f}",
        f"{f(TOTAL['DDoS'])} ÷ {f(TOTAL['DDoS'] + N_NORMAL)} = {g[2]:.1f}", f"<b>{sum(g) / 3:.1f} ≈ 20</b>"],
       ["Today (1 in 10)", f"{ta[0]:.1f}", f"{ta[1]:.1f}", f"{ta[2]:.1f}", f"<b>{sum(ta) / 3:.1f} → {r(sum(ta) / 3)}</b>"],
       ["Ours (49 summaries)", f"{oa[0]:.1f}", f"{oa[1]:.1f}", f"{oa[2]:.1f}", f"<b>{sum(oa) / 3:.1f} → {r(sum(oa) / 3)}</b>"]],
      [3.4, 3.3, 3.6, 3.3, 2.8],
      caption="Bot pulls every average down: there are only 353 Bot connections against 57,585 normal ones, so "
              "even good Bot scores give a small area. That is why AUPRC looks low next to recall. The useful reading "
              "is the distance from guessing (about 20): today's method at 1 in 1000 scores exactly 20, ours about 50.")
story.append(PageBreak())

# ======================= PART E =======================
H1("Part E. The results (step 6)")
P("<b>06_results.py</b> reads the scores of step 4 and step 5 and draws one figure per detector. Each figure has "
  "two separate charts: <font color='#c4561a'><b>today's method on the left</b></font>, "
  "<font color='#1d5fae'><b>our method on the right</b></font>, both on the same 0 to 100 scale. "
  "The same shade means the same report size in both charts: light ≈ 2,400 bytes, middle ≈ 380 bytes, "
  "dark ≈ 47 bytes every 5 s. Compare light with light, middle with middle, dark with dark.")
story.append(Image(str(FIG / "simple_fig_all_metrics.png"), width=17 * cm, height=17 * cm * 1280 / 3200))
P("Figure 1. All 5 metrics, Random Forest (main detector). File: simple_fig_all_metrics.png", "cap")
rows = [["Metric", "Today: 1 in 10 / 100 / 1000", "Ours: 49 / 8 / 1 summaries", "Winner"]]
rf = ALLM[ALLM.Detector == "Random Forest"]
for mcol, win in [("Recall", "Ours, at every size"), ("Precision", "Ours, at every size"),
                  ("F1", "Ours, at every size"), ("False alarms", "About equal at the largest size; "
                                                                   "today lower at small sizes (but it catches almost nothing)"),
                  ("AUPRC", "Ours, at every size")]:
    t = "/".join(str(v) for v in rf[rf.Method == "Today's method"][mcol])
    o = "/".join(str(v) for v in rf[rf.Method == "Our method"][mcol])
    rows.append([mcol, t, o, win])
table(rows, [2.6, 4.2, 4.2, 5.4], caption="The numbers on the bars of Figure 1 (out of 100).")
story.append(PageBreak())
H2("The other two detectors tell the same story")
story.append(Image(str(FIG / "simple_fig_all_metrics_gradient_boosting.png"), width=15.5 * cm, height=15.5 * cm * 1280 / 3200))
P("Figure 2. Gradient Boosting. File: simple_fig_all_metrics_gradient_boosting.png", "cap")
story.append(Image(str(FIG / "simple_fig_all_metrics_neural_network.png"), width=15.5 * cm, height=15.5 * cm * 1280 / 3200))
P("Figure 3. Neural network. File: simple_fig_all_metrics_neural_network.png", "cap")
rows = [["Detector", "Ours: recall (49 / 8 / 1)", "Ours: false alarms (49 / 8 / 1)", "Today: recall (10 / 100 / 1000)"]]
for d in ["Random Forest", "Gradient Boosting", "Neural network"]:
    x = ALLM[ALLM.Detector == d]
    rows.append([d, "/".join(str(v) for v in x[x.Method == "Our method"]["Recall"]),
                 "/".join(str(v) for v in x[x.Method == "Our method"]["False alarms"]),
                 "/".join(str(v) for v in x[x.Method == "Today's method"]["Recall"])])
table(rows, [3.4, 4.2, 4.6, 4.2], caption="All three detectors catch far more attacks with our report. "
      "Random Forest raises the fewest false alarms with it, so it is the main detector.")
story.append(PageBreak())

H2("Two more checks from the detailed tables (tables/all_tables.md)")
P("<b>Check 1: the same number of false alarms.</b> Ours raises more false alarms at small sizes, so the "
  "comparison is not fully fair yet. We raised our alarm bar until our false alarms were equal to today's, "
  "then counted the attacks caught again (Table 6, Random Forest):")
table([["Report size", "False alarms (both)", "Bot caught", "PortScan caught", "DDoS caught"],
       ["≈ 2,400 B (1 in 10 vs 49 summaries)", "13.4%", "49.3% → 87.0%", "19.0% → 99.7%", "77.7% → 99.8%"],
       ["≈ 380 B (1 in 100 vs 8 summaries)", "3.4%", "10.8% → 27.2%", "2.1% → 86.1%", "18.4% → 27.8%"],
       ["≈ 47 B (1 in 1000 vs 1 summary)", "0.8%", "0.6% → 0%", "0.2% → 0%", "1.9% → 0%"]],
      [5, 2.8, 2.8, 2.9, 2.9], caption="today → ours. At the two larger sizes ours still wins with equal false alarms. "
                                       "At the smallest size (1 summary for the whole network) ours cannot say WHICH "
                                       "connection is the attacker.")
P("<b>Check 2: 'is the network under attack in these 5 seconds?'</b> (window level, Table 3 and Table 6). "
  "Even with 1 shared summary, the report still tells THAT an attack is happening. With equal false alarms "
  "(about 6.7% of normal windows), the share of attack windows flagged rises from <b>35.0%</b> (today, 1 in 1000) "
  "to <b>56.8%</b> (ours, 49-byte summary) and <b>62.9%</b> (ours, 18-byte summary).")

# ======================= PART F =======================
H1("Part F. What the results mean, and what is still uncertain")
H2("What they suggest")
bullets(["<b>Throwing packets away is the main problem of today's method.</b> At 1 in 100, 98 of every 100 "
         "PortScan connections never reach the detector. No detector can fix that.",
         "<b>With the same report size, our report lets the detector catch far more attacks</b>: recall 94 / 86 / 77 "
         "against 49 / 10 / 1, with all three detectors.",
         "<b>The cost is sharing.</b> With very few summaries, normal connections are mixed with attacks, so false "
         "alarms rise (32 out of 100 with 1 summary) and the report can no longer point to the attacker. "
         "It can still say that an attack is happening (window level).",
         "Bot is the hardest attack for both methods: few, small packets that look like normal traffic."])
H2("What is uncertain")
bullets(["<b>The matched alarm bar was chosen on the test data</b>, which is slightly optimistic. In MS4 we will "
         "choose it on held-out training data.",
         "<b>Attacks are about half of the test connections</b> (56,274 of 113,859). In a real network attacks are much "
         "rarer, so precision would be lower for both methods.",
         "One day of one dataset. Other days and datasets are needed before a general claim.",
         "Random Forest and Gradient Boosting often give scores of exactly 1.0 (fully sure). Ties make the "
         "matched-bar comparison coarse (for example 18-byte summaries at 1 in 100 drop to 0)."])

# ======================= PART G =======================
H1("Part G. Problems we met and how we fixed them")
table([["Problem", "What we did"],
       ["The packet file is pcapng, not the older pcap format", "Wrote our own fast reader for pcapng (step 2)"],
       ["The recording setup saved some packets twice", "Removed 407,188 copies (step 2)"],
       ["Some connections had different labels in the same minute", "Marked 308,345 packets 'uncertain' instead of guessing (step 3)"],
       ["Records with any uncertain packet were dropped: at S = 8 only 34 DDoS test records were left",
        "Uncertain packets are still added to the sum but do not decide the label: 1,889 DDoS records (step 5)"],
       ["2-byte numbers overflow: sums reach about 185,000", "Store a log-scaled value in the 18-byte summary instead"],
       ["Ours raised more false alarms, so the comparison was unfair", "Added the matched-false-alarm check (Fix 1, Table 6)"],
       ["With 1 summary, ours could not point to the attacker", "Added the window-level question and the 18-byte summary "
                                                                "(more summaries in the same bytes)"],
       ["Results were too hard to read", "Made simple figures and tables (out of 100), and this document"]],
      [7.6, 8.8])

# ======================= PART H =======================
H1("Part H. Plan before MS4")
bullets(["Choose the matched alarm bar on held-out training data, not on the test data.",
         "Compare against a hand-designed summary (the authors choose what to record) to show the learning helps (RQ2).",
         "Test on more days and on a second dataset, with a realistic (much smaller) share of attacks.",
         "Try other summary sizes (4 and 16 numbers instead of 8) and ways to reduce sharing (collisions).",
         "Report the cost on the router: work per packet and memory."])
story.append(PageBreak())

# ======================= PART I =======================
H1("Part I. Where every file is, and how to run everything again")
table([["Step", "Script (in experiment/)", "What it writes (in experiment/results/)"],
       ["1", "01_get_data.py", "step1_data/data_summary.txt"],
       ["2", "02_parse_packets.py", "step2_packets/parse_summary.txt, sample_packets_readable.csv"],
       ["3", "03_label.py", "step3_labels/label_summary.txt"],
       ["4", "04_sampling_baseline.py", "step4_sampling/summary.txt, all_scores.csv, report_size.csv"],
       ["5", "05_encoding.py", "step5_encoding/summary.txt, all_scores.csv, code_tables.csv, slot_budget.csv"],
       ["6", "06_results.py", "ms3_first_results/tables/ (table1 to table6, all_tables.md, simple tables A to D) and "
                              "ms3_first_results/figures/ (the 3 figures in Part E)"]],
      [1.2, 4.4, 10.8])
P("To run everything again, from the experiment folder (about 3 minutes after the data is downloaded):")
for c in ["cd ~/Desktop/learned-packet-encoding/experiment",
          ".venv/bin/python -I 01_get_data.py", ".venv/bin/python -I 02_parse_packets.py",
          ".venv/bin/python -I 03_label.py", ".venv/bin/python -I 04_sampling_baseline.py",
          ".venv/bin/python -I 05_encoding.py", ".venv/bin/python -I 06_results.py"]:
    P(c, "code")
GAP(8)
box("For the simplest view, open <b>ms3_first_results/tables/simple_tables.md</b> (Tables A to D: the 'out of 100' "
    "numbers and how each one is calculated) and the three figures. For the full detail, open "
    "<b>ms3_first_results/tables/all_tables.md</b> (Tables 1 to 6).", "Where to look first")


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Body", 8)
    canvas.setFillColor(INK2)
    canvas.drawString(2 * cm, 1.2 * cm, "MS3 explained from A to Z · Beyond 1-in-N")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                        bottomMargin=2 * cm, title="MS3 explained from A to Z",
                        author="Youssef Araby and Rodaina Hebishy")
doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=footer)
print("saved", OUT)
