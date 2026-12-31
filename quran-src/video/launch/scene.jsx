// مقطع "عشر دقائق" في EffectCraft: يوم كامل يمر خلف الهاتف، من الفجر إلى الليل
var A = "@A@/", FPS = 30, D = 20;
var R = function (c, p) { return app.run(c, p || {}); };
var ID = function (r, k) { return r[k] !== undefined ? r[k] : r[k + "s"][0]; };
var imp = function (f, seq) { return ID(R("file.import", { paths: [A + f], sequence: !!seq, frameRate: seq ? FPS : undefined }), "item"); };
var comp = function (n, w, h, x) { var p = { name: n, width: w, height: h, frameRate: FPS, duration: D, background: "#000000", open: true }; for (var k in x || {}) p[k] = x[k]; return R("comp.new", p).comp; };
var use = function (item, name, pos) { var p = { item: item, time: 0, index: 1 }; if (pos) p.position = pos; var l = ID(R("layer.addItem", p), "layer"); if (name) R("layer.rename", { layer: l, name: name }); return l; };
var set = function (l, p, v) { R("prop.set", { layer: l, path: p, value: v }); };
var sw = function (l, s) { R("layer.setSwitch", { layers: [l], "switch": s, value: true }); };
var fx = function (l, e, v) { var p = R("effect.apply", { layers: [l], effect: e }).paths[0]; for (var k in v || {}) set(l, p + "/" + k, v[k]); return p; };
// مفاتيح: [زمن، قيمة] بتسارع ناعم؛ e نسبة النعومة، وصفر يعني حركة ثابتة السرعة
var key = function (l, p, ks, e) {
  for (var i = 0; i < ks.length; i++) R("prop.addKey", { layer: l, path: p, time: ks[i][0], value: ks[i][1], timeBase: "comp" });
  if (e !== 0) for (i = 0; i < ks.length; i++) R("keys.velocity", { keys: [{ layer: l, path: p, time: ks[i][0] }], inSpeed: 0, outSpeed: 0, inInfluence: e || 60, outInfluence: e || 60 });
};
var en = ["dawn", "day", "sunset", "night"], X = [[4.2, 5.3], [8.0, 9.1], [11.6, 12.7]];
var fade = function (l, i, m) { if (i) key(l, "transform/opacity", [[X[i - 1][0], 0], [X[i - 1][1], m || 100]], 40); };
var i, l;

// ---- الإضاءة المحيطة التي تنعكس على المعدن
var env = comp("Env", 1024, 512, { preserveFrameRate: true });
for (i = 0; i < 4; i++) fade(use(imp("env_" + en[i] + ".png"), en[i]), i);

// ---- شاشة التطبيق المسجلة
var scr = comp("Screen", 1170, 2532, { preserveFrameRate: true });
use(imp("app/0000.jpg", true), "App");
l = R("layer.newShape", { kind: "rounded", name: "Island", size: [250, 74], fill: "#050606", position: [585, 72] }).layer; set(l, "contents/group/contents/rect/roundness", 37);
l = R("layer.newSolid", { name: "Sheen", color: "#ffffff", width: 420, height: 4200 }).layer; set(l, "transform/rotation", 24); set(l, "transform/opacity", 13); fx(l, "Gaussian Blur", { blurriness: 160 });
key(l, "transform/position", [[1.2, [-900, 1266]], [3.4, [2100, 1266]], [5, [-900, 1266]], [8, [900, 1266]], [8.4, [2100, 1266]], [9, [2100, 1266]], [11.6, [100, 1266]], [12.4, [-900, 1266]], [15.8, [-900, 1266]], [17.6, [2100, 1266]]], 40);

