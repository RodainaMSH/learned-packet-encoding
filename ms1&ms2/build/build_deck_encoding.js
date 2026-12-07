// Deck: learned packet encoding instead of sampling (same visual style as earlier decks).
const path = require("path");
const pptxgen = require("pptxgenjs");
const OUT = path.join(__dirname, "..", "presentation", "Learned_Packet_Encoding.pptx");
const C = { bg: "F6F5EF", navy: "14213D", coral: "C8553D", teal: "2A7F8E", grey: "5B6B7F", white: "FFFFFF", tint: "FBE5DF", line: "D9D6CC", ice: "E8EEF5", green: "2E7D32" };
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Beyond 1-in-N: A Learned Packet Encoding for Attack Detection from Router Telemetry";
const W = 13.33, M = 0.7;
pres.defineSlideMaster({ title: "LIGHT", background: { color: C.bg }, slideNumber: { x: 12.3, y: 6.95, w: 0.5, h: 0.3, fontSize: 11, color: C.grey, align: "right" } });
pres.defineSlideMaster({ title: "DARK", background: { color: C.navy } });

const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: "Calibri", fontSize: 16, color: C.navy, valign: "top", margin: 0.06 }, o));
const box = (s, x, y, w, h, fill, line) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: fill || C.white }, line: { color: line || C.line, width: 0.75 } });
const arrow = (s, x1, y1, x2, y2) => s.addShape(pres.shapes.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color: C.grey, width: 1.5, endArrowType: "triangle" } });
function slide(title, sub, tag, notes) {
  const s = pres.addSlide({ masterName: "LIGHT" });
  box(s, 10.0, 0.4, 2.65, 0.42, C.white, C.line);
  T(s, tag, { x: 10.0, y: 0.4, w: 2.65, h: 0.42, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 0 });
  T(s, title, { x: M, y: 0.75, w: 11.9, h: 0.7, fontSize: 30, bold: true, valign: "middle" });
  if (sub) T(s, sub, { x: M, y: 1.42, w: 11.9, h: 0.4, fontSize: 15, italic: true, color: C.grey });
  if (notes) s.addNotes(notes);
  return s;
}
const banner = (s, text, y) => { box(s, M, y, W - 2 * M, 0.62, C.navy, C.navy); T(s, text, { x: M + 0.2, y, w: W - 2 * M - 0.4, h: 0.62, fontSize: 15, italic: true, color: C.white, valign: "middle" }); };
const tbl = (s, rows, colW, y, fs, rh) => s.addTable(rows.map((r, i) => r.map((c) => (i === 0 ? { text: c, options: { bold: true, color: C.white, fill: { color: C.navy } } } : (typeof c === "string" ? { text: c } : c)))),
  Object.assign({ x: M, y, w: W - 2 * M, colW, fontFace: "Calibri", fontSize: fs || 13, color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.06 }, rh ? { rowH: rows.map(() => rh) } : {}));
const red = (t) => ({ text: t, options: { color: C.coral, bold: true } });

const card = (s, x, y, w, h, title, body, hl, fs) => {
  box(s, x, y, w, h, hl ? C.tint : C.white, hl ? C.coral : C.line);
  T(s, title, { x: x + 0.12, y: y + 0.08, w: w - 0.24, h: 0.42, fontSize: 16, bold: true, color: hl ? C.coral : C.navy, valign: "middle" });
  T(s, body, { x: x + 0.12, y: y + 0.52, w: w - 0.24, h: h - 0.6, fontSize: fs || 13.5 });
};
const flow = (s, arr, y, h, fs) => arr.forEach((r, i) => {
  const n = arr.length, gap = 0.32, w = (W - 2 * M - gap * (n - 1)) / n, x = M + i * (w + gap);
  card(s, x, y, w, h, r[0], r[1], r[2], fs);
  if (i < n - 1) arrow(s, x + w + 0.03, y + h / 2, x + w + gap - 0.03, y + h / 2);
});
const grid = (s, arr, y, h, cols, fs) => arr.forEach((r, i) => {
  const gap = 0.25, w = (W - 2 * M - gap * (cols - 1)) / cols;
  card(s, M + (i % cols) * (w + gap), y + Math.floor(i / cols) * (h + 0.2), w, h, r[0], r[1], r[2], fs);
});
const NAMES = "Youssef Araby  •  Rodaina Hebishy";

// 1 Title
let s = pres.addSlide({ masterName: "DARK" });
T(s, "Research proposal", { x: M, y: 1.6, w: 8, h: 0.4, fontSize: 16, color: "AFC3DB" });
T(s, "Beyond 1-in-N: A Learned Packet Encoding for Attack Detection from Router Telemetry", { x: M, y: 2.0, w: 12, h: 1.5, fontSize: 36, bold: true, color: C.white, valign: "middle" });
T(s, "Summarise every packet in the space sampling uses for a few", { x: M, y: 3.6, w: 12, h: 0.6, fontSize: 22, color: "DCE6F2" });
T(s, NAMES, { x: M, y: 5.9, w: 8, h: 0.4, fontSize: 15, color: "AFC3DB" });
s.addNotes("One line: routers sample packets, so attack detectors lose information. We replace sampling with a small learned encoding that every packet updates, train it together with the detector, and compare at the same report size.");

// 2 Agenda
s = slide("Agenda", "From looking at 1 packet in N to summarising all of them", "Overview");
[["1", "How a network is monitored", "Router, report, collector, AI detector"], ["2", "The problem", "Drift, Vanish, Distort: mismatch and information loss"], ["3", "Related work and the gap", "Fixes keep sampling; feature extractors are hand-designed, never compared with sampling"], ["4", "Research questions and contribution", "Encode every packet; learn the encoding for attack detection"], ["5", "Proposed framework", "The 4 encoding steps; training, router, collector"], ["6", "Experimental design and evaluation", "Datasets, compared versions, metrics"]].forEach((r, i) => {
  const y = 2.05 + i * 0.78; box(s, M, y, W - 2 * M, 0.66);
  T(s, r[0], { x: M + 0.15, y, w: 0.5, h: 0.66, fontSize: 20, bold: true, color: C.coral, valign: "middle" });
  T(s, r[1], { x: M + 0.75, y, w: 5.2, h: 0.66, fontSize: 17, bold: true, valign: "middle" });
  T(s, r[2], { x: 6.8, y, w: 5.6, h: 0.66, fontSize: 14, color: C.grey, valign: "middle" });
});

