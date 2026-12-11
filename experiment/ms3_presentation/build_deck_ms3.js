// MS3 deck: experimental setup, first results, interpretation, problems, plan before MS4.
// Same visual style as the MS1/MS2 deck (ms1&ms2/build/build_deck_encoding.js).
// Run from this folder: NODE_PATH=<folder with pptxgenjs>/node_modules node build_deck_ms3.js
// Figures come from make_deck_figures.py (run that first).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const OUT = path.join(__dirname, "MS3_Experimental_Results.pptx");
const FIG = path.join(__dirname, "figures");
const C = { bg: "F6F5EF", navy: "14213D", coral: "C8553D", teal: "2A7F8E", grey: "5B6B7F", white: "FFFFFF", tint: "FBE5DF", line: "D9D6CC", ice: "E8EEF5", green: "2E7D32" };
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "MS3: Experimental results - Beyond 1-in-N";
const W = 13.33, M = 0.7;
pres.defineSlideMaster({ title: "LIGHT", background: { color: C.bg }, slideNumber: { x: 12.3, y: 6.95, w: 0.5, h: 0.3, fontSize: 11, color: C.grey, align: "right" } });
pres.defineSlideMaster({ title: "DARK", background: { color: C.navy } });

const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: "Calibri", fontSize: 16, color: C.navy, valign: "top", margin: 0.06 }, o));
const box = (s, x, y, w, h, fill, line) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: fill || C.white }, line: { color: line || C.line, width: 0.75 } });
const arrow = (s, x1, y1, x2, y2, col) => s.addShape(pres.shapes.LINE, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color: col || C.grey, width: 1.5, endArrowType: "triangle" } });
function slide(title, sub, tag, notes) {
  const s = pres.addSlide({ masterName: "LIGHT" });
  box(s, 10.0, 0.4, 2.65, 0.42, C.white, C.line);
  T(s, tag, { x: 10.0, y: 0.4, w: 2.65, h: 0.42, fontSize: 12, bold: true, align: "center", valign: "middle", margin: 0 });
  T(s, title, { x: M, y: 0.75, w: 9.2, h: 0.7, fontSize: 30, bold: true, valign: "middle" });
  if (sub) T(s, sub, { x: M, y: 1.42, w: 11.9, h: 0.4, fontSize: 15, italic: true, color: C.grey });
  if (notes) s.addNotes(notes);
  return s;
}
const banner = (s, text, y) => { box(s, M, y, W - 2 * M, 0.62, C.navy, C.navy); T(s, text, { x: M + 0.2, y, w: W - 2 * M - 0.4, h: 0.62, fontSize: 15, italic: true, color: C.white, valign: "middle" }); };
const tbl = (s, rows, colW, y, fs, rh, x, w) => s.addTable(rows.map((r, i) => r.map((c) => (i === 0 ? { text: c, options: { bold: true, color: C.white, fill: { color: C.navy } } } : (typeof c === "string" ? { text: c } : c)))),
  Object.assign({ x: x || M, y, w: w || W - 2 * M, colW, fontFace: "Calibri", fontSize: fs || 13, color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.06 }, rh ? { rowH: rows.map(() => rh) } : {}));
const red = (t) => ({ text: t, options: { color: C.coral, bold: true } });
const bold = (t) => ({ text: t, options: { bold: true } });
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
const bullets = (items) => items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 5 } }));
// picture that keeps its shape, centred in the box (x, y, w, h)
function pic(s, file, x, y, w, h) {
  const b = fs.readFileSync(path.join(FIG, file));
  const pw = b.readUInt32BE(16), ph = b.readUInt32BE(20);
  const sc = Math.min(w / pw, h / ph), iw = pw * sc, ih = ph * sc;
  s.addImage({ path: path.join(FIG, file), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih });
}
const NAMES = "Youssef Araby  •  Rodaina Hebishy";

