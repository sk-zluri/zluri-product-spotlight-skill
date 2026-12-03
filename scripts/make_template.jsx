// Maintenance: turn a finished Product Spotlight project into the skill's clean template.
// Job: { src, out, rename: {old: new}, remove: [names], relink: {itemName: file}, title_placeholder, top_placeholder,
//        q_placeholder, main_name }
// Strips the video-specific parts (footage shots, VO, zoom keys, lift keys, markers), keeps every brand element.
$.evalFile(ZPS_SCRIPTS + "zps_lib.jsxinc");
(function () {
    var J = zpsInit();
    app.beginSuppressDialogs();
    var proj; try { proj = zpsOpen(J.src); } catch (e) { L("FAIL " + e.toString()); app.endSuppressDialogs(false); zpsWriteLog(); return; }
    var main = findMainComp(), fcomp = findFootageComp(main);
    var zoomNull = findLayer(main, "Zoom-Null"), matte = findLayer(main, "Matte"), bgw = findLayer(main, "BG-Window");
    L("main " + main.name + ", footage comp " + (fcomp ? fcomp.id : "none"));

    step("rename + remove layers", function () {
        for (var o in J.rename) if (J.rename.hasOwnProperty(o)) {
            var ls = findLayers(main, function (l) { return l.name == o; });
            for (var i = 0; i < ls.length; i++) ls[i].name = J.rename[o][i] || J.rename[o][0];
        }
        for (var r = 0; r < J.remove.length; r++) {
            var x = findLayers(main, function (l) { return l.name == J.remove[r]; });
            for (var k = 0; k < x.length; k++) x[k].remove();
        }
    });
    step("strip footage shots -> one placeholder", function () {
        for (var i = main.numLayers; i >= 1; i--) { var s = main.layer(i).source; if (s && s.id == fcomp.id) main.layer(i).remove(); }
        var ly = main.layers.add(fcomp);
        ly.moveBefore(bgw); ly.name = "Footage placeholder"; ly.parent = zoomNull;
        var tr = ly.property("ADBE Transform Group");
        tr.property("ADBE Position").setValue([45.9999, -153.7599]); tr.property("ADBE Scale").setValue([92.9, 92.9]);
        ly.startTime = 6.1; ly.inPoint = 6.1; ly.outPoint = 82.0; ly.audioEnabled = false;
        ly.setTrackMatte(matte, TrackMatteType.ALPHA);
        var fl = footageLayerOf(fcomp), pos = fl.property("ADBE Transform Group").property("ADBE Position");
        clearKeys(pos); pos.setValue([1920, fl.source.height / 2]);
    });
    step("strip VO", function () {
        for (var i = main.numLayers; i >= 1; i--) {
            var s = main.layer(i).source;
            if (s && s.typeName == "Footage" && s.hasAudio && !s.hasVideo && /VO-Line/.test(s.name)) main.layer(i).remove();
        }
        for (var j = app.project.numItems; j >= 1; j--) {
            var it = app.project.item(j);
            if (it.typeName == "Footage" && /VO-Line/.test(it.name)) it.remove();
        }
        for (var k = app.project.numItems; k >= 1; k--) {
            var f = app.project.item(k);
            if (f.typeName == "Folder" && f.name == "Alt Takes" && f.numItems == 0) f.remove();
        }
    });
    step("reset camera + markers", function () {
        var tr = zoomNull.property("ADBE Transform Group");
        var p = tr.property("ADBE Position"), s = tr.property("ADBE Scale");
        clearKeys(p); clearKeys(s); p.setValue([-3.9355, 77.7]); s.setValue([100, 100]);
        var mp = main.markerProperty; while (mp.numKeys > 0) mp.removeKey(1);
    });
    step("placeholder texts", function () {
        setText(findLayer(main, "Intro-Title"), J.title_placeholder);
        setText(findLayer(main, "Top-Title"), J.top_placeholder);
        setTextKeepCentre(findLayer(main, "Q-Card-Text"), J.q_placeholder, findLayer(main, "Q-Card-Text").inPoint + 2);
        var old = main.name;
        main.name = J.main_name;
        L("     self-comp expression refs fixed: " + fixSelfCompRefs(main, old));
    });
    step("relink assets", function () {
        for (var n in J.relink) if (J.relink.hasOwnProperty(n)) {
            var it = findItem(n, "Footage");
            if (it) { it.replace(new File(J.relink[n])); it.name = n; L("     relinked " + n); }
            else L("     (no item " + n + ")");
        }
    });
    step("remove unused", function () { app.project.removeUnusedFootage(); });
    step("save template", function () { proj.save(new File(J.out)); });
    app.endSuppressDialogs(false);
    zpsWriteLog();
})();