// 3 Topic definition
s = slide("How a network is monitored today", "Every packet reaches its destination; only a report goes to the collector", "MS1 · Topic definition",
  "Top: the traffic path. Every packet is forwarded unchanged. Red packets are the 1 in N the router looks at to write its notes. Bottom: the monitoring path. The report goes to the collector, where the AI detector reads it. The report holds, for each connection, a few fixed counters (packets, bytes, flags), counted only from the 1 in N packets the router looked at. The AI never sees the packets.");
{
  const SH = pres.shapes, ty = 2.75;
  const shp = (type, x, y, w, h, fill, line, o) => s.addShape(type, Object.assign({ x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 } }, o || {}));
  const cap = (txt, x, y, w, bold) => T(s, txt, { x, y, w, h: 0.5, fontSize: 13, align: "center", bold: !!bold });
  const pkt = (x, y, red) => shp(SH.RECTANGLE, x, y, 0.2, 0.2, red ? C.coral : C.white, red ? C.coral : C.navy);
  const line = (x1, y1, x2, y2, dash, col) => s.addShape(SH.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color: col || C.grey, width: 1.5, dashType: dash ? "dash" : "solid", endArrowType: "triangle" } });
  T(s, "TRAFFIC PATH", { x: M, y: 1.85, w: 3, h: 0.3, fontSize: 11, bold: true, color: C.teal });
  // 1 users
  shp(SH.CLOUD, M, 2.15, 1.9, 1.2, C.ice, C.teal);
  T(s, "Users", { x: M, y: 2.15, w: 1.9, h: 1.2, fontSize: 14, bold: true, align: "center", valign: "middle" });
  cap("1  Traffic is sent", M - 0.1, 3.45, 2.1, 1);
  // packets in
  line(2.65, ty, 5.1, ty);
  for (let i = 0; i < 7; i++) pkt(2.8 + i * 0.3, ty - 0.1, i % 4 === 1);
  // 2 router
  shp(SH.CAN, 5.15, 2.1, 1.6, 1.3, C.tint, C.coral);
  T(s, "Router", { x: 5.15, y: 2.35, w: 1.6, h: 0.9, fontSize: 15, bold: true, color: C.coral, align: "center", valign: "middle" });
  cap("2  Router forwards every packet", 4.65, 3.45, 2.6, 1);
  // packets out
  line(6.8, ty, 10.3, ty);
  for (let i = 0; i < 10; i++) pkt(7.0 + i * 0.31, ty - 0.1, false);
  // 3 destination: server rack
  for (let i = 0; i < 3; i++) { shp(SH.ROUNDED_RECTANGLE, 10.4, 2.12 + i * 0.42, 1.5, 0.36, C.white, C.navy, { rectRadius: 0.05 }); shp(SH.OVAL, 11.62, 2.24 + i * 0.42, 0.12, 0.12, C.green, C.green); }
  cap("3  Destination: all packets arrive", 9.9, 3.45, 2.5, 1);
  // monitoring path
  T(s, "MONITORING PATH", { x: M, y: 4.15, w: 3, h: 0.3, fontSize: 11, bold: true, color: C.teal });
  line(5.95, 3.95, 5.95, 4.5, true, C.coral);
  T(s, "Sampling: 1 packet in N (1:N)", { x: 6.05, y: 3.98, w: 2.9, h: 0.35, fontSize: 12, bold: true, color: C.coral });
  // 4 report document
  shp(SH.SNIP_1_RECTANGLE, 5.5, 4.55, 0.9, 1.05, C.tint, C.coral);
  for (let i = 0; i < 4; i++) s.addShape(SH.LINE, { x: 5.65, y: 4.8 + i * 0.2, w: 0.55, h: 0, line: { color: C.coral, width: 1 } });
  T(s, [{ text: "4  Report, every few seconds:", options: { bold: true, breakLine: true } }, { text: "a few counters per connection" }], { x: 4.2, y: 5.62, w: 3.5, h: 0.6, fontSize: 13, align: "center" });
  line(6.5, 5.07, 7.75, 5.07);
  // 5 collector container
  shp(SH.ROUNDED_RECTANGLE, 7.8, 4.35, W - M - 7.8, 1.35, C.white, C.navy, { rectRadius: 0.08 });
  shp(SH.FLOWCHART_MAGNETIC_DISK, 7.98, 4.5, 1.0, 1.05, C.ice, C.navy);
  T(s, "Reports", { x: 7.98, y: 4.75, w: 1.0, h: 0.6, fontSize: 11.5, align: "center", valign: "middle" });
  line(9.05, 5.02, 9.45, 5.02);
  // 6 AI chip
  shp(SH.ROUNDED_RECTANGLE, 9.5, 4.6, 0.95, 0.85, C.ice, C.teal, { rectRadius: 0.06 });
  for (let i = 0; i < 4; i++) { shp(SH.RECTANGLE, 9.6 + i * 0.22, 4.5, 0.08, 0.1, C.teal, C.teal); shp(SH.RECTANGLE, 9.6 + i * 0.22, 5.45, 0.08, 0.1, C.teal, C.teal); }
  T(s, "AI", { x: 9.5, y: 4.6, w: 0.95, h: 0.85, fontSize: 18, bold: true, color: C.teal, align: "center", valign: "middle" });
  line(10.5, 5.02, 10.85, 5.02);
  shp(SH.ROUNDED_RECTANGLE, 10.9, 4.55, 1.6, 0.4, C.tint, C.coral, { rectRadius: 0.1 });
  T(s, "attack", { x: 10.9, y: 4.55, w: 1.6, h: 0.4, fontSize: 13, bold: true, color: C.coral, align: "center", valign: "middle" });
  shp(SH.ROUNDED_RECTANGLE, 10.9, 5.08, 1.6, 0.4, "E8F3EA", C.green, { rectRadius: 0.1 });
  T(s, "normal", { x: 10.9, y: 5.08, w: 1.6, h: 0.4, fontSize: 13, bold: true, color: C.green, align: "center", valign: "middle" });
  cap("5  Collector (a server)  ·  6  AI detector reads the reports", 7.8, 5.75, W - M - 7.8, 1);
  // legend
  pkt(M, 4.62, true); T(s, "packet the router looks at", { x: M + 0.3, y: 4.53, w: 3.4, h: 0.38, fontSize: 12.5, color: C.grey, valign: "middle" });
  pkt(M, 5.02, false); T(s, "packet it skips (still forwarded)", { x: M + 0.3, y: 4.93, w: 3.4, h: 0.38, fontSize: 12.5, color: C.grey, valign: "middle" });
}
banner(s, "The AI never sees the packets. It only sees a few counters per connection (packets, bytes, flags), counted from 1 packet in N.", 6.35);

// 4 Problem
s = slide("The problem: detectors learn from data routers never send", "Trained on complete lab traffic, deployed on sampled router reports", "MS1 · Topic definition",
  "Vanish and Distort are what sampling does to each report; both are information loss. Drift is when the data no longer looks like the training data, for example when operators change the sampling rate; it is a form of mismatch. Numbers: chance a flow of n packets is seen at 1-in-N is 1-(1-1/N)^n.");
{
  const pcard = (x, w, name, lead, b1, b2, cons) => {
    box(s, x, 1.95, w, 2.6, C.white, C.line);
    T(s, name, { x: x + 0.15, y: 2.0, w: w - 0.3, h: 0.45, fontSize: 20, bold: true, color: C.coral, valign: "middle" });
    T(s, [{ text: lead, options: { bold: true, breakLine: true } },
      { text: b1, options: { bullet: true, breakLine: true } }, { text: b2, options: { bullet: true, breakLine: true } },
      { text: "→ " + cons, options: { bold: true, color: C.coral } }], { x: x + 0.15, y: 2.45, w: w - 0.3, h: 2.05, fontSize: 12.5, paraSpaceAfter: 3 });
  };
  const cw = (W - 2 * M - 0.5) / 3;
  pcard(M + cw + 0.25, cw, "Vanish", "The attack never reaches the detector.",
    "The router notes only 1 packet in N. If none of a flow's packets is picked, no record is sent at all.",
    "At 1-in-1000, a flow of 100 packets is seen only about 10% of the time; a flow of 10, about 1%.",
    "No model can catch a flow it never receives.");
  pcard(M + 2 * (cw + 0.25), cw, "Distort", "The record arrives, but its numbers are wrong.",
    "A flow of n packets is recorded from about n/N of them: at 1-in-100, 500 packets look like 5.",
    "Gaps between packets look about N times longer; first packets, sizes and TCP flags may be missing.",
    "Multiplying by N fixes counts only roughly, and nothing else.");
  pcard(M, cw, "Drift", "The data no longer looks like the training data.",
    "Each router can use its own sampling rate, and operators change it as traffic grows.",
    "Learned patterns stop matching: the model misses attacks or raises false alarms, with no warning.",
    "A detector trained at one rate can fail at another.");
  tbl(s, [["Why the detector fails", "Where it comes from", "Our fix"],
    [{ text: "1  Information loss", options: { bold: true } }, "Vanish + Distort: the report holds less", { text: "Encode every packet at the router", options: { bold: true } }],
    [{ text: "2  Mismatch", options: { bold: true } }, "Drift: trained on one kind of data, used on another", { text: "Train the detector on the same encodings", options: { bold: true } }]],
    [2.6, 4.9, 4.43], 4.7, 13.5);
}