// 1 Title
let s = pres.addSlide({ masterName: "DARK" });
T(s, "MS3 · Experimental results", { x: M, y: 1.6, w: 8, h: 0.4, fontSize: 16, color: "AFC3DB" });
T(s, "Beyond 1-in-N: A Learned Packet Encoding for Attack Detection from Router Telemetry", { x: M, y: 2.0, w: 12, h: 1.5, fontSize: 36, bold: true, color: C.white, valign: "middle" });
T(s, "First results: the same report size, far more attacks caught", { x: M, y: 3.6, w: 12, h: 0.6, fontSize: 22, color: "DCE6F2" });
T(s, NAMES, { x: M, y: 5.9, w: 8, h: 0.4, fontSize: 15, color: "AFC3DB" });
s.addNotes("Today we show the first results of our experiment. In one sentence: when both methods send the same number of bytes, our report lets the detector catch far more attacks than sampling 1 packet in N.");

// 2 Recap (+ today's outline in the subtitle)
s = slide("Recap: what we compare", "From MS1 and MS2 · today: our encoding on our data, setup, first results, interpretation, problems, plan", "MS1–MS2 · Recap",
  "Today we show the experimental setup, the first results, what they mean, the problems we met, and what we finish before MS4. First a one-slide reminder. Today, the router keeps only 1 packet in N and throws the rest away, so many attacks never reach the detector. Our method keeps every packet: each packet adds a few learned numbers into one of a few shared summaries. The fair test is that both reports have exactly the same size. MS3 tests RQ1. RQ2, the comparison with a hand-designed summary, is planned for MS4.");
card(s, M, 2.0, 5.85, 2.3, "Today's method: keep 1 packet in N", [
  { text: "The router keeps 1 packet in N and throws the rest away.", options: { breakLine: true } },
  { text: "Report: 8 counters per connection that had a kept packet.", options: { breakLine: true } },
  red("Weak point: attacks whose packets were all thrown away are never seen.")], false, 15.5);
card(s, M + 6.08, 2.0, 5.85, 2.3, "Our method: keep every packet", [
  { text: "Every packet adds its learned 8 numbers into one of a few shared summaries.", options: { breakLine: true } },
  { text: "Report: the shared summaries (8 numbers + a count each).", options: { breakLine: true } },
  red("Weak point: several connections share one summary.")], true, 15.5);
tbl(s, [["", "Research question", "Status"],
  ["RQ1", "For the same report size, does a summary of every packet catch more attacks than sampling 1 in N?", red("Tested in MS3")],
  ["RQ2", "Does a summary learned for attack detection beat a fixed (hand-designed) design?", "Planned for MS4"]], [0.9, 8.8, 2.23], 4.55, 14, 0.5);
banner(s, "The fair test: both methods send exactly the same bytes every 5 s, and the same AI detectors read both.", 6.15);