// ---- السماء والشمس والكثبان
var sky = comp("Sky", 1080, 1920, { preserveFrameRate: true });
var G = [["#0c1730", "#eab08a"], ["#7fabbd", "#f4f0de"], ["#3a2850", "#f4a05a"], ["#040814", "#21365a"]];
for (i = 0; i < 4; i++) {
  l = R("layer.newSolid", { name: "Sky " + en[i], color: "#000000", width: 1080, height: 1920 }).layer;
  fx(l, "Gradient Ramp", { start: [540, 0], end: [540, 1560], startColor: G[i][0], endColor: G[i][1] }); fade(l, i);
}
l = use(imp("stars.png"), "Stars"); key(l, "transform/opacity", [[11.8, 0], [13.2, 100]], 40); key(l, "transform/position", [[0, [540, 960]], [20, [540, 880]]], 0);
var halo = imp("halo.png"), sun = imp("sun.png");
var path = [[0, [250, 1560]], [2.6, [270, 1010]], [4.7, [250, 790]], [8.2, [850, 770]], [9.2, [840, 930]], [11.6, [880, 1180]], [12.5, [910, 2300]]];
var tint = function (l, cs) { var p = fx(l, "Fill"); key(l, p + "/color", cs, 40); };
l = use(halo, "Halo"); set(l, "transform/scale", [330, 330]); key(l, "transform/position", path, 45);
tint(l, [[2, "#ffb27a"], [5.2, "#fff6d8"], [8.2, "#fff6d8"], [9.4, "#ff8a45"]]); key(l, "transform/opacity", [[0, 30], [2.4, 75], [11.6, 85], [12.6, 0]], 40);
l = use(sun, "Sun"); set(l, "transform/scale", [62, 62]); key(l, "transform/position", path, 45);
tint(l, [[2, "#ffd9ae"], [5.2, "#fffdf2"], [8.2, "#fffdf2"], [9.4, "#ffc27a"]]); fx(l, "Gaussian Blur", { blurriness: 5 });
l = use(halo, "Moon glow"); set(l, "transform/scale", [170, 170]); tint(l, [[12, "#9db8ee"]]); key(l, "transform/position", [[12, [120, 1100]], [14, [165, 720]], [20, [172, 650]]], 50); key(l, "transform/opacity", [[12, 0], [13.6, 45]], 40);
l = use(imp("moon.png"), "Moon"); set(l, "transform/scale", [26, 26]); tint(l, [[12, "#f3ead2"]]); key(l, "transform/position", [[12, [120, 1100]], [14, [165, 720]], [20, [172, 650]]], 50); key(l, "transform/opacity", [[12, 0], [12.8, 100]], 40);
var DC = [["#6d5a6e", "#e9dcb9", "#c9764f", "#1c2a48"], ["#463c50", "#d6c08e", "#8f4636", "#111b33"], ["#1d1c28", "#a88f5c", "#45201f", "#070c1a"]];
for (i = 0; i < 2; i++) {
  l = use(imp("dune" + (i + 1) + ".png"), "Dune " + (i + 1)); set(l, "transform/scale", [92 + 14 * i, 92 + 14 * i]);
  key(l, "transform/position", [[0, [590 + 40 * i, 1640 + 230 * i]], [20, [490 - 60 * i, 1640 + 230 * i]]], 0);
  var c = DC[i], p = fx(l, "Tint");
  key(l, p + "/white", [[2, c[0]], [4.2, c[0]], [5.3, c[1]], [8, c[1]], [9.1, c[2]], [11.6, c[2]], [12.7, c[3]]], 40);
  key(l, p + "/black", [[2, "#0b0d18"], [4.2, "#0b0d18"], [5.3, "#8a7348"], [8, "#8a7348"], [9.1, "#3a1622"], [11.6, "#3a1622"], [12.7, "#03060f"]], 40);
  fx(l, "Gaussian Blur", { blurriness: i ? 7 : 3 });
}

