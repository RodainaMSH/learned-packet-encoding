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

// 2 Agenda
s = slide("Agenda", "What MS3 asks for: setup, first results, interpretation, problems, plan", "Overview",
  "We start with a one-slide reminder of what we compare. Then the experimental setup, the first results, what they mean, the problems we met, and what we finish before MS4.");
[["1", "Recap: what we compare", "Today's method vs ours, and our 2 research questions"],
 ["2", "Experimental setup", "Dataset and topology, tools, parameters, compared runs"],
 ["3", "First results", "Figures and measured values for 3 detectors"],
 ["4", "Interpretation", "What the results suggest, and what is still uncertain"],
 ["5", "Problems encountered", "What went wrong and how we fixed it"],
 ["6", "Plan before MS4", "What we finish next"]].forEach((r, i) => {
  const y = 2.05 + i * 0.78; box(s, M, y, W - 2 * M, 0.66);
  T(s, r[0], { x: M + 0.15, y, w: 0.5, h: 0.66, fontSize: 20, bold: true, color: C.coral, valign: "middle" });
  T(s, r[1], { x: M + 0.75, y, w: 5.2, h: 0.66, fontSize: 17, bold: true, valign: "middle" });
  T(s, r[2], { x: 6.8, y, w: 5.6, h: 0.66, fontSize: 14, color: C.grey, valign: "middle" });
});

// 3 Recap
s = slide("Recap: what we compare", "From MS1 and MS2, in one slide", "MS1–MS2 · Recap",
  "Today, the router keeps only 1 packet in N and throws the rest away, so many attacks never reach the detector. Our method keeps every packet: each packet adds a few learned numbers into one of a few shared summaries. The fair test is that both reports have exactly the same size. MS3 tests RQ1. RQ2, the comparison with a hand-designed summary, is planned for MS4.");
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

// 4 Setup: dataset and topology
s = slide("Setup 1: dataset, topology and scenario", "One real recorded day; the router is replayed in software", "MS3 · Setup",
  "We use the public CIC-IDS2017 dataset, Friday 7 July 2017. The attackers sit outside the firewall; inside is the victim network with a web server and office PCs. Every packet was recorded at the victim network. Our experiment replays these recorded packets in software, one by one, as if a router saw them, and runs today's method and ours on the same stream. The scenario has normal traffic and three attacks: Bot in the morning, PortScan and DDoS in the afternoon. We split connections 70% for training and 30% for testing.");
// topology
const tb = (x, y, w, h, title, body, hl) => { box(s, x, y, w, h, hl ? C.tint : C.white, hl ? C.coral : C.line); T(s, title, { x: x + 0.08, y: y + 0.06, w: w - 0.16, h: 0.36, fontSize: 14, bold: true, color: hl ? C.coral : C.navy, align: "center" }); T(s, body, { x: x + 0.08, y: y + 0.42, w: w - 0.16, h: h - 0.48, fontSize: 12, color: C.grey, align: "center" }); };
T(s, "TOPOLOGY (CIC-IDS2017 testbed)", { x: M, y: 1.95, w: 5, h: 0.3, fontSize: 11, bold: true, color: C.teal });
tb(M, 2.35, 1.75, 1.35, "Attackers", "outside network\n205.174.165.x", true);
tb(M + 2.15, 2.35, 1.75, 1.35, "Firewall", "attacks appear from 172.16.0.1");
tb(M + 4.3, 2.35, 1.75, 1.35, "Victim network", "web server 192.168.10.50\noffice PCs 192.168.10.x");
arrow(s, M + 1.78, 3.02, M + 2.12, 3.02, C.coral); arrow(s, M + 3.93, 3.02, M + 4.27, 3.02, C.coral);
box(s, M + 4.3, 3.95, 1.75, 0.42, C.ice, C.line);
T(s, "packets recorded here", { x: M + 4.3, y: 3.95, w: 1.75, h: 0.42, fontSize: 11.5, bold: true, align: "center", valign: "middle" });
s.addShape(pres.shapes.LINE, { x: M + 5.175, y: 3.7, w: 0, h: 0.25, line: { color: C.grey, width: 1.25 } });
box(s, M, 4.65, 6.05, 1.25, C.white, C.line);
T(s, [bold("Our experiment: "), { text: "the recorded packets are replayed in software, one by one, as if a router saw them. Today's method and ours run on the same packet stream." }], { x: M + 0.12, y: 4.72, w: 5.8, h: 1.1, fontSize: 13.5 });
tbl(s, [["Fact", "Value"],
  ["Dataset", "CIC-IDS2017, Friday 7 July 2017 (8 hours)"],
  ["Packets used", "9,507,152 (IPv4 TCP/UDP, copies removed)"],
  ["Connections", "396,924"],
  ["Scenario", "Normal traffic + Bot (morning), PortScan and DDoS (afternoon)"],
  ["Split", "70% train / 30% test, by connection (seed 42)"],
  ["Test connections", "57,585 normal · 353 Bot · 47,534 PortScan · 8,387 DDoS"]], [1.85, 3.95], 1.95, 13, 0.55, 7.0, 5.63);