// 3 Our encoding on our data, in 4 steps (+ step 3 up close: 100 packets added into one summary)
s = slide("Our encoding on our data, in 4 steps",
  "What the router does with every packet · our data: 9.5 million packets · 8 shared summaries = 392 bytes every 5 s", "MS3 · Our method",
  "This slide shows what the router does with every packet, in 4 steps. " +
  "Step 1: the addresses and ports go through a hash, and the result picks one of 8 shared summaries; in our data about 120 connections share one summary in 5 seconds. " +
  "Step 2: the packet's size, gap and flag give one of 18 kinds; for example 99 percent of PortScan packets are small SYN or small 'other' packets. " +
  "Step 3 is the key step, shown up close below: each packet adds its kind's 8 learned numbers into its summary. " +
  "Take one web visit with 100 packets: 1 SYN, 50 small ACK and 49 large ACK. The SYN adds its row once, the small ACK row is added 50 times, the large ACK row 49 times. " +
  "Summed up, the summary holds 9, 50, 245, 1, 100, 49, 0, 0 and a count of 100. So 100 packets went in, and still only 8 numbers and one count come out. " +
  "These numbers are for illustration; the real learned numbers are decimals. " +
  "Step 4: every 5 seconds the 8 shared summaries are sent, 392 bytes, about the same as today's method keeping 1 packet in 100, then emptied. " +
  "Because no packet is thrown away, Random Forest caught 86 of 100 attack connections with ours, and 10 with today's method.");
{
  const b = bold;
  const rows = [
    ["1", "Pick a summary", "Addresses + ports → hash → one of 8 shared summaries",
     [{ text: "About " }, b("120 connections share one summary"), { text: " in 5 s" }]],
    ["2", "Name the kind", "Size + gap + flag → one of 18 kinds",
     [{ text: "Normal: mostly ACK · " }, b("PortScan: 99% small SYN / other")]],
    ["3", "Add", "Add the kind's 8 learned numbers into the summary",
     [{ text: "9.5 million packets, " }, b("none thrown away")]],
    ["4", "Send", "Every 5 s: send the summaries, reset them",
     [b("8 × 49 B = 392 B"), { text: "  (today: 372 B)" }]],
  ];
  const hdr = ["", "Step", "What happens", "In our data"].map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: C.navy } } }));
  const body = rows.map((r, i) => { const f = { color: i === 2 ? C.tint : C.white }; return [
    { text: r[0], options: { bold: true, color: C.coral, align: "center", fontSize: 17, fill: f } },
    { text: r[1], options: { bold: true, fill: f } }, { text: r[2], options: { fill: f } }, { text: r[3], options: { fill: f } }]; });
  s.addTable([hdr, ...body], { x: M, y: 1.85, w: W - 2 * M, colW: [0.6, 2.0, 4.6, 4.73], fontFace: "Calibri", fontSize: 14,
    color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.03,
    rowH: [0.38, 0.42, 0.42, 0.42, 0.42] });
  box(s, M, 4.15, W - 2 * M, 1.85, C.tint, C.coral);
  T(s, [b("Step 3 up close: "), { text: "one web visit, 100 packets, all added into ONE summary" },
        { text: "   (numbers for illustration; the learned ones are decimals)", options: { italic: true, color: C.grey, fontSize: 12 } }],
    { x: M + 0.15, y: 4.18, w: W - 2 * M - 0.3, h: 0.36, fontSize: 15, valign: "middle" });
  const ph = ["Packets", "Kind's 8 numbers", "×", "Added into the summary"].map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: C.coral } } }));
  const pr = [
    ["1 SYN", "9, 0, 0, 1, 0, 0, 0, 0", "× 1", "9, 0, 0, 1, 0, 0, 0, 0"],
    ["50 small ACK", "0, 1, 0, 0, 2, 0, 0, 0", "× 50", "0, 50, 0, 0, 100, 0, 0, 0"],
    ["49 large ACK", "0, 0, 5, 0, 0, 1, 0, 0", "× 49", "0, 0, 245, 0, 0, 49, 0, 0"],
  ].map((r) => [{ text: r[0] }, { text: r[1] }, { text: r[2], options: { align: "center" } }, { text: r[3] }]);
  const tot = [{ text: "The summary sends", options: { bold: true, color: C.coral } }, { text: "", options: {} }, { text: "=", options: { align: "center", bold: true } },
    { text: "9, 50, 245, 1, 100, 49, 0, 0   + count 100", options: { bold: true, color: C.coral } }];
  s.addTable([ph, ...pr, tot], { x: M + 0.15, y: 4.55, w: W - 2 * M - 0.3, colW: [2.2, 3.4, 0.8, 5.23], fontFace: "Calibri", fontSize: 12.5,
    color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.02,
    rowH: [0.27, 0.27, 0.27, 0.27, 0.28] });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 6.2, w: W - 2 * M, h: 0.5, fill: { color: C.navy }, line: { color: C.navy } });
  T(s, "100 packets in → still 8 numbers + 1 count out.   Random Forest: ours caught 86 of 100 attacks, today's method 10.", { x: M + 0.2, y: 6.2, w: W - 2 * M - 0.4, h: 0.5, fontSize: 15, italic: true, color: C.white, valign: "middle" });
}