// 6 Comparison
s = slide("Comparison of the closest related work", "Ordered from measuring the damage, to fixing sampling, to replacing it", "MS1 · Comparison",
  "SAY: These are the six closest papers, ordered from measuring the problem, to fixing sampling, to replacing it. For each one, read the steps column from 1 down, then the limitation.\n\nAlikhanov 2022 took CSE-CIC-IDS2018, sampled it in four ways at 1 in 10, 100 and 1,000, built flow features from the kept packets and trained decision trees, random forests and CNNs. Detection got worse as sampling got heavier. It measures the damage but offers no fix.\n\nKopmann 2023 uses a DDoS detector that turns traffic into an image of packet counts per subnet pair, read by a CNN. Sampling shrinks the counts, and accuracy fell from 94 to 50 percent below 1 in 25. Multiplying the counts by N, or training on several rates, restored it. But it is still sampled, so lost packets stay lost.\n\nCyber-AnDe 2024 works in an SDN, where one controller manages all switches. Switches send samples to the controller, which labels flows malicious, suspicious or benign, and an RL agent raises or lowers each switch's sampling rate. Up to 93 percent better detection, but still only a subset of the packets.\n\nThe next three look at every packet. SketchFeature 2025: every packet updates a sketch in the switch that keeps size and gap histograms per flow, with bins chosen by the authors, and a CNN classifies. It runs on a real switch, but the design is fixed by hand and never compared with sampling. It is our closest work.\n\nSketchVision 2026: eBPF writes every packet's timing into an image-like sketch at the edge server, a diffusion model cleans it and predicts the rest of the flow, and a CNN classifies. F1 0.913 over 19 slow attack types, but hand-designed, heavy, and no sampling comparison.\n\nBrain-on-Switch 2024: a small RNN inside the switch updates a learned state per flow, the switch classifies, and unsure flows go to a transformer on a server. Learned, but for traffic classification rather than attack detection, and no sampling comparison.\n\nSo the first three still sample, and the last three are either hand-designed or not built for attack detection, and none is compared with sampling at the same report size. That is our gap, on the next slide.");
{
  const ap = (n, v) => ({ text: [{ text: n, options: { bold: true, breakLine: true } }, { text: v, options: { italic: true, color: C.grey } }] });
  const st = (arr) => ({ text: arr.map((t, i) => ({ text: (i + 1) + "  " + t, options: { breakLine: i < arr.length - 1 } })) });
  tbl(s, [["Approach", "How it works (steps)", "Data", "Metrics", "Advantage", "Limitation"],
    [ap("Alikhanov 2022", "IEEE Access"), st(["Take CSE-CIC-IDS2018 packet traces", "Sample them: 4 methods, at 1:10, 1:100, 1:1000", "Build flow features from the kept packets", "Train DT, RF, CNN; count missed attacks"]),
      "CIC-IDS2018 packet traces", "Malicious flows missed; false alarms", "Many rates and samplers", red("Measures the damage only; no fix")],
    [ap("Kopmann 2023", "MaLeNe @ NetSys"), st(["Traffic → image of packet counts per subnet pair", "A CNN says DDoS or not", "Sampling shrinks the counts → accuracy drops", "Fix: counts × N, or train on several rates"]),
      "CAIDA DDoS 2007; MAWI 2019", "Accuracy 94% → 50% below 1:25; restored", "Survives a change of rate", red("Still sampled: lost information stays lost")],
    [ap("Cyber-AnDe 2024", "IEEE TIFS"), st(["Switches send samples to the SDN controller", "Controller labels flows malicious / suspicious / benign", "An RL agent raises or lowers each switch's sampling rate"]),
      "Simulation + SDN testbed", "Detection gain (up to 93%); overhead", "Smarter sampling", red("Still a subset of the packets")],
    [ap("SketchFeature", "NDSS 2025"), st(["Every packet updates a sketch in the switch", "It records size and gap histograms per flow: the authors chose these from earlier papers (FlowLens, NetWarden)", "A CNN at the collector classifies the flow"]),
      "CAIDA background; covert channels, CIC-DDoS, ISCX botnet", "Compared with other feature extractors at equal memory (6 MB)", "Runs on a real switch", red("Hand-designed: authors chose what to record; never compared with sampling")],
    [ap("SketchVision", "NSDI 2026"), st(["eBPF sees every packet at the edge server", "Writes packet timing into an image-like sketch (format chosen by the authors)", "Diffusion model cleans it, predicts the rest of the flow", "A CNN classifies the flow"]),
      "19 slow attack types on MAWI background", "F1 0.913, AUC 0.982 (average over 19 attack types)", "Catches slow, quiet attacks", red("Hand-designed: authors chose what to record; heavy model; no sampling comparison")],
    [ap("Brain-on-Switch", "NSDI 2024"), st(["Every packet updates a small RNN's state per flow, inside the switch", "The switch classifies the flow", "Unsure flows go to a transformer on a server"]),
      "ISCXVPN2016, Bot-IoT, CICIOT2022, PeerRush", "Packet-level macro-F1: +0.13 over NetBeacon on average", "Learned state inside the switch", red("Traffic classification (one botnet task); no sampling comparison")]],
    [1.45, 4.15, 1.7, 1.75, 1.35, 1.53], 1.85, 10);
}