// 5 Setup: pipeline and tools
s = slide("Setup 2: pipeline and tools", "Six Python scripts, each writes its own results folder", "MS3 · Setup",
  "The experiment is six scripts that run one after another. First we check and read the data and label every packet. Step 4 is today's method, step 5 is ours, and step 6 makes the tables and figures. Everything runs in about three minutes on one Mac.");
flow(s, [["1 Get data", "Check the dataset files (fingerprints)"], ["2 Read packets", "Keep WHO, WHAT KIND, WHEN of each packet"], ["3 Label", "Each packet: normal, Bot, PortScan, DDoS or uncertain"],
  ["4 Sampling", "Today's method: keep 1 in N, count, detect"], ["5 Our method", "Learn the table; hash, kind, add; detect", true], ["6 Results", "Tables and figures"]], 2.0, 1.75, 13);
tbl(s, [["Tool", "Used for"],
  ["Python 3.14, NumPy", "Reading 9.5 million packets (our own fast pcapng reader)"],
  ["pandas", "Records, windows and result tables"],
  ["scikit-learn", "The 3 detectors (Random Forest, Gradient Boosting, small neural network) and the metrics"],
  ["PyTorch", "Learning our code table together with a small network"],
  ["matplotlib", "Figures"],
  ["Machine", "One Mac (Apple chip); the full run takes about 3 minutes"]], [3.0, 8.93], 4.05, 13.5, 0.38);

// 6 Setup: parameters
s = slide("Setup 3: parameters", "The same settings for both methods wherever possible", "MS3 · Setup",
  "These are the settings. Both methods use 5-second reports. For today's method we try keeping 1 packet in 10, 100 and 1000. Our summary has 8 learned numbers and a count, 49 bytes. We choose the number of summaries so the bytes match. The same three detectors and the same five metrics from MS2 are used for both.");
tbl(s, [["Parameter", "Today's method", "Our method"],
  ["Report window", "5 seconds", "5 seconds"],
  ["What is kept", "1 packet in N, N = 10, 100, 1000 (N = 1 as a reference)", "Every packet"],
  ["One record", "45 B: 13-B key + 8 counters (packets, bytes, SYN, ACK, FIN, RST, PSH, duration)", "49 B: 13-B key + 8 learned numbers + count (also tried: 18 B)"],
  ["Records per report", "One per connection with a kept packet", "S shared summaries: S = 49, 8, 1 (same bytes as N = 10, 100, 1000)"],
  ["Packet kinds", "–", "18 = 3 sizes × 2 gaps × 3 flags"],
  ["Learning", "–", "Code table + small network (9 → 32 → 16 → 4), 20 rounds, Adam, rate 0.01, then frozen"],
  ["Detectors", "Random Forest (main), Gradient Boosting, small neural network", "The same 3, same settings; no addresses or ports"],
  ["Metrics (MS2)", "Recall, precision, F1, false-alarm rate, AUPRC per test connection", "The same"]], [2.4, 4.77, 4.76], 2.0, 13, 0.5);