// 4 Setup: dataset, topology (3 boxes: Internet -> our router -> company) and scenario
s = slide("Setup 1: dataset, topology and scenario", "One real recorded day of a company network under attack", "MS3 · Setup",
  "We use the public CIC-IDS2017 dataset, Friday 7 July 2017. The topology is the network where this dataset was recorded, simplified: " +
  "the attackers are on the internet, the company network with a web server and office PCs is the victim, and every packet was recorded at the entrance between them. " +
  "The CIC-IDS2017 researchers built this network. We simulate the router in software at that entrance, the recording spot: this is called trace-driven simulation, the usual way to test router methods, because real routers cannot be reprogrammed for research. Our code does exactly what the router would do, packet by packet, in time order. A real company looks the same: a router at the entrance sees every packet going in and out. " +
  "Our code reads the recording packet by packet, exactly as this router would, and runs today's method and ours on the same packets, so the comparison is fair. " +
  "The day has normal traffic plus three attacks: Bot in the morning, PortScan and DDoS in the afternoon; 9.5 million packets in about 397 thousand connections. " +
  "We split by connection, 70 percent for training and 30 percent for testing, which gives 113,859 test connections.");
{
  T(s, [{ text: "TOPOLOGY", options: { bold: true, color: C.coral } }, { text: "  ·  the network where CIC-IDS2017 was recorded (simplified)", options: { color: C.grey } }],
    { x: M, y: 1.88, w: 11.9, h: 0.3, fontSize: 12 });
  const tb = (x, w, title, sub, hl) => { box(s, x, 2.2, w, 0.85, hl ? C.tint : C.white, hl ? C.coral : C.line);
    T(s, title, { x, y: 2.23, w, h: 0.4, fontSize: 17, bold: true, align: "center", valign: "middle", color: hl ? C.coral : C.navy });
    T(s, sub, { x, y: 2.61, w, h: 0.36, fontSize: 13, align: "center", valign: "middle", color: C.grey }); };
  const arr = (x1, x2) => s.addShape(pres.shapes.LINE, { x: x1, y: 2.62, w: x2 - x1, h: 0, line: { color: C.grey, width: 2, endArrowType: "triangle" } });
  tb(M, 3.4, "Internet", "the attackers are here");
  arr(M + 3.5, M + 4.2);
  tb(M + 4.3, 3.33, "Router", "every packet passes here (recorded)", true);
  arr(M + 7.73, M + 8.43);
  tb(M + 8.53, 3.4, "Company network", "web server + office PCs (victims)");
  T(s, [{ text: "The CIC-IDS2017 researchers built this network and recorded every packet at its entrance. " }, bold("We simulate the router in software on this recording."), { text: "", options: { breakLine: true } },
        { text: "Trace-driven simulation: the usual way to test router methods. A real company's router sits at the same spot.", options: { italic: true, color: C.grey } }],
    { x: M, y: 3.1, w: W - 2 * M, h: 0.6, fontSize: 14, valign: "middle" });
  const rows = [
    ["Dataset", [bold("CIC-IDS2017"), { text: ", public · Friday 7 July 2017 · 8 hours" }]],
    ["How we run it", [{ text: "The simulated router reads the recording packet by packet and runs " }, bold("both methods on the same packets")]],
    ["Scenario", [{ text: "Normal traffic all day + 3 attacks: " }, bold("Bot"), { text: " (morning), " }, bold("PortScan"), { text: " and " }, bold("DDoS"), { text: " (afternoon)" }]],
    ["Size", [bold("9.5 million packets"), { text: " in " }, bold("396,924 connections")]],
    ["Train / test", [{ text: "70% / 30%, by connection (a connection is never in both) · " }, bold("113,859 test connections")]],
  ];
  const hdr = ["Fact", "Value"].map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: C.navy } } }));
  const body = rows.map((r) => [{ text: r[0], options: { bold: true } }, { text: r[1] }]);
  s.addTable([hdr, ...body], { x: M, y: 3.82, w: W - 2 * M, colW: [2.3, 9.63], fontFace: "Calibri", fontSize: 15,
    color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.08,
    rowH: [0.36, 0.4, 0.4, 0.4, 0.4, 0.4] });
  banner(s, "Same recording, same packets for both methods: a fair comparison.", 6.35);
}