// 7 Gap
s = slide("The gap", null, "MS1 · Research gaps",
  "Read left to right: what is known, what has been tried, what is still missing. Block 3 is our gap; its three lines are the three things we do. 'Fixed designs' means a person chose what the summary records (SketchFeature counts size and gap histograms; SketchVision uses a hand-chosen image encoding). Brain-on-Switch learns a per-connection state but for traffic classification; it is on the related-work slide. Evidence: closest papers read in full; wider search was short.");
{
  const y0 = 1.75, h = 3.2, gap = 0.45, w = (W - 2 * M - 2 * gap) / 3;
  const blocks = [
    { head: "1   What is known", hl: 0, body: [
      { text: "Sampling makes attack detectors miss attacks.", options: { bold: true, breakLine: true } },
      { text: " ", options: { fontSize: 6, breakLine: true } },
      { text: "The router reports on only 1 packet in N, so attacks vanish or look normal.", options: { breakLine: true } },
      { text: " ", options: { fontSize: 6, breakLine: true } },
      { text: "Alikhanov 2022", options: { italic: true, color: C.grey, fontSize: 13 } }] },
    { head: "2   What has been tried", hl: 0, body: [
      { text: "Fixes that keep sampling: ", options: { bold: true } },
      { text: "the lost packets stay lost.", options: { breakLine: true } },
      { text: "Kopmann 2023, Cyber-AnDe 2024", options: { italic: true, color: C.grey, fontSize: 13, breakLine: true } },
      { text: " ", options: { fontSize: 8, breakLine: true } },
      { text: "Feature extractors without sampling: ", options: { bold: true } },
      { text: "what they record is chosen by the authors, not learned; never tested against sampling.", options: { breakLine: true } },
      { text: "SketchFeature 2025, SketchVision 2026", options: { italic: true, color: C.grey, fontSize: 13 } }] },
    { head: "3   What is still missing", hl: 1, body: [
      { text: "A router report that covers every packet,", options: { bold: true, breakLine: true } },
      { text: " ", options: { fontSize: 8, breakLine: true } },
      { text: "in the same small space as sampling,", options: { bold: true, breakLine: true } },
      { text: " ", options: { fontSize: 8, breakLine: true } },
      { text: "where what it reports is learned for attack detection.", options: { bold: true } }] }];
  blocks.forEach((b, i) => {
    const x = M + i * (w + gap);
    box(s, x, y0, w, h, b.hl ? C.tint : C.white, b.hl ? C.coral : C.line);
    box(s, x, y0, w, 0.6, b.hl ? C.coral : C.navy, b.hl ? C.coral : C.navy);
    T(s, b.head, { x: x + 0.18, y: y0, w: w - 0.36, h: 0.6, fontSize: 17, bold: true, color: C.white, valign: "middle" });
    T(s, b.body, { x: x + 0.18, y: y0 + 0.75, w: w - 0.36, h: h - 0.9, fontSize: 16, color: b.hl ? C.coral : C.navy });
    if (i < 2) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + w + 0.07, y: y0 + h / 2 - 0.2, w: gap - 0.14, h: 0.4, fill: { color: C.grey }, line: { color: C.grey } });
  });
}
banner(s, "The gap: no existing method lets the router report on every packet within the same space as sampling while learning what to report for attack detection.", 5.3);

// 9 RQs
s = slide("Research questions", null, "MS1 Direction · MS2 RQs",
  "Link to the gap (say it out loud if asked): RQ1 comes from 'no router report covers every packet in the same small space as sampling'; RQ2 comes from 'what the router reports has never been learned for attack detection'. Both help solve the information-loss problem. RQ1 comes first because it is the base: first show that summarising every packet beats sampling, then that learning the summary beats designing it by hand. If asked for one line: can a small learned summary of every packet catch more attacks than sampling, when the router sends the same amount of data?");
[["RQ1", "For the same report size, does a summary of every packet catch more attacks than sampling 1 in N?", "Gap: no router report covers every packet in the same small space as sampling", "Problem: information loss"],
 ["RQ2", "Does a summary learned for attack detection beat a fixed design?", "Gap: what the router reports has never been learned for attack detection", "Problem: information loss"]].forEach((r, i) => {
  const y = 1.95 + i * 1.75, h = 1.5, lw = 1.1, qx = M + lw + 0.15, qw = W - 2 * M - lw - 0.15;
  box(s, M, y, lw, h, C.navy, C.navy);
  T(s, r[0], { x: M, y, w: lw, h, fontSize: 22, bold: true, color: C.white, align: "center", valign: "middle" });
  box(s, qx, y, qw, h);
  T(s, r[1], { x: qx + 0.3, y, w: qw - 0.6, h, fontSize: 24, bold: true, valign: "middle" });
});

// 10 Contribution
s = slide("Our contribution", null, "MS2 · Proposed contribution",
  "One method, two key ideas. Today a record is a few fixed counters (packets, bytes, flags) counted from 1 packet in N. Ours is the same size, but it is a sum to which every packet adds its numbers (idea 1), and what each packet adds is learned (idea 2). Idea 1 fixes information loss and is tested by RQ1 (against sampling, same report size). Idea 2 makes the encoding built for attack detection and removes the mismatch; it is tested by RQ2 (against a hand-designed summary). 'No packet is skipped' is exact; we do not claim no information is lost, because the record is still small.");
box(s, M, 1.7, W - 2 * M, 1.2, C.navy, C.navy);
T(s, "We encode every packet at the router, so no packet is skipped, and the encoding is learned so the AI can detect attacks better, in the same small space as sampling.",
  { x: M + 0.3, y: 1.7, w: W - 2 * M - 0.6, h: 1.2, fontSize: 20, bold: true, color: C.white, valign: "middle" });
[["1   No packet is skipped",
  [{ text: "Every packet " }, { text: "adds", options: { bold: true } }, { text: " its numbers to its connection's record. The record is a running " }, { text: "sum", options: { bold: true } }, { text: ", so it never grows: the router sends the " }, { text: "same amount of data", options: { bold: true } }, { text: " as sampling, but " }, { text: "every packet", options: { bold: true } }, { text: " is in it." }],
  "Fixes: information loss", "Tested by: RQ1"],
 ["2   Learned for attack detection",
  [{ text: "What", options: { bold: true } }, { text: " each packet adds is " }, { text: "learned", options: { bold: true } }, { text: " in training, instead of fixed counters chosen by hand, so that attacks stand out. The detector is trained on the " }, { text: "same kind of records", options: { bold: true } }, { text: "." }],
  "Fixes: mismatch", "Tested by: RQ2"]].forEach((r, i) => {
  const w = (W - 2 * M - 0.3) / 2, x = M + i * (w + 0.3), y = 3.15, h = 2.7;
  box(s, x, y, w, h);
  T(s, r[0], { x: x + 0.22, y: y + 0.12, w: w - 0.44, h: 0.55, fontSize: 18, bold: true, color: C.coral, valign: "middle" });
  T(s, r[1], { x: x + 0.22, y: y + 0.72, w: w - 0.44, h: 1.3, fontSize: 15.5 });
  box(s, x + 0.22, y + h - 0.68, w - 0.44, 0.5, C.tint, C.coral);
  T(s, [{ text: r[2], options: { bold: true, color: C.coral } }, { text: "   ·   " + r[3], options: { color: C.grey } }], { x: x + 0.32, y: y + h - 0.68, w: w - 0.64, h: 0.5, fontSize: 13, valign: "middle" });
});
T(s, "Status: proposed design; not yet implemented or tested.", { x: M, y: 6.05, w: W - 2 * M, h: 0.35, fontSize: 13, italic: true, color: C.grey });