// ---- الفيلم
var film = comp("Film", 1080, 1920, { renderer: "advanced3D", shutterAngle: 180, shutterPhase: 0, motionBlurSamples: @N@ });
var skyL = use(sky, "Sky"); key(skyL, "transform/scale", [[0, [112, 112]], [20, [100, 100]]], 0);
var envL = use(env, "Env map"); R("layer.setSwitch", { layers: [envL], "switch": "video", value: false });
var cam = R("layer.newCamera", { name: "Cam", type: "twoNode", zoom: 2600, position: [540, 960, -2600], poi: [540, 960, 0] }).layer;
var rig = R("layer.newNull", { name: "Rig" }).layer; sw(rig, "threeD"); set(rig, "transform/anchor", [0, 0, 0]);
var par = function (l) { sw(l, "threeD"); R("layer.setParent", { layers: [l], parent: rig, compensate: false }); sw(l, "motionBlur"); };
var ph = use(imp("phone.glb"), "Phone"); par(ph); set(ph, "geometryOptions/unitScale", 1); set(ph, "transform/position", [0, 0, 0]);
var sc = use(scr, "Screen"); par(sc); set(sc, "transform/position", [0, 0, -36]); set(sc, "transform/scale", [51.6, 51.6, 100]);
l = R("mask.new", { layer: sc, vertices: [[172, 0], [998, 0], [1170, 172], [1170, 2360], [998, 2532], [172, 2532], [0, 2360], [0, 172]], inTangents: [[-96.32000000000001, 0], [0, 0], [0, -96.32000000000001], [0, 0], [96.32000000000001, 0], [0, 0], [0, 96.32000000000001], [0, 0]], outTangents: [[0, 0], [96.32000000000001, 0], [0, 0], [0, 96.32000000000001], [0, 0], [-96.32000000000001, 0], [0, 0], [0, -96.32000000000001]], closed: true });
set(sc, "materialOptions/acceptsLights", false);
var lg = use(imp("brand.png"), "Brand"); par(lg); set(lg, "transform/position", [0, 40, 36]); set(lg, "transform/rotationY", 180); set(lg, "transform/scale", [22.2, 22.2, 100]); set(lg, "transform/opacity", 80); set(lg, "materialOptions/acceptsLights", false);
var li = R("layer.newLight", { kind: "Environment", name: "Env light", intensity: 230 }).layer; set(li, "lightOptions/source", envL); key(li, "lightOptions/intensity", [[11.6, 230], [12.7, 430]], 40);
// حركة بلا توقف: سرعة كل مفتاح هي سرعة أبطأ الجانبين
var flow = function (l, p, ks, inf) {
  key(l, p, ks, 0);
  for (var i = 0; i < ks.length; i++) {
    var sl = function (a, b) { if (!a || !b) return 0; var x = a[1], y = b[1], d = b[0] - a[0]; if (typeof x === "number") return (y - x) / d; var s = 0; for (var j = 0; j < x.length; j++) s += (y[j] - x[j]) * (y[j] - x[j]); return Math.sqrt(s) / d; };
    var a = sl(ks[i - 1], ks[i]), b = sl(ks[i], ks[i + 1]), v = i === 0 ? b : i === ks.length - 1 ? 0 : a * b <= 0 ? 0 : Math.abs(a) < Math.abs(b) ? a : b;
    R("keys.velocity", { keys: [{ layer: l, path: p, time: ks[i][0] }], inSpeed: v, outSpeed: v, inInfluence: inf || 48, outInfluence: inf || 48 });
  }
};
flow(rig, "transform/position", [[0, [470, 1560, -1560]], [1.6, [440, 1440, -1440]], [3.1, [540, 1215, 0]], [4.5, [540, 1205, -60]], [5.4, [600, 1290, -420]], [8.1, [570, 1270, -480]], [9.1, [480, 1290, -420]], [11.7, [510, 1270, -500]], [12.7, [540, 1230, -200]], [15.3, [540, 1210, -260]], [16.3, [540, 1160, 760]], [20, [540, 1150, 700]]]);
flow(rig, "transform/rotationY", [[0, 74], [1.6, 52], [3.1, 10], [4.5, -4], [5.4, -30], [8.1, -20], [9.1, 390], [11.7, 380], [12.7, 706], [15.3, 716], [16.3, 1068], [20, 1080]]);
flow(rig, "transform/rotationX", [[0, 8], [1.6, 6], [3.1, 0], [4.5, 0], [5.4, 7], [8.1, 5], [9.1, 7], [11.7, 4], [12.7, 30], [15.3, 24], [16.3, 0], [20, 0]]);
flow(rig, "transform/rotation", [[0, -24], [1.6, -16], [3.1, 0], [4.5, 0], [5.4, 5], [8.1, 3], [9.1, -5], [11.7, -3], [12.7, 0], [15.3, 0], [16.3, 0], [20, 0]]);
key(skyL, "transform/position", [[0, [540, 900]], [20, [540, 960]]], 0);

// ---- الكلام
var W1 = "#fbf4e2", GOLD = "#f3c77c", INK = "#22301c";
var say = function (tx, y, sz, col, a, b, font) {
  var l = R("layer.newText", { text: tx, name: tx, font: font || "Ashr Display", size: sz, fill: col, justify: "center", direction: "rtl", position: [540, y] }).layer;
  key(l, "transform/opacity", [[a, 0], [a + .4, 100], [b - .28, 100], [b, 0]], 40);
  key(l, "transform/position", [[a, [540, y + 70]], [a + .75, [540, y]], [b - .3, [540, y - 8]], [b, [540, y - 60]]], 65);
  var p = fx(l, "Gaussian Blur"); key(l, p + "/blurriness", [[a, 26], [a + .5, 0], [b - .28, 0], [b, 18]], 40); sw(l, "motionBlur"); return l;
};
say("يومُك طويل", 300, 128, W1, .55, 1.95);
say("أعطِ القرآنَ منه", 270, 92, W1, 1.95, 4.55); say("عشرَ دقائق", 430, 158, GOLD, 2.75, 4.6);
say("تسمع الآية", 270, 118, INK, 5.35, 8.2); say("وتفهم معناها", 420, 118, INK, 6.35, 8.25);
say("وتعيشها في قصة", 270, 112, W1, 9.1, 11.85); say("من واقعك", 420, 132, GOLD, 10.35, 11.9);
say("وقبل أن تنام", 270, 112, W1, 12.75, 15.45); say("تراجع ما حفظت", 420, 118, GOLD, 13.95, 15.5);
say("عشر دقائق", 290, 172, W1, 16.2, 21); say("مع القرآن", 440, 100, GOLD, 16.75, 21);
var pill = R("layer.newShape", { kind: "rounded", name: "Button", size: [440, 124], fill: GOLD, position: [540, 1735] }).layer; set(pill, "contents/group/contents/rect/roundness", 62);
key(pill, "transform/opacity", [[17.75, 0], [18.05, 100]], 40); key(pill, "transform/scale", [[17.75, [70, 70]], [18.15, [106, 106]], [18.45, [100, 100]], [18.75, [94, 94]], [19.05, [100, 100]]], 45);
var bt = say("ابدأ الآن", 1750, 66, "#1c2616", 17.9, 21);
var ad = R("layer.newAdjustment", { name: "Finish" }).layer; fx(ad, "Noise", { amount: 2.2, color: false });
JSON.stringify({ film: film });