// 5 Setup 2: tools and settings (one short table; byte details in the notes)
s = slide("Setup 2: tools and settings", "The same settings for both methods; only the report changes", "MS3 · Setup",
  "Both methods use the same pipeline, tools, detectors and metrics; only the report changes. The pipeline is six Python scripts run in order: get data, read packets, label, today's method, our method, results. " +
  "Today's method keeps 1 packet in N and reports only the connections that had a kept packet, one 45-byte record each: a 13-byte key with addresses, ports and protocol, plus 8 counters of 4 bytes (packets, bytes, SYN, ACK, FIN, RST, PSH, duration). " +
  "Our method keeps every packet and sums all connections into a few shared summaries of 49 bytes each: the same key, 8 learned numbers and a count. " +
  "We measured how many bytes today's report needs every 5 seconds and gave our method the same bytes. For example, at 1 in 100 about 170 connections are active in 5 seconds but only about 8 had a kept packet, so today's report is about 8 times 45, 372 bytes, and the other connections vanish. We use 8 shared summaries, 392 bytes, and every connection is summed into them. " +
  "At 1 in 10 it is 2,378 bytes and 49 summaries; at 1 in 1000 it is 46 bytes and 1 summary. " +
  "Our table is learned with PyTorch together with a small network (9, 32, 16, 4 neurons, 20 rounds, Adam 0.01) and then frozen. 3 sizes times 2 methods times 3 detectors gives 18 runs; we also ran a reference with every packet kept and a smaller 18-byte summary.");
{
  const hdr = ["", "Today's method", "Our method"].map((h) => ({ text: h, options: { bold: true, color: C.white, fill: { color: C.navy } } }));
  const P = { fill: { color: C.tint } };
  const lab = (t) => ({ text: t, options: { bold: true } });
  const rows = [
    [lab("Pipeline"), { text: "get data → read packets → label → today's method → our method → results", options: { colspan: 2 } }],
    [lab("Tools"), { text: "NumPy, pandas, scikit-learn, XGBoost" }, { text: "NumPy, pandas, scikit-learn, XGBoost + PyTorch", options: P }],
    [lab("What is kept"), { text: "1 packet in N" }, { text: [bold("every packet")], options: P }],
    [lab("What is reported"), { text: "only connections with a kept packet" }, { text: "all connections, in a few shared summaries", options: P }],
    [lab("Report size every 5 s"),
      { text: [{ text: "keep 1 in 10  →  2,378 bytes", options: { breakLine: true } }, { text: "keep 1 in 100  →  372 bytes", options: { breakLine: true } }, { text: "keep 1 in 1000  →  46 bytes" }] },
      { text: [{ text: "49 shared summaries  =  2,401 bytes", options: { breakLine: true } }, { text: "8 shared summaries  =  392 bytes", options: { breakLine: true } }, { text: "1 shared summary  =  49 bytes" }], options: P }],
    [lab("Detectors"), { text: "Random Forest, XGBoost, neural network" }, { text: "Random Forest, XGBoost, neural network", options: P }],
    [lab("Metrics"), { text: "recall, precision, F1, false alarms, AUPRC" }, { text: "recall, precision, F1, false alarms, AUPRC", options: P }],
  ];
  s.addTable([hdr, ...rows], { x: M, y: 1.9, w: W - 2 * M, colW: [2.7, 4.75, 4.48], fontFace: "Calibri", fontSize: 15,
    color: C.navy, fill: { color: C.white }, border: { type: "solid", pt: 0.5, color: C.line }, valign: "middle", margin: 0.06,
    rowH: [0.38, 0.43, 0.43, 0.43, 0.43, 1.0, 0.43, 0.43] });
  banner(s, "Report size = the router's budget. Same budget for both; only what is inside changes.  3 sizes × 2 methods × 3 detectors = 18 runs.", 6.3);
}