// 11 Proposed framework
s = slide("Proposed framework", null, "MS2 · System model",
  "SAY: This is the whole framework in one figure. It has three phases, read in time order: training at the top, then the router at the bottom left, then the collector at the bottom right. The example is the same as on the next slides: an attacker floods a web server with SYN packets while a normal user visits another site.\n\nPhase 1, training, at the top. It happens once, on a computer, before deployment. Step 1: we take the dataset, for example CIC-IDS2017, and match the packets file with the label file, so every connection is labelled attack or normal. Step 2: we start a code table with random numbers. A packet's kind is its size, time gap and flag, which gives 18 kinds, each with 8 numbers. Step 3: we encode every connection. Note the dotted arrow: these are exactly the router's steps 2 to 5, hash, kind, look up and add, run in software. The only difference is that here the table is still changing. Step 4: the detector scores each record and we compare the score with the label. Step 5: we adjust the table and the detector a little to reduce the error, repeat thousands of times, and freeze them.\n\nThe two dashed arrows show where the frozen results go: the table to the router, where step 4 uses it, and the detector to the collector, where step 3 uses it.\n\nPhase 2, the router, bottom left, live for every packet. Step 1: a packet arrives with its sender and receiver address and port, its size, time and flag; the router forwards it unchanged. Step 2: hash sender and receiver to the connection's slot, here 57. Step 3: classify the packet: small, short, SYN. Step 4: look up that kind's 8 numbers in the frozen table. Step 5: add them to the slot's record and add 1 to the count. This repeats for every packet. Step 6: every 5 seconds, all records go to the collector and the slots are emptied. Every packet is counted, none sampled.\n\nPhase 3, the collector, bottom right. It is a server. The records arrive, 501 of them. Inside it is the AI detector, the one we froze in training. It reads each record's numbers and decides: attack or normal. The 500 attack records are attack, so the collector raises an alert: 93.184.216.34 is under a SYN flood from 10.0.0.5. The web visit is normal, so there is no alert.\n\nBecause training uses the same encoding as the router, the detector learns from exactly the kind of records it will receive. That removes the mismatch between training and deployment. The next three slides follow this figure step by step with numbers.");
s.addImage({ path: path.join(__dirname, "..", "figures", "framework.png"), x: M, y: 1.45, w: W - 2 * M, h: (W - 2 * M) * 570 / 1200 });

// 11a What a packet tells us
s = slide("What each packet tells us", "Every recorded packet has the same fields; they have two different jobs", "MS2 · System model",
  "Sender and receiver (address and port) identify the connection: they are used to group packets, to match labels in training, and to name the connection in an alarm. Size, time since the connection's last packet and flag describe what kind of packet it is: they decide which numbers it adds. Time since last packet is calculated from the timestamps. The datasets provide raw packet files (pcap) plus label files written by their creators, who ran the attacks themselves; we join them by sender, receiver and time.");
{
  const hw = (W - 2 * M - 0.3) / 2, y = 1.85;
  box(s, M, y, hw, 3.7, C.white, C.navy);
  T(s, "One packet, e.g.", { x: M + 0.2, y: y + 0.1, w: hw - 0.4, h: 0.4, fontSize: 17, bold: true, valign: "middle" });
  const row = (yy, label, val, col) => { T(s, [{ text: label + "   ", options: { color: C.grey } }, { text: val, options: { bold: true, color: col } }], { x: M + 0.45, y: yy, w: hw - 0.7, h: 0.32, fontSize: 14, valign: "middle" }); };
  box(s, M + 0.2, y + 0.6, hw - 0.4, 1.05, C.ice, C.ice);
  T(s, "WHO  →  which connection", { x: M + 0.3, y: y + 0.62, w: hw - 0.6, h: 0.28, fontSize: 12, bold: true, color: C.navy });
  row(y + 0.92, "Sender (address : port)", "10.0.0.5 : 51000", C.navy);
  row(y + 1.24, "Receiver (address : port)", "93.184.216.34 : 443", C.navy);
  box(s, M + 0.2, y + 1.8, hw - 0.4, 1.4, C.tint, C.tint);
  T(s, "WHAT KIND  →  which numbers it adds", { x: M + 0.3, y: y + 1.82, w: hw - 0.6, h: 0.28, fontSize: 12, bold: true, color: C.coral });
  row(y + 2.12, "Size", "60 bytes", C.coral);
  row(y + 2.44, "Time since its connection's last packet", "2 ms", C.coral);
  row(y + 2.76, "Flag (its purpose)", "SYN = “hello, can we start?”", C.coral);
  T(s, "The time is calculated from the packets' timestamps.", { x: M + 0.2, y: y + 3.28, w: hw - 0.4, h: 0.3, fontSize: 11.5, italic: true, color: C.grey });
  const rx = M + hw + 0.3;
  box(s, rx, y, hw, 3.7, C.white, C.line);
  T(s, "The dataset has two files", { x: rx + 0.2, y: y + 0.1, w: hw - 0.4, h: 0.4, fontSize: 17, bold: true, valign: "middle" });
  T(s, [{ text: "1  Packets file (pcap): ", options: { bold: true } }, { text: "every recorded packet with the fields on the left. It does not say “attack”." }], { x: rx + 0.2, y: y + 0.6, w: hw - 0.4, h: 0.65, fontSize: 13.5 });
  T(s, [{ text: "2  Label file: ", options: { bold: true } }, { text: "written by the dataset's creators, who ran the attacks themselves." }], { x: rx + 0.2, y: y + 1.3, w: hw - 0.4, h: 0.45, fontSize: 13.5 });
  s.addTable([[{ text: "Sender", options: { bold: true, color: C.white, fill: { color: C.navy } } }, { text: "Receiver", options: { bold: true, color: C.white, fill: { color: C.navy } } }, { text: "Time", options: { bold: true, color: C.white, fill: { color: C.navy } } }, { text: "Label", options: { bold: true, color: C.white, fill: { color: C.navy } } }],
    ["10.0.0.5:51000", "93.184.216.34:443", "09:15", { text: "attack", options: { bold: true, color: C.coral } }],
    ["192.168.1.20:52344", "142.250.1.1:443", "10:02", { text: "normal", options: { bold: true, color: C.green } }]],
    { x: rx + 0.2, y: y + 1.85, w: hw - 0.4, colW: [1.6, 1.65, 0.75, hw - 0.4 - 4.0], fontFace: "Calibri", fontSize: 11.5, color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, margin: 0.05 });
  T(s, "We join the two files by sender, receiver and time, so every connection's packets get their right answer.", { x: rx + 0.2, y: y + 2.95, w: hw - 0.4, h: 0.65, fontSize: 13 });
}
banner(s, "Sender + receiver say WHICH connection.  Size, time and flag say WHAT KIND of packet.  The label file gives the RIGHT ANSWER (training only).", 5.75);

// 12 Building blocks
// rule first, then a grey "e.g." line, then an optional coral result line
const RB = (rule, eg, res) => {
  const a = [{ text: rule, options: { breakLine: true } }, { text: "e.g. " + eg + (eg ? " " : ""), options: { italic: true, color: C.grey, breakLine: !!(res && eg) } }];
  if (res) a.push({ text: res, options: { bold: true, color: C.coral } });
  return a;
};
const smallTbl = (s, head, fill, rows, x, y, w, colW) => s.addTable([head.map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: fill } } }))].concat(rows),
  { x, y, w, colW, fontFace: "Calibri", fontSize: 12, color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, margin: 0.05 });
const greyCell = (t) => ({ text: t, options: { italic: true, color: C.grey } });

