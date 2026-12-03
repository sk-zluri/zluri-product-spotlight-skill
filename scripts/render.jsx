// Renders the main comp's work area to job.out as H.264 (40 Mbps template if present). Never saves the project.
// Job: { src, out }
$.evalFile(ZPS_SCRIPTS + "zps_lib.jsxinc");
(function () {
    var J = zpsInit();
    app.beginSuppressDialogs();
    step("render", function () {
        zpsOpen(J.src);
        var main = findMainComp();
        main.resolutionFactor = [1, 1];
        // where each VO line actually sits (the user may have moved/trimmed them) -> subtitles (make_srt.py)
        if (J.vo_out) {
            var vo = [], w0 = main.workAreaStart;
            for (var i = 1; i <= main.numLayers; i++) {
                var ly = main.layer(i), m = ly.source ? /VO-Line-(\d+)\.(?:mp3|wav)$/.exec(ly.source.name) : null;
                if (!m || !ly.hasAudio || !ly.audioEnabled) continue;
                vo.push('{"line": ' + m[1] + ', "start": ' + (ly.startTime - w0) + ', "in": ' + (ly.inPoint - w0) +
                        ', "out": ' + (ly.outPoint - w0) + ', "stretch": ' + ly.stretch + '}');
            }
            writeText(J.vo_out, "[\n" + vo.join(",\n") + "\n]\n");
            L("     VO layers: " + vo.length);
        }
        var rq = app.project.renderQueue;
        while (rq.numItems > 0) rq.item(1).remove();
        var item = rq.items.add(main);
        item.timeSpanStart = main.workAreaStart; item.timeSpanDuration = main.workAreaDuration;
        var om = item.outputModule(1), names = om.templates, pick = null;
        for (var t = 0; t < names.length; t++) if (/H\.264.*40/.test(names[t])) pick = names[t];
        if (!pick) for (var u = 0; u < names.length; u++) if (/H\.264/.test(names[u])) pick = names[u];
        om.applyTemplate(pick); L("     output module: " + pick);
        var outF = new File(J.out);
        if (outF.exists) outF.remove();     // an existing file makes AE stop on an "overwrite?" dialog
        om.file = outF;
        var t0 = new Date().getTime();
        rq.render();
        L("     rendered " + main.name + " in " + ((new Date().getTime() - t0) / 1000) + "s -> " + J.out);
        // the render queue edit marks the project dirty; close without saving so the save file stays as built
        app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
    });
    app.endSuppressDialogs(false);
    zpsWriteLog();
})();