// 6 Result 1: main figure
s = slide("Result 1: same report size, far more attacks caught", "All 5 MS2 metrics, Random Forest; compare the same shade on both sides", "MS3 · First results",
  "Left is today's method, right is ours; the same shade means the same report size. The green arrows under each metric say which way is better: higher for recall, precision, F1 and AUPRC, lower for false alarms. Look at recall, attacks caught out of 100: today 49, 10 and 1; ours 94, 86 and 77. Precision, F1 and AUPRC are also higher for ours. The one place we lose is false alarms at the smaller sizes, up to 32 out of 100 normal connections with one summary, against 1 for today's method. One summary holds every connection: when an attack is in it, the whole summary looks like an attack, so the normal connections in it are flagged too. Slide 10 checks this fairly, with equal false alarms.");
pic(s, "deck_fig_all_metrics_random_forest.png", M, 1.8, W - 2 * M, 4.2);
box(s, M, 6.12, W - 2 * M, 0.6, C.tint, C.coral);
T(s, [red("Why more false alarms?  →  "),
      { text: "Our summary holds every connection. When an attack is in it, the whole summary looks like an attack, so normal connections are flagged too." }],
  { x: M + 0.12, y: 6.12, w: W - 2 * M - 0.24, h: 0.6, fontSize: 14, valign: "middle" });

// 7 Result 2: XGBoost
s = slide("Result 2: XGBoost tells the same story", "Same figure, second detector (XGBoost, as planned in MS2)", "MS3 · First results",
  "With XGBoost, the detector we planned in MS2, the picture is the same: today's method drops to 1 attack in 100 at the tiny size, ours still catches 83 or more. Green arrows under each metric show which way is better: higher for recall, precision, F1 and AUPRC, lower for false alarms. XGBoost raises more false alarms with our report than Random Forest does: 21, 41 and 50 out of 100.");
pic(s, "deck_fig_all_metrics_xgboost.png", M, 1.84, W - 2 * M, 4.9);

// 8 Result 3: Neural network
s = slide("Result 3: the neural network tells the same story", "Same figure, third detector", "MS3 · First results",
  "The small neural network catches the most attacks with our report, 99, 97 and 89 out of 100, but it also raises the most false alarms, 31, 61 and 67 out of 100. Across the three detectors, Random Forest gives the best balance, so it is our main detector.");
pic(s, "deck_fig_all_metrics_neural_network.png", M, 1.84, W - 2 * M, 4.9);

// 9 Result 4: vanished attacks (extra measure, not an MS2 metric); chart + 3 cards
s = slide("Result 4: attacks that vanish before the detector", "Extra measure (not one of the 5 MS2 metrics): it explains why today's method catches so few", "MS3 · First results",
  "This is an extra measure, not one of the five MS2 metrics. An attack connection vanishes when the router keeps none of its packets: it is not in the report at all, so the detector never sees it. That is not a detection mistake; the detector never had a chance. " +
  "Attack connections are short; a PortScan connection is usually one or two packets, so if the router keeps 1 packet in 100, almost never one of them is kept. " +
  "The chart shows today's method: out of 100 attack connections, how many vanished, for each attack and each sampling rate. At 1 in 100: 89 for Bot, 98 for PortScan, 81 for DDoS. DDoS vanishes less at 1 in 10 because its connections have more packets. " +
  "With our method the answer is 0 at every size, because every packet is added into a summary; that is why there are no blue bars. " +
  "This explains slide 6: at 1 in 100, about 89 of 100 attack connections vanish, so today's method can catch at most about 11 of 100, and it caught 10.");