// 7 Setup: compared runs
s = slide("Setup 4: the compared runs", "Same bytes every 5 s, same detectors, same test connections: only the report changes", "MS3 · Setup",
  "This is the fair comparison. For each sampling rate we measured the bytes today's report needs every 5 seconds, then gave our method the same budget. For example, keeping 1 in 100 needs 372 bytes, so we use 8 summaries of 49 bytes, 392 bytes. That gives 3 report sizes, 2 methods and 3 detectors: 18 runs, plus the reference with no sampling.");
tbl(s, [["Report size", "Today's method", "Bytes every 5 s", "Our method", "Bytes every 5 s"],
  ["Big", "keeps 1 in 10 → 53 records", "2,378", "49 shared summaries", "2,401"],
  ["Middle", "keeps 1 in 100 → 8 records", "372", "8 shared summaries", "392"],
  ["Tiny", "keeps 1 in 1000 → 1 record", "46", "1 shared summary", "49"],
  ["Reference", "keeps every packet → 170 records", "7,665", "156 shared summaries", "7,644"]], [1.8, 3.4, 1.9, 3.0, 1.83], 2.0, 15, 0.55);
flow(s, [["3 report sizes", "big, middle, tiny (+ reference)"], ["× 2 methods", "today's method and ours"], ["× 3 detectors", "Random Forest, Gradient Boosting, neural network"], ["= 18 runs", "+ 6 reference runs; all scored on the same 113,859 test connections", true]], 5.05, 1.25, 13.5);

// 8 Result 1: main figure
s = slide("Result 1: same report size, far more attacks caught", "All 5 MS2 metrics, Random Forest; compare the same shade on both sides", "MS3 · First results",
  "Left is today's method, right is ours; the same shade means the same report size. Look at recall, attacks caught out of 100: today 49, 10 and 1; ours 94, 86 and 77. Precision, F1 and AUPRC are also higher for ours. The one place we lose is false alarms with the tiniest report: 32 out of 100, because one summary mixes all connections.");
pic(s, "deck_fig_all_metrics_random_forest.png", M, 1.9, W - 2 * M, 4.25);
banner(s, "At 372 bytes every 5 s: today catches 10 of 100 attacks, ours 86. The cost: more false alarms with 1 summary (32 vs 1).", 6.25);

// 9 Result 2: vanished
s = slide("Result 2: why today's method misses attacks", "Attack connections that never reach the detector (no packet kept)", "MS3 · First results",
  "This shows why today's method fails. If none of a connection's packets is kept, that connection is not in any report, so no detector can catch it. With 1 in 100, 98 of every 100 PortScan connections vanish. In our method every packet is added into a summary, so nothing vanishes.");
pic(s, "deck_fig_vanished.png", M, 1.95, 7.6, 4.2);
card(s, 8.55, 2.0, 4.08, 1.85, "Today's method", "Most attack connections are short. Keep 1 in 100 and almost none of their packets is kept: they vanish before any detector sees them.", false, 13.5);
card(s, 8.55, 4.05, 4.08, 2.05, "Our method: 0 vanished", "Every packet adds its numbers into a summary, so every attack connection is in the report, at every size.", true, 13.5);
banner(s, "At 1 in 100, 98 of 100 PortScan connections never reach the detector: no detector can catch what it never sees.", 6.25);