s = slide("How one packet is encoded", "How the router turns one packet into numbers · followed for one SYN packet of the attacker 10.0.0.5", "MS2 · System model",
  "SAY: Let's follow one attacker, 10.0.0.5, who sends a SYN packet: 'hello, can we start?'. Step 1, Hash: sender and receiver become a slot number, here slot 57. It is like a locker: every packet of this connection goes to the same locker. Step 2, Label: three questions: small or large, fast or slow, hello or reply? This one is 'small, short, SYN'. Step 3, Look up: the code table says which 8 numbers this kind of packet adds: 9, 0, 0, 1, 0, 0, 0, 0. Step 4, Add: we add them to locker 57, which was all zeros, so it becomes 9, 0, 0, 1, 0, 0, 0, 0, and count one packet. Now the key step: the sum is accumulative. Look at the table on the right: the normal web visit, slot 112. Its first packet is a SYN, so the record becomes 9, 0, 0, 1, 0, 0, 0, 0. The second packet is a small ACK. It has the same addresses, so the hash sends it to the same slot 112, and its row is added on top: 9, 1, 0, 1, 2, 0, 0, 0. The third, a large ACK, adds its row too. This repeats for all 100 packets, and the record ends at 9, 50, 245, 1, 100, 49, 0, 0 with count 100. One hundred packets went in, and the record is still 8 numbers and a count, the same size as after the first packet. Note the order: the hash uses only the addresses and ports, to find the slot; the sum uses only the packet's kind. We never hash the sum. That is the key point: the hash only finds the record, as routers already do with NetFlow. What changes is what fills it. With sampling, a few fixed counters from 1 packet in N; with us, every packet adds its learned numbers.\n\nIF ASKED 'how can 8 numbers be enough?': each packet is one of 18 kinds, so the record is a compressed count of packet kinds, meaning sizes, flags and timing. Training chooses the rows so that what matters for attacks stays readable. We test 4, 8 and 16 numbers.\nIF ASKED 'different packets can give the same sum': yes, like any summary, including a sampled NetFlow record. The question is whether attack and normal stay apart, which is what training optimises and RQ1 and RQ2 test. Slot collisions are a separate issue: slots are emptied every 5 seconds, and we measure how often collisions happen.\n\nThe next three slides answer: where does the table come from (Phase 1), how does the router use it (Phase 2), and how is the attack found (Phase 3)?");
flow(s, [
  ["1  Hash → which slot?", RB("Sender + receiver (address, port) → hash function (e.g. CRC32) → remainder ÷ number of slots = slot. Replies go to the same slot.", "10.0.0.5:51000 ↔ 93.184.216.34:443 → 3,817,057 → ÷ 1,000 →", "slot 57")],
  ["2  Label → which kind?", RB("Size: small / medium / large. Time since the connection's last packet: short / long. Flag: SYN / ACK / other. 3 × 2 × 3 = 18 kinds.", "60 bytes · 2 ms · SYN →", "small · short · SYN")],
  ["3  Look up → numbers", RB("Find that kind's row in the code table. Each row has 8 numbers.", "row small · short · SYN →", "9, 0, 0, 1, 0, 0, 0, 0"), 1],
  ["4  Add → record", RB("Add the 8 numbers to the slot's record; count + 1. Later packets of this connection go to the same slot and add on top: a running sum.", "slot 57: 0, …, 0 →", "9, 0, 0, 1, 0, 0, 0, 0 · count 1")]], 1.85, 2.2, 12);
{
  const hw = (W - 2 * M - 0.3) / 2, y = 4.2, rx = M + hw + 0.3;
  T(s, [{ text: "The code table", options: { bold: true, color: C.coral } }, { text: "  one per router · used in step 3", options: { color: C.grey } }], { x: M, y, w: hw, h: 0.32, fontSize: 13.5 });
  smallTbl(s, ["Kind of packet", "8 numbers to add"], C.coral, [["small · short · SYN", red("9, 0, 0, 1, 0, 0, 0, 0")], ["small · short · ACK", "0, 1, 0, 0, 2, 0, 0, 0"], ["large · short · ACK", "0, 0, 5, 0, 0, 1, 0, 0"], [greyCell("… 18 kinds in total"), greyCell("…")]], M, y + 0.38, hw, [2.4, hw - 2.4]);
  T(s, [{ text: "How a record builds up", options: { bold: true } }, { text: "  slot 112, the web visit · step 4 for every packet", options: { color: C.grey } }], { x: rx, y, w: hw, h: 0.32, fontSize: 13.5 });
  smallTbl(s, ["Packet", "Row added", "Record (running sum)", "Count"], C.navy, [["1: SYN", "9, 0, 0, 1, 0, 0, 0, 0", "9, 0, 0, 1, 0, 0, 0, 0", "1"], ["2: small ACK", "0, 1, 0, 0, 2, 0, 0, 0", "9, 1, 0, 1, 2, 0, 0, 0", "2"], ["3: large ACK", "0, 0, 5, 0, 0, 1, 0, 0", "9, 1, 5, 1, 2, 1, 0, 0", "3"], [greyCell("… up to 100"), greyCell("…"), { text: "9, 50, 245, 1, 100, 49, 0, 0", options: { bold: true, color: C.coral } }, { text: "100", options: { bold: true, color: C.coral } }]], rx, y + 0.38, hw, [1.3, 1.85, 2.1, hw - 5.25]);
}
banner(s, "The hash only finds the record, as routers already do. What changes is what fills it: every packet adds its learned numbers, so the same-size record is built from all packets, not 1 in N.", 6.2);

// ---- Phases 1–3 as ONE scenario, steps 1–17 in order ----
const RECT = pres.shapes.RECTANGLE;
const phaseTrack = (s, k) => ["1  Training", "2  Router", "3  Collector"].forEach((t, i) => {
  const x = 8.75 + i * 1.33, on = i + 1 === k;
  s.addShape(RECT, { x, y: 1.45, w: 1.23, h: 0.34, fill: { color: on ? C.coral : C.white }, line: { color: on ? C.coral : C.line, width: 0.75 } });
  T(s, t, { x, y: 1.45, w: 1.23, h: 0.34, fontSize: 11.5, bold: on, color: on ? C.white : C.grey, align: "center", valign: "middle", margin: 0 });
});
const b_ = (t, col) => ({ text: t, options: { bold: true, color: col || C.navy } });
const n_ = (t) => ({ text: t });
const stepCell = (title, expl) => ({ text: expl ? [{ text: title, options: { bold: true, breakLine: true } }, { text: expl, options: { color: C.grey, fontSize: 11.5 } }] : [{ text: title, options: { bold: true } }] });
const numCell = (n) => ({ text: String(n), options: { bold: true, color: C.white, fill: { color: C.coral }, align: "center" } });
// rows: [n, title, expl, scenarioRuns]
const stepTable = (s, rows, y, rh) => {
  const head = ["#", "Step", "In our scenario"].map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: C.navy } } }));
  const body = rows.map(([n, t, e, sc]) => [numCell(n), stepCell(t, e), { text: sc }]);
  s.addTable([head].concat(body), { x: M, y, w: W - 2 * M, colW: [0.5, 4.3, W - 2 * M - 4.8], rowH: [0.36].concat(rows.map(() => rh)), fontFace: "Calibri", fontSize: 13, color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.07 });
};
const result = (s, t, y) => { s.addShape(RECT, { x: M, y, w: W - 2 * M, h: 0.45, fill: { color: C.navy }, line: { color: C.navy } }); T(s, t, { x: M + 0.2, y, w: W - 2 * M - 0.4, h: 0.45, fontSize: 14, color: C.white, valign: "middle" }); };
const SCEN = [b_("Scenario:  "), n_("the attacker "), b_("10.0.0.5", C.coral), n_(" floods the web server "), b_("93.184.216.34", C.coral), n_(" with SYNs (“can we connect?”) and never finishes, so the server's memory fills up. At the same time a user "), b_("192.168.1.20"), n_(" visits "), b_("142.250.1.1"), n_(" normally. Values are illustrative.")];