T(s, [bold("Today's method: "), { text: "attack connections that vanished, out of 100  " }, { text: "(▼ lower = better)", options: { color: C.green, bold: true } }],
  { x: M, y: 1.85, w: 7.6, h: 0.36, fontSize: 14 });
pic(s, "deck_fig_vanished.png", M, 2.25, 7.6, 3.9);
card(s, 8.55, 1.85, 4.08, 1.38, "What \"vanished\" means", "The router kept none of the connection's packets, so it is not in the report. The detector never sees it.", false, 13);
card(s, 8.55, 3.33, 4.08, 1.38, "Why it happens", "Attack connections are short: a PortScan connection is 1–2 packets. Keep 1 in 100 → almost never one is kept.", false, 13);
card(s, 8.55, 4.81, 4.08, 1.34, "Our method: 0 vanished", "Every packet is added into a summary, so every attack connection reaches the detector, at every size.", true, 13);
banner(s, "This explains slide 6: at 1 in 100, 89 of 100 attack connections vanish, so today can catch at most ~11. It caught 10.", 6.25);

// 10 Result 5: same false alarms
s = slide("Result 5: a fairer check with equal false alarms", "We raised our alarm bar until our false alarms equal today's, then counted again (Random Forest)", "MS3 · First results",
  "Our method raises more false alarms, so we made the check fairer. We made our detector stricter until its false alarms were equal to today's, and counted the attacks caught again. At the two bigger sizes ours still wins clearly. With one summary for the whole network it cannot point to the attacker, but it can still say that an attack is happening in these 5 seconds.");
tbl(s, [["Report size", "False alarms (both)", "Bot caught", "PortScan caught", "DDoS caught"],
  ["Big (1 in 10 vs 49 summaries)", "13.4%", "49.3% → " , "19.0% → ", "77.7% → "],
  ["Middle (1 in 100 vs 8 summaries)", "3.4%", "10.8% → ", "2.1% → ", "18.4% → "],
  ["Tiny (1 in 1000 vs 1 summary)", "0.8%", "0.6% → ", "0.2% → ", "1.9% → "]].map((r, i) => i === 0 ? r : r.map((c, j) => {
    const ours = [["87.0%", "99.7%", "99.8%"], ["27.2%", "86.1%", "27.8%"], ["0%", "0%", "0%"]][i - 1];
    return j >= 2 ? { text: [{ text: c }, { text: ours[j - 2], options: { bold: true, color: i < 3 ? C.coral : C.navy } }] } : c;
  })), [3.6, 2.2, 2.0, 2.1, 2.03], 2.0, 14.5, 0.55);
T(s, "today → ours", { x: M, y: 4.25, w: 6, h: 0.3, fontSize: 12, italic: true, color: C.grey });
card(s, M, 4.65, 11.93, 1.4, "And with 1 summary: 'is the network under attack in these 5 seconds?'", [
  { text: "With equal false alarms (about 7 of 100 normal 5-s windows), attack windows flagged: today " }, bold("35%"), { text: " → ours " }, red("57%"), { text: " (49-B summary) and " }, red("63%"), { text: " (18-B summary)." }], false, 14);
banner(s, "Bigger sizes: ours wins even at equal false alarms. Tiny size: ours tells THAT an attack happens, not WHO.", 6.25);

// 11 Interpretation
s = slide("Interpretation", "What the first results suggest, and what is still uncertain", "MS3 · Interpretation",
  "What the results suggest: the main weakness of today's method is that packets are thrown away, and our report fixes that at the same size. This is first evidence for RQ1 with all three detectors. The price is sharing: with very few summaries we get more false alarms and cannot point to the attacker. What is uncertain: the fair alarm bar was picked on the test data, attacks are about half of our test connections, we used one day of one dataset, and RQ2 is not tested yet.");