// 10 Result 3: same false alarms
s = slide("Result 3: a fairer check with equal false alarms", "We raised our alarm bar until our false alarms equal today's, then counted again (Random Forest)", "MS3 · First results",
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

// 11 Result 4: Gradient Boosting
s = slide("Result 4: Gradient Boosting tells the same story", "Same figure, second detector", "MS3 · First results",
  "With Gradient Boosting the picture is the same: today's method drops to 1 attack in 100 at the tiny size, ours stays at 77 or more. Gradient Boosting raises more false alarms with our report than Random Forest does: 20, 40 and 33 out of 100.");
pic(s, "deck_fig_all_metrics_gradient_boosting.png", M, 1.9, W - 2 * M, 4.25);
banner(s, "Recall: today 52 / 10 / 1, ours 98 / 93 / 77. But more false alarms than Random Forest: 20 / 40 / 33.", 6.25);

// 12 Result 5: Neural network
s = slide("Result 5: the neural network tells the same story", "Same figure, third detector", "MS3 · First results",
  "The small neural network catches the most attacks with our report, 99, 97 and 89 out of 100, but it also raises the most false alarms. Across the three detectors, Random Forest gives the best balance, so it is our main detector.");
pic(s, "deck_fig_all_metrics_neural_network.png", M, 1.9, W - 2 * M, 4.25);
banner(s, "Catches the most (99 / 97 / 89) but the most false alarms (31 / 61 / 67): Random Forest is our main detector.", 6.25);

// 13 Interpretation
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

// 14 Problems
s = slide("Problems encountered", "What went wrong while building the experiment, and how we fixed it", "MS3 · Problems",
  "These are the problems we met. Some were about the data: the file format, duplicated packets and connections with mixed labels. Some were about our method: lost DDoS records, numbers too big for 2 bytes, and too many false alarms. Each row shows what we did about it.");
tbl(s, [["Problem", "What we did"],
  ["The packet file is pcapng, not the older pcap format", "Wrote our own fast pcapng reader"],
  ["The recording setup saved some packets twice", "Removed 407,188 copies"],
  ["Some connections had different labels in the same minute", "Marked 308,345 packets 'uncertain' instead of guessing"],
  ["Dropping summaries with any uncertain packet left only 34 DDoS test records (8 summaries)", "Uncertain packets are still added, but do not decide the label: 1,889 DDoS records"],
  ["2-byte numbers overflow: sums reach about 185,000", "The 18-B summary stores a log-scaled value"],
  ["Ours raised more false alarms, so the comparison was unfair", "Added the equal-false-alarm check (Result 3)"],
  ["With 1 summary, ours cannot point to the attacker", "Added the 'attack in these 5 s?' check and the 18-B summary"]], [6.2, 5.73], 2.0, 13.5, 0.5);

// 15 Plan before MS4
s = slide("Plan before MS4", "What we finish next", "MS3 · Plan",
  "Before MS4 we will make the evaluation stricter and complete the plan from MS2. We choose the alarm bar on held-out training data. We add the hand-designed summary to answer RQ2. We test on the other days and datasets named in MS2, with earlier days for training and later days for testing. We try other summary sizes and ways to reduce sharing, and we report the cost on the router.");
tbl(s, [["#", "Task", "Why"],
  ["1", "Choose the alarm bar on held-out training data", "Remove the optimistic part of Result 3"],
  ["2", "Add a hand-designed summary with the same bytes", red("Answer RQ2")],
  ["3", "Earlier days for training, later days for testing; add CSE-CIC-IDS2018 and UNSW-NB15", "The MS2 plan; MS3 used one day with a random split"],
  ["4", "A realistic, much smaller share of attacks", "Precision closer to a real network"],
  ["5", "Other summary sizes (4 and 16 numbers) and ways to reduce sharing", "Fewer false alarms at tiny sizes"],
  ["6", "Measure the cost on the router: work per packet and memory", "Show it is practical"]], [0.6, 6.4, 4.93], 2.0, 14, 0.55);

// 16 Closing
s = pres.addSlide({ masterName: "DARK" });
T(s, "Thank you, questions?", { x: M, y: 2.6, w: 12, h: 1.0, fontSize: 40, bold: true, color: C.white, valign: "middle" });
T(s, "Same report size, every packet counted: far more attacks caught", { x: M, y: 3.7, w: 12, h: 0.6, fontSize: 20, color: "DCE6F2" });
T(s, NAMES, { x: M, y: 5.9, w: 8, h: 0.4, fontSize: 15, color: "AFC3DB" });

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
