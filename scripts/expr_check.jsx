// Lists every expression error in a project (comp / layer / property / error), optionally at a few comp times.
// Job: { src }  (opens src if given, otherwise checks the open project). Read-only: never saves.
$.evalFile(ZPS_SCRIPTS + "zps_lib.jsxinc");
(function () {
    var J = zpsInit();
    app.beginSuppressDialogs();
    if (J.src) { try { zpsOpen(J.src); } catch (e) { L("FAIL " + e.toString()); app.endSuppressDialogs(false); zpsWriteLog(); return; } }
    var n = 0;
    function walk(comp, layer, g, path) {
        for (var i = 1; i <= g.numProperties; i++) {
            var p = g.property(i);
            if (!p) continue;
            if (p.propertyType == PropertyType.PROPERTY) {
                var err = "";
                try { if (p.canSetExpression && p.expressionEnabled && p.expression != "") { p.valueAtTime(layer.inPoint + 0.5, false); err = p.expressionError; } } catch (e) { err = String(e); }
                if (err) { n++; L(comp.name + " | [" + layer.index + "] " + layer.name + " | " + path + "/" + p.name + " | " + err.split("\n")[0]); }
            } else walk(comp, layer, p, path + "/" + p.name);
        }
    }
    for (var c = 1; c <= app.project.numItems; c++) {
        var comp = app.project.item(c);
        if (comp.typeName != "Composition") continue;
        for (var l = 1; l <= comp.numLayers; l++) walk(comp, comp.layer(l), comp.layer(l), "");
    }
    L(n + " expression errors");
    app.endSuppressDialogs(false);
    zpsWriteLog();
})();