card(s, M, 2.0, 5.85, 4.05, "What the results suggest", bullets([
  "Throwing packets away is the main problem of today's method: attacks vanish before any detector sees them.",
  "With the same report size, our report lets the detector catch far more attacks (recall 94 / 86 / 77 vs 49 / 10 / 1), with all 3 detectors.",
  "The cost is sharing: with very few summaries, false alarms rise and the report cannot point to the attacker.",
  "First evidence for RQ1: yes, at the same size."]), false, 16);
card(s, M + 6.08, 2.0, 5.85, 4.05, "What is still uncertain", bullets([
  "The equal-false-alarm bar was chosen on the test data: slightly optimistic.",
  "Attacks are about half of our test connections; in real networks they are much rarer, so precision would drop for both methods.",
  "One day of one dataset, random split by connection.",
  "RQ2 (learned vs hand-designed summary) is not tested yet."]), true, 16);
banner(s, "Same bytes, far more attacks caught: the gain is real, but false alarms at tiny sizes are the open problem.", 6.25);

// 12 Problems encountered + plan before MS4 (one slide)
s = slide("Problems encountered and plan before MS4", "Left: what went wrong and what we did · Right: what we finish next", "MS3 · Problems · Plan",
  "On the left are the problems we met. Some were about the data: the file format, duplicated packets and connections with mixed labels. Some were about our method: lost DDoS records, numbers too big for 2 bytes, and too many false alarms. Each row shows what we did about it. " +
  "On the right is the plan before MS4. We choose the alarm bar on held-out training data. We add the hand-designed summary to answer RQ2. We test on the other days and datasets named in MS2, with earlier days for training and later days for testing. We use a realistic share of attacks, try other summary sizes, and report the cost on the router.");
tbl(s, [["Problem", "What we did"],
  ["Packet file is pcapng, not pcap", "Wrote our own fast reader"],
  ["Some packets were saved twice", "Removed 407,188 copies"],
  ["Mixed labels in the same minute", "308,345 packets marked 'uncertain'"],
  ["Only 34 DDoS records left when uncertain packets were dropped", "Keep them, but they do not decide the label: 1,889"],
  ["2-byte numbers overflow (sums up to ~185,000)", "18-B summary stores log values"],
  ["Ours raised more false alarms", "Equal-false-alarm check (Result 5)"],
  ["1 summary cannot point to the attacker", "'Attack in these 5 s?' check"]], [3.05, 2.8], 2.0, 12, 0.56, M, 5.85);
tbl(s, [["#", "Plan before MS4", "Why"],
  ["1", "Choose the alarm bar on held-out training data", "Remove the optimism in Result 5"],
  ["2", "Hand-designed summary, same bytes", red("Answer RQ2")],
  ["3", "Train on earlier days, test on later; add CSE-CIC-IDS2018, UNSW-NB15", "The MS2 plan"],
  ["4", "A realistic, much smaller share of attacks", "Real-world precision"],
  ["5", "Other summary sizes (4, 16 numbers), less sharing", "Fewer false alarms"],
  ["6", "Measure router cost: work per packet, memory", "Show it is practical"]], [0.4, 3.4, 2.05], 2.0, 12, 0.64, M + 6.08, 5.85);

// 13 Closing
s = pres.addSlide({ masterName: "DARK" });
T(s, "Thank you, questions?", { x: M, y: 2.6, w: 12, h: 1.0, fontSize: 40, bold: true, color: C.white, valign: "middle" });
T(s, "Same report size, every packet counted: far more attacks caught", { x: M, y: 3.7, w: 12, h: 0.6, fontSize: 20, color: "DCE6F2" });
T(s, NAMES, { x: M, y: 5.9, w: 8, h: 0.4, fontSize: 15, color: "AFC3DB" });

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
