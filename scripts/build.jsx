// Builds a Product Spotlight edit from the skill template copy (Save-1) + plan.json and saves it as the next Save.
// Job (written by zps_build.py): { src, out, plan, footage, main_name, title_intro, title_top,
//   vo: [{line, file}], alt_takes: [file], relink: {itemName: file} }
// Never overwrites src. Everything time-based comes from plan.json (see zps_plan.py).
$.evalFile(ZPS_SCRIPTS + "zps_lib.jsxinc");
(function () {
    var J = zpsInit();
    var P = zpsReadJSON(J.plan);
    if (new File(J.out).exists && !J.overwrite) { L("FAIL output exists: " + J.out); zpsWriteLog(); return; }
    app.beginSuppressDialogs();
    var proj; try { proj = zpsOpen(J.src); } catch (e) { L("FAIL " + e.toString()); app.endSuppressDialogs(false); zpsWriteLog(); return; }
    var main = findMainComp(), fcomp = main ? findFootageComp(main) : null;
    var zoomNull = main && findLayer(main, "Zoom-Null"), matte = main && findLayer(main, "Matte"), bgw = main && findLayer(main, "BG-Window");
    if (!main || !fcomp || !zoomNull || !matte || !bgw) {
        L("FAIL template structure not found (main comp / Footage Comp / Zoom-Null / Matte / BG-Window)");
        app.endSuppressDialogs(false); zpsWriteLog(); return;
    }
    var fl = footageLayerOf(fcomp);

    step("comp name + duration", function () {
        var old = main.name;
        main.name = J.main_name;
        L("     self-comp expression refs fixed: " + fixSelfCompRefs(main, old));
        var need = Math.ceil((P.end + 10) * 30) / 30;
        if (main.duration < need) main.duration = need;
    });

    step("relink brand assets to the project folder", function () {
        for (var n in J.relink) if (J.relink.hasOwnProperty(n)) {
            var it = findItem(n, "Footage");
            if (!it) { L("     (no item " + n + ")"); continue; }
            it.replace(new File(J.relink[n])); it.name = n;
        }
    });

    // Recording goes into Footage Comp, scaled to 3840 wide and top-aligned: the comp is 2040 tall, so the bottom of a
    // 3840x2096 capture (padding + Chrome's link bar) is trimmed. The plan's px coordinates are Footage Comp pixels.
    step("swap footage", function () {
        var item = fl.source;
        item.replace(new File(J.footage));
        item.name = new File(J.footage).name.replace(/%20/g, " ");
        if (item.frameRate > 0) fcomp.frameRate = item.frameRate;
        fcomp.duration = item.duration;
        fl.startTime = 0; fl.inPoint = 0; fl.outPoint = item.duration;
        var s = 3840 / item.width * 100;
        fl.property("ADBE Transform Group").property("ADBE Scale").setValue([s, s]);
        fl.property("ADBE Transform Group").property("ADBE Position").setValue([1920, item.height * s / 200]);
        fl.audioEnabled = false;
        L("     " + item.name + " " + item.width + "x" + item.height + " @" + item.frameRate + " " + item.duration.toFixed(2) + "s");
    });

    step("titles", function () {
        setText(findLayer(main, "Intro-Title"), J.title_intro);
        setText(findLayer(main, "Top-Title"), J.title_top);
    });

    step("question cards", function () {
        var trio = ["Q-Card-Dim", "Q-Card-Blur", "Q-Card-Text"];
        var base = [findLayer(main, trio[0]), findLayer(main, trio[1]), findLayer(main, trio[2])];
        var cards = P.qcards || [];
        if (!cards.length) { for (var r = 0; r < 3; r++) base[r].remove(); return; }
        for (var c = cards.length - 1; c >= 0; c--) {
            var q = cards[c], L3 = [];
            for (var i = 0; i < 3; i++) L3.push(c == 0 ? base[i] : base[i].duplicate());
            var d = q.t_in - L3[0].inPoint;
            for (var j = 0; j < 3; j++) {
                L3[j].startTime += d;
                if (c > 0) L3[j].name = trio[j] + " " + (c + 1);
            }
            // 20f fade out ending at t_out (dim opacity, blur radius, text opacity)
            var dimOp = L3[0].property("ADBE Transform Group").property("ADBE Opacity");
            movePair(dimOp, 3, q.t_out - 20 * F30, 20 * F30);
            var blur = L3[1].property("ADBE Effect Parade").property(1).property(1);
            movePair(blur, 3, q.t_out - 20 * F30, 20 * F30);
            var txOp = L3[2].property("ADBE Transform Group").property("ADBE Opacity");
            movePair(txOp, 1, q.t_out - 20 * F30, 20 * F30);
            for (var k = 0; k < 3; k++) L3[k].outPoint = q.t_out + F30;
            L3[0].setTrackMatte(matte, TrackMatteType.ALPHA); L3[1].setTrackMatte(matte, TrackMatteType.ALPHA);
            var txIn = L3[2].inPoint;
            if (q.text === "") L3[2].remove();   // text-less card: dim + blur only (e.g. a slot for a custom animation)
            else setTextKeepCentre(L3[2], q.text, txIn + 1.5);
            L("     card " + (c + 1) + " " + L3[0].inPoint.toFixed(3) + "-" + L3[0].outPoint.toFixed(3) + (q.text === "" ? " (no text)" : " text in " + txIn.toFixed(3)));
        }
    });

    // Pre-rendered clips with alpha (html_anim_render.py), e.g. a problem-statement animation over a text-less
    // question card. They sit above the dim/blur layers and are matted to the window.
    step("overlays", function () {
        var ov = P.overlays || [];
        if (!ov.length) return;
        var top = null;
        for (var i = 1; i <= main.numLayers; i++) if (main.layer(i).name.indexOf("Q-Card-") == 0) { top = main.layer(i); break; }
        var of = findItem("Overlays", "Folder") || app.project.items.addFolder("Overlays");
        for (var o = 0; o < ov.length; o++) {
            var it;
            if (/\.jsx$/i.test(ov[o].file)) {
                // a scene built as native AE layers (preferred: the user can edit it). The file evaluates to a
                // function(env) that returns the scene comp. Read + eval: $.evalFile fails on paths with [ ].
                var sf = new File(ov[o].file); sf.encoding = "UTF-8"; sf.open("r"); var src = sf.read(); sf.close();
                var sfo = app.project.items.addFolder(ov[o].name); sfo.parentFolder = of;
                it = eval(src)({ dir: sf.parent.fsName.replace(/\\/g, "/"), folder: sfo });
            } else {
                it = app.project.importFile(new ImportOptions(new File(ov[o].file)));
                it.parentFolder = of;
            }
            var ly = main.layers.add(it);
            ly.name = ov[o].name; ly.startTime = ov[o].t; ly.label = 10;
            if (top) ly.moveBefore(top); else ly.moveBefore(findLayer(main, "Top-Title"));
            if (ov[o].matte) ly.setTrackMatte(matte, TrackMatteType.ALPHA);
            L("     " + ov[o].name + " " + ly.inPoint.toFixed(3) + "-" + ly.outPoint.toFixed(3));
        }
    });

    var voItems = {};
    step("import VO", function () {
        var vf = findItem("VOs", "Folder") || app.project.items.addFolder("VOs");
        var af = null;
        for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it.typeName == "Folder" && it.name == "Alt Takes" && it.parentFolder == vf) af = it; }
        if (!af) { af = app.project.items.addFolder("Alt Takes"); af.parentFolder = vf; }
        for (var v = 0; v < J.vo.length; v++) {
            var m = app.project.importFile(new ImportOptions(new File(J.vo[v].file)));
            m.parentFolder = vf; voItems[J.vo[v].line] = m;
        }
        for (var a = 0; a < (J.alt_takes || []).length; a++) {
            var x = app.project.importFile(new ImportOptions(new File(J.alt_takes[a]))); x.parentFolder = af;
        }
    });
    step("VO layers", function () {
        var anchor = findLayer(main, "Boxes-Null-1");
        for (var i = P.vo.length - 1; i >= 0; i--) {
            var v = P.vo[i], ly = main.layers.add(voItems[v.line]);
            ly.startTime = v.t; ly.label = 13;
            if (v.a !== undefined) {
                // a phrase of the line (P.say): trim inside the silence around it, with 2-frame fades so no cut clicks
                ly.inPoint = v.t + v.a; ly.outPoint = v.t + v.b;
                ly.name = "VO " + v.line + " @ " + v.speech[0].toFixed(2);
                var lv = ly.property("ADBE Audio Group").property("ADBE Audio Levels");
                lv.setValueAtTime(ly.inPoint, [-48, -48]); lv.setValueAtTime(ly.inPoint + 2 * F30, [0, 0]);
                lv.setValueAtTime(ly.outPoint - 2 * F30, [0, 0]); lv.setValueAtTime(ly.outPoint, [-48, -48]);
            }
            if (anchor) ly.moveBefore(anchor);
        }
    });

    step("highlights", function () {
        var proto = findLayer(main, "HL-Prototype");
        var grp0 = proto.property("ADBE Root Vectors Group").property(1);
        var size0 = grp0.property("ADBE Vectors Group").property("ADBE Vector Shape - Rect").property("ADBE Vector Rect Size").value;
        var ramp0 = proto.property("ADBE Effect Parade").property("ADBE Ramp");
        var rs0 = ramp0.property("ADBE Ramp-0001").value, re0 = ramp0.property("ADBE Ramp-0003").value;
        for (var h = 0; h < (P.highlights || []).length; h++) {
            var hl = P.highlights[h], ly = proto.duplicate();
            ly.name = hl.name; ly.enabled = true;
            ly.property("ADBE Transform Group").property("ADBE Position").setValue(hl.pos);
            var rect = ly.property("ADBE Root Vectors Group").property(1).property("ADBE Vectors Group").property("ADBE Vector Shape - Rect");
            rect.property("ADBE Vector Rect Size").setValue(hl.size);
            rect.property("ADBE Vector Rect Position").setValue([hl.size[0] / 2, hl.size[1] / 2]);
            if (hl.round) rect.property("ADBE Vector Rect Roundness").setValue(hl.round);
            // Gradient: a mint -> purple diagonal that starts outside the top-left corner and ends outside the
            // bottom-right one, in the layer's own coordinates (the points carry a toComp() expression). This is how
            // the user set every highlight by hand in the Account Review v1; scaling the prototype's points put the
            // ramp far below the box and the stroke came out one flat colour.
            var w = hl.size[0], hh = hl.size[1];
            var ramp = ly.property("ADBE Effect Parade").property("ADBE Ramp");
            ramp.property("ADBE Ramp-0001").setValue([-0.3 * w, -0.2 * w]);
            ramp.property("ADBE Ramp-0003").setValue([1.3 * w, hh + 0.3 * w]);
            if (hl.stroke) {
                try { ly.property("ADBE Root Vectors Group").property(1).property("ADBE Vectors Group")
                        .property("ADBE Vector Graphic - Stroke").property("ADBE Vector Stroke Width").setValue(hl.stroke); } catch (eS) { L("     (stroke width not set: " + eS + ")"); }
            }
            ly.startTime += hl.t - ly.inPoint;
            if (hl.draw) {
                // shorter draw-on for small elements: pull the last Start/End trim key in to inPoint + draw
                try {
                    var trim = null, rv = ly.property("ADBE Root Vectors Group");
                    for (var q = 1; q <= rv.numProperties; q++) if (rv.property(q).matchName == "ADBE Vector Filter - Trim") trim = rv.property(q);
                    var tk = ["ADBE Vector Trim Start", "ADBE Vector Trim End"];
                    for (var q2 = 0; q2 < 2; q2++) {
                        var tp = trim.property(tk[q2]), kk = tp.numKeys, kv = tp.keyValue(kk);
                        var ei = tp.keyInTemporalEase(kk), eo = tp.keyOutTemporalEase(kk);
                        var ii = tp.keyInInterpolationType(kk), oi = tp.keyOutInterpolationType(kk);
                        tp.removeKey(kk);
                        var nk = tp.addKey(ly.inPoint + hl.draw);
                        tp.setValueAtKey(nk, kv); tp.setTemporalEaseAtKey(nk, ei, eo); tp.setInterpolationTypeAtKey(nk, ii, oi);
                    }
                } catch (eT) { L("     (draw time not set: " + eT + ")"); }
            }
            ly.setTrackMatte(matte, TrackMatteType.ALPHA);
            L("     " + hl.name + " " + ly.inPoint.toFixed(3) + "-" + ly.outPoint.toFixed(3));
        }
        proto.remove();
    });

    // Footage shots: every outgoing layer runs under the next one through its crossfade + 2 frames, so float in/out
    // points on stretched layers can never leave an empty frame at a cut.
    step("footage shots", function () {
        for (var i = main.numLayers; i >= 1; i--) { var s = main.layer(i).source; if (s && s.id == fcomp.id) main.layer(i).remove(); }
        var prev = bgw;
        for (var n = 0; n < P.shots.length; n++) {
            var sh = P.shots[n], nx = P.shots[n + 1];
            var ly = main.layers.add(fcomp);
            ly.moveBefore(prev); prev = ly;
            ly.name = sh.name; ly.parent = zoomNull;
            var tr = ly.property("ADBE Transform Group");
            tr.property("ADBE Position").setValue([45.9999, -153.7599]);
            tr.property("ADBE Scale").setValue([92.9, 92.9]);
            ly.audioEnabled = false; ly.label = sh.under ? 14 : (sh.xin ? 9 : 1);
            if (sh.type == "freeze") {
                ly.startTime = sh.tin;
                ly.timeRemapEnabled = true;
                var trm = ly.property("ADBE Time Remapping");
                while (trm.numKeys > 1) trm.removeKey(trm.numKeys);
                trm.setValueAtKey(1, sh.f0);
                trm.setInterpolationTypeAtKey(1, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
            } else {
                ly.stretch = 100 / sh.speed;
                ly.startTime = sh.tin - sh.f0 / sh.speed;
            }
            var out = nx ? nx.tin + (nx.xin || 0) * F30 + 2 * F30 : sh.tout;
            if (sh.under) out = sh.tout + 2 * F30;
            ly.inPoint = sh.tin; ly.outPoint = out;
            ly.setTrackMatte(matte, TrackMatteType.ALPHA);
            if (sh.xin) {
                var op = tr.property("ADBE Opacity");
                op.setValueAtTime(sh.tin, 0); op.setValueAtTime(sh.tin + sh.xin * F30, 100);
                ease33(op);
            }
        }
        L("     " + P.shots.length + " shots");
        // paint-out patches (P.patch): a masked freeze of a clean frame over part of the footage
        var pt = P.patches || [];
        for (var q = 0; q < pt.length; q++) {
            var pl = main.layers.add(fcomp);
            pl.moveBefore(prev); prev = pl;
            pl.name = pt[q].name; pl.parent = zoomNull; pl.label = 11; pl.audioEnabled = false;
            var ptr = pl.property("ADBE Transform Group");
            ptr.property("ADBE Position").setValue([45.9999, -153.7599]);
            ptr.property("ADBE Scale").setValue([92.9, 92.9]);
            pl.startTime = pt[q].tin; pl.timeRemapEnabled = true;
            var prm = pl.property("ADBE Time Remapping");
            while (prm.numKeys > 1) prm.removeKey(prm.numKeys);
            prm.setValueAtKey(1, pt[q].f);
            prm.setInterpolationTypeAtKey(1, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
            pl.inPoint = pt[q].tin; pl.outPoint = pt[q].tout;
            var b = pt[q].box, sh = new Shape();
            sh.vertices = [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]]; sh.closed = true;
            pl.property("ADBE Mask Parade").addProperty("ADBE Mask Atom").property("ADBE Mask Shape").setValue(sh);
            pl.setTrackMatte(matte, TrackMatteType.ALPHA);
            if (pt[q].xin) {
                var pop = ptr.property("ADBE Opacity");
                pop.setValueAtTime(pt[q].tin, 0); pop.setValueAtTime(pt[q].tin + pt[q].xin * F30, 100); ease33(pop);
            }
        }
        if (pt.length) L("     " + pt.length + " patches");
    });

    // Footage lift (keys in recording time): raise the recording so a cursor at its very bottom edge stays in frame.
    step("footage lift", function () {
        var pos = fl.property("ADBE Transform Group").property("ADBE Position");
        var base = pos.value; clearKeys(pos);
        var lift = P.lift || [];
        for (var i = 0; i < lift.length; i++) pos.setValueAtTime(lift[i][0], [1920, base[1] - lift[i][1]]);
        if (lift.length) brandEase(pos);
        L("     lift keys " + pos.numKeys);
    });

    step("camera (Zoom-Null)", function () {
        var tr = zoomNull.property("ADBE Transform Group");
        var pos = tr.property("ADBE Position"), sc = tr.property("ADBE Scale");
        clearKeys(pos); clearKeys(sc);
        pos.setValue(P.rest.pos); sc.setValue([100, 100]);
        for (var i = 0; i < P.zoom.length; i++) {
            var z = P.zoom[i];
            pos.setValueAtTime(z.t, [z.pos[0], z.pos[1]]);
            sc.setValueAtTime(z.t, [z.scale, z.scale]);
        }
        brandEase(pos); brandEase(sc);
        // camera cuts (P.cut): hold the key before the cut so the jump takes no frames
        for (var h = 0; h < P.zoom.length; h++) if (P.zoom[h].hold) {
            var kp = pos.nearestKeyIndex(P.zoom[h].t), ks = sc.nearestKeyIndex(P.zoom[h].t);
            pos.setInterpolationTypeAtKey(kp, pos.keyInInterpolationType(kp), KeyframeInterpolationType.HOLD);
            sc.setInterpolationTypeAtKey(ks, sc.keyInInterpolationType(ks), KeyframeInterpolationType.HOLD);
        }
        L("     " + P.zoom.length + " keys");
    });

    // Music: head plays to the cut, tail layer is offset by the jump (whole 4-bar phrases), 1-frame -4dB crossfade.
    step("music edit", function () {
        var mc = findItem("BG-Music-Edit", "Composition");
        var head = null, tail = null;
        for (var i = 1; i <= mc.numLayers; i++) {
            if (mc.layer(i).name.indexOf("Music - Head") == 0) head = mc.layer(i);
            if (mc.layer(i).name.indexOf("Music - Tail") == 0) tail = mc.layer(i);
        }
        var M = P.music, dur = Math.ceil((M.end + 0.5) * 30) / 30;
        mc.duration = Math.max(dur, 1);
        var lh = head.property("ADBE Audio Group").property("ADBE Audio Levels"), lt = tail.property("ADBE Audio Group").property("ADBE Audio Levels");
        clearKeys(lh); clearKeys(lt);
        head.startTime = 0; head.inPoint = 0;
        if (Math.abs(M.jump) < 1e-6) {
            head.name = "Music - Head (full track)"; head.outPoint = dur; tail.enabled = false;
            mc.comment = "Original track, no edit. Final hit at " + M.hit.toFixed(2) + "s.";
        } else {
            var cut = M.cut;
            head.name = "Music - Head (to bar " + M.head_bar + ")"; head.outPoint = cut + F30;
            lh.setValueAtTime(cut - F30, [0, 0]); lh.setValueAtTime(cut, [-4, -4]); lh.setValueAtTime(cut + F30, [-40, -40]);
            tail.enabled = true; tail.name = "Music - Tail (from bar " + M.tail_bar + ")";
            tail.startTime = -M.jump; tail.inPoint = cut - F30; tail.outPoint = dur;
            lt.setValueAtTime(cut - F30, [-40, -40]); lt.setValueAtTime(cut, [-4, -4]); lt.setValueAtTime(cut + F30, [0, 0]);
            mc.comment = "Original track 0-" + cut.toFixed(2) + "s (bar " + M.head_bar + ") then jump " + (M.jump / M.bar).toFixed(0) +
                " bars to " + (cut + M.jump).toFixed(2) + "s (bar " + M.tail_bar + "). Bar = " + M.bar.toFixed(4) + "s. Final hit at " +
                M.hit.toFixed(2) + "s. Change the tail's start by whole 4-bar phrases to lengthen/shorten.";
        }
        var ml = findLayer(main, "BG-Music-Edit");
        ml.startTime = 0; ml.inPoint = 0; ml.outPoint = dur;
        var lv = ml.property("ADBE Audio Group").property("ADBE Audio Levels");
        clearKeys(lv);
        for (var d = 0; d < P.duck.length; d++) lv.setValueAtTime(fr(P.duck[d][0]), [P.duck[d][1], P.duck[d][1]]);
        for (var k = 1; k <= lv.numKeys; k++) lv.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
    });

    // Outro: window drops at t_out (end-card transition), top title/logo fade 7f later, end card layers start at t_out.
    step("outro", function () {
        var T = P.t_out;
        movePair(bgw.property("ADBE Transform Group").property("ADBE Position"), 3, T);
        var tops = [findLayer(main, "Top-Title"), findLayer(main, "zluri-logo-top")];
        for (var i = 0; i < tops.length; i++) movePair(tops[i].property("ADBE Transform Group").property("ADBE Opacity"), 3, T + 0.2333);
        var ends = [findLayer(main, "www.zluri.com"), findLayer(main, "End-Logo")];
        for (var j = 0; j < ends.length; j++) { ends[j].startTime += T - ends[j].inPoint; ends[j].outPoint = main.duration; }
    });

    step("markers + work area", function () {
        var mp = main.markerProperty;
        while (mp.numKeys > 0) mp.removeKey(1);
        for (var i = 0; i < P.markers.length; i++) mp.setValueAtTime(P.markers[i].t, new MarkerValue(P.markers[i].c));
        mp.setValueAtTime(P.t_out, new MarkerValue("End card"));
        main.workAreaStart = 0; main.workAreaDuration = P.end;
    });

    step("coverage check", function () {
        var bad = [];
        for (var f = Math.round(6.1 * 30); f <= Math.round((P.t_out + 1.0) * 30); f++) {
            var t = f / 30, on = 0;
            for (var i = 1; i <= main.numLayers; i++) {
                var l = main.layer(i), s = l.source;
                if (s && s.id == fcomp.id && l.enabled && l.activeAtTime(t)) on++;
            }
            if (on == 0) bad.push(t.toFixed(3));
        }
        L("     empty frames: " + (bad.length ? bad.join(", ") : "none"));
        if (bad.length) throw new Error(bad.length + " empty frames");
    });

    step("save", function () { proj.save(new File(J.out)); });
    app.endSuppressDialogs(false);
    L("saved " + app.project.file.fsName);
    zpsWriteLog();
})();