// 12 Phase 1 training
s = slide("Phase 1 · Training", "Once, on a computer, before deployment · steps 1–5 of 17", "MS2 · System model",
  "SAY: This slide and the next two follow one scenario from start to finish, in 17 steps. The attacker 10.0.0.5 floods the web server 93.184.216.34 with SYN packets, while a normal user visits another site. Phase 1 is training. It happens once, on a computer, before anything is deployed.\n\nStep 1, match labels. The dataset, for example CIC-IDS2017, has two files. The packets file has every packet's sender, receiver, size, time and flag, but it does not say 'attack'. The label file says which connections were attacks. We match the two by sender, receiver and time, so every connection gets its right answer: the attacker's connections are labelled attack, the web visit normal.\n\nStep 2, a random code table. A packet's kind is its size, time gap and flag: 3 sizes times 2 times times 3 flags gives 18 kinds. Each kind has a row of 8 numbers. Nobody knows good numbers yet, so we start with random ones. The SYN row starts as 3, 2, 4, 0, 1, 5, 2, 3.\n\nStep 3, encode. For every packet of every connection we run the router's four steps in software: hash, kind, look up, add. Each connection becomes one record of 8 numbers plus a packet count. Each attack connection has one SYN, so its record is just the SYN row. The web visit's 100 packets add up to 151, 202, 251 and so on.\n\nStep 4, guess and compare. The detector is a small neural network, and it also starts random. It reads each record, its count, and how many records went to the same receiver, but never the addresses, and gives a score from 0 to 100 percent. Above 50 means attack. For the attack connections it says 40 percent, so 'normal', but the label says attack. That is a big error.\n\nStep 5, adjust, repeat, freeze. For every number in the table and in the detector, the computer works out whether making it a little bigger or a little smaller lowers the error, and moves it a little that way. This is gradient descent, and the table and the detector are adjusted together. Then we encode again, guess again and compare again, thousands of times. Attacks push the numbers one way, normal traffic pushes them the other way. When the error stops falling, we freeze everything. The SYN row is now 9, 0, 0, 1, 0, 0, 0, 0. The attack connections score 97 percent and the web visit 3 percent: both right. The frozen table goes to the router, and the frozen detector goes to the collector.");
phaseTrack(s, 1);
box(s, M, 1.95, W - 2 * M, 0.62, C.ice, C.ice);
T(s, SCEN, { x: M + 0.15, y: 1.95, w: W - 2 * M - 0.3, h: 0.62, fontSize: 13, valign: "middle" });
stepTable(s, [
  [1, "Collect labelled traffic", "Packets + which connections are attacks (e.g. CIC-IDS2017)", [b_("10.0.0.5 → 93.184.216.34", C.coral), n_(":  many 1-SYN connections, label "), b_("attack", C.coral), { text: "", options: { breakLine: true } }, b_("192.168.1.20 → 142.250.1.1"), n_(":  a web visit, label "), b_("normal", C.green)]],
  [2, "Start with a random code table", "One row of 8 numbers per packet kind (18 kinds)", [n_("SYN row = "), b_("(3, 2, 4, 0, 1, 5, 2, 3)"), n_("     the other 17 rows: also random")]],
  [3, "Encode every connection", "Record = sum of the rows of its packets", [n_("Each attack connection (1 SYN): "), b_("(3, 2, 4, 0, 1, 5, 2, 3)"), { text: "", options: { breakLine: true } }, n_("Web visit (1 SYN + 50 small ACK + 49 large ACK): "), b_("(151, 202, 251, 199, 197, 154, 252, 151)")]],
  [4, "Detector guesses, compare with the label", "", [n_("Attack connections → "), b_("40%"), n_(" = “normal”, but the label says attack → "), b_("✗ error", C.coral)]],
  [5, "Adjust, repeat thousands of times, freeze", "Table and detector change a little each time", [n_("SYN row ends at "), b_("(9, 0, 0, 1, 0, 0, 0, 0)", C.coral), n_(".  The detector has learned: many SYN-only records to one receiver = attack → "), b_("97% ✓", C.green)]]],
  2.7, 0.64);
result(s, "Result: the trained code table goes to the router (Phase 2); the trained detector goes to the collector (Phase 3).", 6.35);

// 13 Phase 2 router
s = slide("Phase 2 · Router", "Live, for every packet · same scenario · steps 6–11 of 17", "MS2 · System model",
  "SAY: Phase 2 is the router, working live. It has the frozen table from Phase 1 and a small memory of slots, for example 1,000, all starting at zero. It learns nothing; it only reads the table.\n\nStep 6, a packet arrives: sender 10.0.0.5 port 51000, receiver 93.184.216.34 port 443, 60 bytes, a SYN, 2 milliseconds after the previous packet. The router forwards it to its destination unchanged. The next steps only update a record on the side.\n\nStep 7, hash. Sender and receiver go through a hash function, here CRC32, and the remainder after dividing by 1,000 is the slot: 57. Every packet of this connection, including the replies, lands in the same slot.\n\nStep 8, classify. 60 bytes is small, 2 milliseconds is short, and the flag is SYN, so the kind is small, short, SYN.\n\nStep 9, look up. The frozen table gives that kind's 8 numbers: 9, 0, 0, 1, 0, 0, 0, 0.\n\nStep 10, add. Slot 57 goes from all zeros to 9, 0, 0, 1, 0, 0, 0, 0, and its count to 1. Steps 6 to 10 repeat for every packet.\n\nStep 11. Every 5 seconds the router sends all records to the collector and empties the slots. The attacker uses a new port for every SYN, so each SYN is its own connection with its own record: 500 records of 9, 0, 0, 1, 0, 0, 0, 0 with count 1, all going to the same server. The web visit's 100 packets form one record: 9, 50, 245, 1, 100, 49, 0, 0 with count 100. Every packet was counted. With 1-in-100 sampling, the collector would have seen only about 5 of these 500 SYNs.");
phaseTrack(s, 2);
stepTable(s, [
  [6, "A packet arrives", "", [b_("10.0.0.5:51000 → 93.184.216.34:443", C.coral), n_("  ·  60 bytes  ·  SYN  ·  2 ms after the previous packet")]],
  [7, "Hash → slot", "Sender + receiver → which record to update", [n_("→ "), b_("slot 57")]],
  [8, "Classify → packet kind", "Size · time gap · flag", [n_("60 bytes = small, 2 ms = short, SYN → "), b_("small · short · SYN")]],
  [9, "Look up → row", "In the trained table from step 5", [n_("small · short · SYN → "), b_("(9, 0, 0, 1, 0, 0, 0, 0)", C.coral)]],
  [10, "Add → record", "The packet goes on unchanged", [n_("slot 57:  (0, 0, 0, 0, 0, 0, 0, 0) + (9, 0, 0, 1, 0, 0, 0, 0) = "), b_("(9, 0, 0, 1, 0, 0, 0, 0)"), n_(",  count 1")]],
  [11, "Every 5 s: send all records, empty the slots", "Every packet is counted, none skipped", [n_("Attacker (new port per SYN) → "), b_("500 records (9, 0, 0, 1, 0, 0, 0, 0), count 1", C.coral), n_(" → 93.184.216.34"), { text: "", options: { breakLine: true } }, n_("Web visit → "), b_("1 record (9, 50, 245, 1, 100, 49, 0, 0), count 100"), n_(" → 142.250.1.1")]]],
  1.95, 0.66);
result(s, "With 1-in-100 sampling the collector would see about 5 of the 500 SYNs. Here it receives all 500.", 6.35);

