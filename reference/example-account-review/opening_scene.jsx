// Account Review - opening animation, built as NATIVE After Effects layers (shape, text and logo layers with
// keyframes), so every card, colour, word and timing can be changed in AE afterwards.
// Loaded by the skill's build.jsx for a P.overlay(...) whose file is a .jsx: the file must evaluate to a function
// that takes env = {dir: this file's folder, folder: project folder item for its comps} and returns the scene comp.
// Layout was designed in opening.html (same folder) with the Zluri design system; this is the AE build of it.
// Times are COMP seconds of the main video (VO line 1 starts at 4.0 s); T0 = where the scene comp is placed.
(function (env) {
    var T0 = 7.0, DUR = 20.1, FPS = 30;
    var BEAT = {
        cards: [7.78, 8.22, 8.62, 8.98, 9.30],  // "configuring every app, one by one": the cards land one by one
        all: 11.02,                               // "all at once": every card is checked together
        rows: 12.30,                              // "Every app has accounts": cards open, account rows stagger in
        ghosts: 14.72, ghostStep: 0.24,           // "Not all of them belong to active employees": avatars become ghosts
        ext: 17.92, priv: 19.62, ina: 21.38,      // the chips land on their word
        ask: 24.55,                               // "do you know which ones?": chips drop away, ghosts become ?
        out: 26.60
    };
    var APPS = [
        { n: "Salesforce", logo: "salesforce.png", rows: ["", "ext", "", "ina"] },
        { n: "Slack", logo: "slack.png", rows: ["", "priv", "", ""] },
        { n: "GitHub", logo: "github.png", rows: ["ina", "", "ext", ""] },
        { n: "Google Workspace", logo: "google.png", rows: ["priv", "", "", "ina"] },
        { n: "Zoom", logo: "zoom.png", rows: ["ext", "", "priv", ""] }
    ];
    var TINT = ["88A9EF", "A99CE3", "94E9C0", "F3BD60", "F3A3C3", "82A7ED"];
    var CHIP = {
        ext: { t: "External", fg: "4A3794", bg: "EFEBFB", bd: "A99CE3" },
        priv: { t: "Privileged", fg: "8E1C00", bg: "FCE8E2", bd: "E5704E" },
        ina: { t: "Inactive", fg: "855302", bg: "FDF1DA", bd: "F3BD60" }
    };
    var GHOST_ORDER = [[0, 1], [2, 0], [4, 0], [1, 1], [3, 0], [2, 2], [0, 3], [4, 2], [3, 3]];
    var CREAM = "FBF9F6", BLACK = "161411", LINEN = "E2DED7", MUTED = "8B877F", MINT = "4AD89A";
    var W = 624, H = 1008, HEAD = 280, ROW = 182, GAP = 52, TOP = 709, LEFT = 1915 - (5 * W + 4 * GAP) / 2;
    var OUT = [0.215, 0.61, 0.355, 1], IN = [0.42, 0, 0.9, 1];     // brand ease-out; exits ease in

    function hex(h) { return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255]; }
    function lt(t) { return Math.round((t - T0) * FPS) / FPS; }

    // two keys v0 -> v1 from comp-time t over dur seconds, eased like CSS cubic-bezier(bez)
    function K(prop, t, dur, v0, v1, bez) {
        bez = bez || OUT;
        var a = lt(t), b = lt(t + dur);
        prop.setValueAtTime(a, v0); prop.setValueAtTime(b, v1);
        var k1 = prop.nearestKeyIndex(a), k2 = prop.nearestKeyIndex(b), dt = b - a;
        var d0 = (v0 instanceof Array) ? v0 : [v0], d1 = (v1 instanceof Array) ? v1 : [v1];
        var spatial = prop.propertyValueType == PropertyValueType.TwoD_SPATIAL || prop.propertyValueType == PropertyValueType.ThreeD_SPATIAL;
        var so = bez[1] / Math.max(bez[0], 0.001), si = (1 - bez[3]) / Math.max(1 - bez[2], 0.001);
        var eo = [], ei = [], i;
        if (spatial) {
            var dist = 0; for (i = 0; i < d0.length; i++) dist += (d1[i] - d0[i]) * (d1[i] - d0[i]);
            dist = Math.sqrt(dist) / dt;
            eo = [new KeyframeEase(dist * so, Math.max(bez[0] * 100, 0.1))]; ei = [new KeyframeEase(dist * si, Math.max((1 - bez[2]) * 100, 0.1))];
        } else {
            var n = prop.keyInTemporalEase(k1).length;
            for (i = 0; i < n; i++) {
                var sp = ((d1[i] === undefined ? d1[0] : d1[i]) - (d0[i] === undefined ? d0[0] : d0[i])) / dt;
                eo.push(new KeyframeEase(sp * so, Math.max(bez[0] * 100, 0.1))); ei.push(new KeyframeEase(sp * si, Math.max((1 - bez[2]) * 100, 0.1)));
            }
        }
        prop.setTemporalEaseAtKey(k1, prop.keyInTemporalEase(k1), eo);
        prop.setTemporalEaseAtKey(k2, ei, prop.keyOutTemporalEase(k2));
    }
    function tr(layer, name) { return layer.property("ADBE Transform Group").property(name); }
    function OP(layer) { return tr(layer, "ADBE Opacity"); }
    function POS(layer) { return tr(layer, "ADBE Position"); }
    function SC(layer) { return tr(layer, "ADBE Scale"); }

    // ---- shape helpers (always re-fetch after addProperty: AE invalidates older references) ----
    function shapeLayer(comp, name, x, y) {
        var l = comp.layers.addShape(); l.name = name; POS(l).setValue([x, y]); return l;
    }
    function root(l) { return l.property("ADBE Root Vectors Group"); }
    function G(l, g) { return root(l).property(g); }
    function GT(l, g, p) { return G(l, g).property("ADBE Vector Transform Group").property(p); }
    function fill(c, h) { c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(hex(h)); }
    function stroke(c, h, w, dash) {
        c.addProperty("ADBE Vector Graphic - Stroke");
        var s = c.property("ADBE Vector Graphic - Stroke");
        s.property("ADBE Vector Stroke Color").setValue(hex(h)); s.property("ADBE Vector Stroke Width").setValue(w);
        s.property("ADBE Vector Stroke Line Cap").setValue(2); s.property("ADBE Vector Stroke Line Join").setValue(2);
        if (dash) {
            s.property("ADBE Vector Stroke Dashes").addProperty("ADBE Vector Stroke Dash 1").setValue(dash[0]);
            c.property("ADBE Vector Graphic - Stroke").property("ADBE Vector Stroke Dashes").addProperty("ADBE Vector Stroke Gap 1").setValue(dash[1]);
        }
    }
    function group(l, name) { var g = root(l).addProperty("ADBE Vector Group"); g.name = name; return root(l).property(name).property("ADBE Vectors Group"); }
    function rect(l, name, cx, cy, w, h, r, fillHex, strokeHex, sw) {
        var c = group(l, name);
        c.addProperty("ADBE Vector Shape - Rect");
        var s = c.property("ADBE Vector Shape - Rect");
        s.property("ADBE Vector Rect Size").setValue([w, h]); s.property("ADBE Vector Rect Position").setValue([cx, cy]);
        s.property("ADBE Vector Rect Roundness").setValue(r);
        if (strokeHex) stroke(G(l, name).property("ADBE Vectors Group"), strokeHex, sw);
        if (fillHex) fill(G(l, name).property("ADBE Vectors Group"), fillHex);
    }
    function addEllipse(c, cx, cy, d) {
        var e = c.addProperty("ADBE Vector Shape - Ellipse");
        e.property("ADBE Vector Ellipse Size").setValue([d, d]); e.property("ADBE Vector Ellipse Position").setValue([cx, cy]);
    }
    function addPath(c, verts, ins, outs, closed) {
        var sh = new Shape(); sh.vertices = verts; sh.inTangents = ins; sh.outTangents = outs; sh.closed = closed;
        c.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(sh);
    }
    // person glyph (head + shoulders) of size px, centred on cx, cy
    function person(l, name, cx, cy, px, h) {
        var k = px / 24, c = group(l, name);
        function P(x, y) { return [cx + (x - 12) * k, cy + (y - 12) * k]; }
        function T(x, y) { return [x * k, y * k]; }
        addEllipse(c, P(12, 8.4)[0], P(12, 8.4)[1], 8.2 * k);
        addPath(G(l, name).property("ADBE Vectors Group"), [P(3.6, 21), P(12, 13.8), P(20.4, 21)],
            [T(0, 0), T(-4.4, 0), T(-0.5, -4.6)], [T(0.5, -4.6), T(4.4, 0), T(0, 0)], true);
        fill(G(l, name).property("ADBE Vectors Group"), h);
    }
    function text(comp, name, str, font, size, h, just, x, yBase, tracking) {
        var l = comp.layers.addText(str); l.name = name;
        var tp = l.property("ADBE Text Properties").property("ADBE Text Document"), td = tp.value;
        td.resetCharStyle(); td.font = font; td.fontSize = size; td.applyFill = true; td.fillColor = hex(h); td.applyStroke = false;
        td.tracking = tracking || 0; td.justification = just;
        tp.setValue(td);
        POS(l).setValue([x, yBase]);
        return l;
    }

    var items = {};
    function logoItem(file) {
        if (!items[file]) {
            items[file] = app.project.importFile(new ImportOptions(new File(env.dir + "/logos/" + file)));
            items[file].parentFolder = env.folder;
        }
        return items[file];
    }

    var scene = app.project.items.addComp("Opening Animation", 3840, 2160, 1, DUR, FPS);
    scene.parentFolder = env.folder;
    var ghostIdx = function (ci, ri) { for (var g = 0; g < GHOST_ORDER.length; g++) if (GHOST_ORDER[g][0] == ci && GHOST_ORDER[g][1] == ri) return g; return 0; };

    for (var ci = 0; ci < APPS.length; ci++) {
        var app_ = APPS[ci], tOpen = BEAT.rows + ci * 0.07;
        var c = app.project.items.addComp("Card - " + app_.n, W, H, 1, DUR, FPS);
        c.parentFolder = env.folder;

        // card body: starts as the header only (280 px), opens to the full card
        var bg = shapeLayer(c, "Card BG", 0, 0);
        rect(bg, "Card", W / 2, HEAD / 2, W - 2, HEAD - 2, 35, CREAM, LINEN, 2);
        var rs = G(bg, "Card").property("ADBE Vectors Group").property("ADBE Vector Shape - Rect");
        K(rs.property("ADBE Vector Rect Size"), tOpen, 0.8, [W - 2, HEAD - 2], [W - 2, H - 2]);
        K(rs.property("ADBE Vector Rect Position"), tOpen, 0.8, [W / 2, HEAD / 2], [W / 2, H / 2]);

        var rule = shapeLayer(c, "Header rule", 0, 0);
        rect(rule, "Rule", W / 2, HEAD + 1, W - 4, 2, 0, LINEN);
        K(OP(rule), tOpen + 0.05, 0.25, 0, 100);

        var tile = shapeLayer(c, "Logo tile", 100, 96);
        rect(tile, "Tile", 0, 0, 102, 102, 23, "FFFFFF", LINEN, 2);
        var lg = c.layers.add(logoItem(app_.logo)); lg.name = "Logo - " + app_.n;
        POS(lg).setValue([100, 96]); SC(lg).setValue([64 / lg.source.width * 100, 64 / lg.source.width * 100]);

        text(c, "App name", app_.n, "Satoshi-Medium", 58, BLACK, ParagraphJustification.LEFT_JUSTIFY, 48, 226, -20);
        var meta = text(c, "Account count", "4 accounts", "Satoshi-Regular", 32, MUTED, ParagraphJustification.RIGHT_JUSTIFY, 576, 106, 0);
        K(OP(meta), tOpen + 0.35, 0.4, 0, 100);

        // "all at once": the mint check
        var ck = shapeLayer(c, "Check", 546, 98);
        var cc = group(ck, "Circle"); addEllipse(cc, 0, 0, 68); fill(G(ck, "Circle").property("ADBE Vectors Group"), MINT);
        var kk = 38 / 24, cm = group(ck, "Mark");
        addPath(cm, [[(5 - 12) * kk, (12.5 - 12) * kk], [(9.6 - 12) * kk, (17.1 - 12) * kk], [(19 - 12) * kk, (7.5 - 12) * kk]],
            [[0, 0], [0, 0], [0, 0]], [[0, 0], [0, 0], [0, 0]], false);
        stroke(G(ck, "Mark").property("ADBE Vectors Group"), BLACK, 3 * kk);
        ck.moveToBeginning();
        // the Mark group must draw above the Circle group
        root(ck).property("Mark").moveTo(1);
        K(OP(ck), BEAT.all, 0.45, 0, 100); K(SC(ck), BEAT.all, 0.45, [60, 60], [100, 100]);
        K(OP(ck), BEAT.rows - 0.15, 0.3, 100, 0, IN);

        for (var ri = 0; ri < 4; ri++) {
            var tag = app_.rows[ri], y0 = HEAD + ri * ROW, tRow = tOpen + 0.3 + ri * 0.1;
            var tint = TINT[(ci * 2 + ri * 3) % TINT.length];
            var w1 = tag ? [150, 130, 160][(ci + ri) % 3] : [250, 300, 220, 280][(ci + ri) % 4];
            var w2 = tag ? [100, 120, 90][(ci * 2 + ri) % 3] : [170, 150, 200, 130][(ci * 3 + ri) % 4];
            var r = shapeLayer(c, "Account " + (ri + 1) + (tag ? " (" + CHIP[tag].t + ")" : ""), 0, y0);
            if (ri > 0) rect(r, "Divider", W / 2, 1, W - 96, 2, 0, "EEEBE5");
            // order of creation = back to front inside the layer is reversed in AE (first group is on top), so the
            // groups are added front-most first
            if (tag) {
                person(r, "Ghost glyph", 94, 91, 52, "A39E95");
                var gr = group(r, "Ghost ring"); addEllipse(gr, 94, 91, 88);
                stroke(G(r, "Ghost ring").property("ADBE Vectors Group"), MUTED, 4, [14, 12]);
            }
            person(r, "Avatar glyph", 94, 91, 52, "FFFFFF");
            var av = group(r, "Avatar"); addEllipse(av, 94, 91, 92); fill(G(r, "Avatar").property("ADBE Vectors Group"), tint);
            rect(r, "Name bar", 168 + w1 / 2, 75, w1, 22, 11, "CFC9BF");
            rect(r, "Detail bar", 168 + w2 / 2, 110, w2, 16, 8, LINEN);
            if (tag) {   // ghost groups sit above the avatar in the stack; move the avatar groups to the top instead
                root(r).property("Avatar").moveTo(1); root(r).property("Avatar glyph").moveTo(1);
            }
            K(OP(r), tRow, 0.5, 0, 100); K(POS(r), tRow, 0.5, [0, y0 + 24], [0, y0]);
            if (!tag) { K(OP(r), BEAT.ask, 0.5, 100, 38); continue; }

            // this account is not an active employee: the avatar fades out and a dashed ghost stays behind
            var gi = ghostIdx(ci, ri), tg = BEAT.ghosts + gi * BEAT.ghostStep, tq = BEAT.ask + 0.15 + gi * 0.05;
            GT(r, "Ghost glyph", "ADBE Vector Group Opacity").setValue(0); GT(r, "Ghost ring", "ADBE Vector Group Opacity").setValue(0);
            var names = ["Avatar", "Avatar glyph"], n;
            for (n = 0; n < 2; n++) {
                GT(r, names[n], "ADBE Vector Anchor").setValue([94, 91]); GT(r, names[n], "ADBE Vector Position").setValue([94, 91]);
                K(GT(r, names[n], "ADBE Vector Group Opacity"), tg, 0.55, 100, 0);
                K(GT(r, names[n], "ADBE Vector Scale"), tg, 0.55, [100, 100], [86, 86]);
            }
            names = ["Ghost glyph", "Ghost ring"];
            for (n = 0; n < 2; n++) {
                K(GT(r, names[n], "ADBE Vector Group Opacity"), tg + 0.1, 0.55, 0, 100);
                K(GT(r, names[n], "ADBE Vector Group Opacity"), tq, 0.3, 100, 0);
            }
            K(GT(r, "Name bar", "ADBE Vector Group Opacity"), tg, 0.55, 100, 60);
            K(GT(r, "Detail bar", "ADBE Vector Group Opacity"), tg, 0.55, 100, 60);

            // the chip lands on its word; on "do you know which ones?" it drops away
            var ch = CHIP[tag], tc = BEAT[tag] + ci * 0.09, ta = BEAT.ask + gi * 0.05;
            var ct = text(c, "Chip text - " + ch.t, ch.t, "Satoshi-Medium", 38, ch.fg, ParagraphJustification.CENTER_JUSTIFY, 0, 0, 0);
            var cw = Math.round(ct.sourceRectAtTime(0, false).width) + 60, cx = 580 - cw / 2, cy = y0 + 91;
            var cb = shapeLayer(c, "Chip - " + ch.t, cx, cy);
            rect(cb, "Chip", 0, 0, cw - 2, 72, 36, ch.bg, ch.bd, 2);
            ct.moveBefore(cb); POS(ct).setValue([cx, cy + 13.5]);
            cb.parent = r; ct.parent = cb;
            var p = POS(cb).value;
            K(POS(cb), tc, 0.45, [p[0] + 18, p[1]], [p[0], p[1]]);
            K(OP(cb), tc, 0.45, 0, 100); K(OP(ct), tc, 0.45, 0, 100);
            K(OP(cb), ta, 0.3, 100, 0, IN); K(OP(ct), ta, 0.3, 100, 0, IN);

            // every ghost becomes a question
            var q = shapeLayer(c, "Question " + (ri + 1), 94, y0 + 91);
            var qc = group(q, "Circle"); addEllipse(qc, 0, 0, 92); fill(G(q, "Circle").property("ADBE Vectors Group"), BLACK);
            var qt = text(c, "Question mark " + (ri + 1), "?", "Satoshi-Medium", 56, CREAM, ParagraphJustification.CENTER_JUSTIFY, 94, y0 + 91 + 20, 0);
            q.parent = r; qt.parent = q;
            K(OP(q), tq, 0.45, 0, 100); K(OP(qt), tq, 0.45, 0, 100); K(SC(q), tq, 0.45, [80, 80], [100, 100]);
        }

        // the card in the scene: lands compact (lower, so the row of headers is centred), then rises as it opens
        var x = LEFT + ci * (W + GAP) + W / 2, yc = TOP + H / 2;
        var cl = scene.layers.add(c); cl.name = "Card - " + app_.n;
        K(POS(cl), BEAT.cards[ci], 0.6, [x, yc + 400], [x, yc + 364]);
        K(POS(cl), tOpen, 0.8, [x, yc + 364], [x, yc]);
        K(OP(cl), BEAT.cards[ci], 0.6, 0, 100);
        K(OP(cl), BEAT.out + ci * 0.03, 0.32, 100, 0, IN);
        var ds = cl.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow");
        ds.property("ADBE Drop Shadow-0001").setValue([8 / 255, 14 / 255, 34 / 255, 1]);
        ds.property("ADBE Drop Shadow-0002").setValue(0.42 * 255);
        ds.property("ADBE Drop Shadow-0003").setValue(180);
        ds.property("ADBE Drop Shadow-0004").setValue(48);
        ds.property("ADBE Drop Shadow-0005").setValue(150);
    }
    return scene;
})