// 14 Phase 3 collector
s = slide("Phase 3 · Collector", "Live, every 5 seconds · same scenario · steps 12–17 of 17", "MS2 · System model",
  "SAY: Phase 3 is the collector, every 5 seconds. It has the frozen detector from Phase 1 and a threshold of 50 percent, which can be changed. Nothing is learned here either.\n\nStep 12, the records arrive: 501 of them, each with its connection's name, 8 numbers and a count.\n\nStep 13, count per receiver. The collector counts how many records went to each receiver: 500 to 93.184.216.34 and 1 to 142.250.1.1. This matters because one record of 9, 0, 0, 1 with count 1 looks like the start of a normal visit. Only 500 of them going to the same receiver show that it is a flood.\n\nStep 14, the detector scores each record. It reads the 8 numbers, the count and this receiver count, never the addresses. The attack records get 97 percent, the web visit 3 percent. It can do this because in Phase 1 it saw thousands of labelled records and learned which patterns mean attack. Nobody gave it rules.\n\nStep 15, decide. Above 50 percent is attack, so 97 is attack and 3 is normal.\n\nStep 16, alert. For the attack records, the collector takes the addresses from the same records, which the detector never used, and raises one alert: 93.184.216.34 is under a SYN flood from 10.0.0.5. The web visit gets no alert.\n\nStep 17 happens only in our experiments. There is no operator, so every decision is checked against the label file. Counting over all connections gives recall, precision, F1 and the false-alarm rate, the metrics on slide 16. That is the whole process, from the dataset to the alert.");
phaseTrack(s, 3);
stepTable(s, [
  [12, "Records arrive", "", [n_("500 × "), b_("(9, 0, 0, 1, 0, 0, 0, 0) · count 1", C.coral), n_(" → 93.184.216.34"), { text: "", options: { breakLine: true } }, n_("1 × "), b_("(9, 50, 245, 1, 100, 49, 0, 0) · count 100"), n_(" → 142.250.1.1")]],
  [13, "Count records per receiver", "", [n_("93.184.216.34: "), b_("500", C.coral), n_("     142.250.1.1: "), b_("1")]],
  [14, "Detector gives each record a score", "Reads numbers, packet count, receiver count; not the addresses", [n_("(9, 0, 0, 1, 0, 0, 0, 0) · 1 packet · 500 to receiver → "), b_("97%", C.coral), { text: "", options: { breakLine: true } }, n_("(9, 50, 245, 1, 100, 49, 0, 0) · 100 packets · 1 to receiver → "), b_("3%", C.green)]],
  [15, "Decide", "Threshold 50% (adjustable)", [n_("97% → "), b_("attack", C.coral), n_("          3% → "), b_("normal", C.green)]],
  [16, "Alert", "Uses the addresses in the records", [b_("“93.184.216.34 is under a SYN flood from 10.0.0.5”", C.coral)]],
  [17, "Check against the label (experiments only)", "Gives recall, precision, F1", [n_("attack caught "), b_("✓", C.green), n_("     web visit not flagged "), b_("✓", C.green)]]],
  1.95, 0.66);
result(s, "From the dataset (step 1) to the alert (step 16): one table, every packet counted, one detector.", 6.35);

// 15 Experimental design
s = slide("Experimental design", "Everything is replayed in software from recorded packets", "MS2 · Experimental method",
  "SAY: This is how we will test the idea. There is no real router: everything is replayed in software from recorded packets, so every method sees exactly the same traffic.\n\nDatasets: CIC-IDS2017, CSE-CIC-IDS2018 and UNSW-NB15. They are public, they contain the raw packets, and they have a label for every connection, which we need both for training and for checking the results.\n\nSplit: we train on the earlier days and test on the later days. So the detector is tested on traffic it has never seen, the same as in a real network.\n\nReport sizes: this is how we keep the comparison fair. We measure how much data a router would send with 1-in-10, 1-in-100 and 1-in-1,000 sampling, and we give our method exactly the same amount. So any improvement comes from what is in the report, not from sending more.\n\nWe compare four versions with the same report size. First, sampling, which is today's practice. Second, a hand-designed summary, our rebuild of the SketchFeature design, which is the closest prior work. Third, ours, with the learned table. Fourth, full records with no size limit, used only as an upper bound.\n\nDetectors: Random Forest, XGBoost and a small neural network, each trained on every version. This shows that the benefit comes from the encoding and not from one particular detector.\n\nAlso varied: the number of values per row (4, 8 and 16), the number of packet kinds, and a version that also uses the previous packet's kind to capture order. These show which design choices matter.");
grid(s, [["Datasets", "CIC-IDS2017, CSE-CIC-IDS2018, UNSW-NB15. Public, with raw packets and a label per connection."],
  ["Split", "Earlier days for training, later days for testing, so test attacks are never seen."],
  ["Report sizes", "The amount of data that 1-in-10, 1-in-100 and 1-in-1,000 sampling would send."],
  ["Detectors", "Random Forest, XGBoost and a small neural network."]], 1.95, 1.75, 2, 16);
T(s, "Also varied: encoding size (4, 8, 16 numbers), number of packet kinds, and an optional version that also uses the previous packet's kind to capture order.", { x: M, y: 5.95, w: W - 2 * M, h: 0.6, fontSize: 13.5, italic: true, color: C.grey });

// 16 Evaluation
s = slide("Evaluation", "Planned; no results yet", "MS2 · Evaluation plan",
  "SAY: These are the metrics we will report. There are no results yet; this is the plan.\n\nRecall: of all real attacks, how many did we catch? In our scenario, did we catch the SYN flood? This is the main metric, because sampling mostly hurts by missing attacks.\n\nPrecision: of all our alarms, how many were real attacks? For example, the web visit must not raise an alarm.\n\nF1 combines recall and precision into one number, so a method cannot look good by doing well on only one of them.\n\nFalse-alarm rate: how often normal traffic is called an attack. This matters in practice, because operators stop trusting a system with too many false alarms.\n\nArea under the precision–recall curve: the threshold of 50 percent is only a default. This metric measures how good the detector is at every threshold, so the comparison does not depend on that one choice.\n\nOne fairness rule: an attack connection that sampling never sees is counted as a missed attack, not left out. Otherwise sampling would look better than it really is.\n\nHow this answers the research questions. RQ1: ours and the hand-designed summary against sampling, at the same report size, for each attack type. RQ2: ours against the hand-designed summary at the same report size, which shows whether learning the table helps.");
tbl(s, [["Metric", "Question it answers"],
  ["Recall", "Of all real attacks, how many did we catch?"],
  ["Precision", "Of all our alarms, how many were real?"],
  ["F1", "One number that balances recall and precision"],
  ["False-alarm rate", "How often is normal traffic called an attack?"],
  ["Area under the precision–recall curve", "How good is the detector at every threshold, not only at 50%?"]], [4.4, 7.53], 2.0, 18, 0.72);

// 18 Closing
s = pres.addSlide({ masterName: "DARK" });
T(s, "Thank you, questions?", { x: M, y: 2.6, w: 12, h: 1.0, fontSize: 40, bold: true, color: C.white, valign: "middle" });
T(s, "Every packet encoded at the router, learned for attack detection", { x: M, y: 3.7, w: 12, h: 0.6, fontSize: 20, color: "DCE6F2" });
T(s, NAMES, { x: M, y: 5.9, w: 8, h: 0.4, fontSize: 15, color: "AFC3DB" });

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
