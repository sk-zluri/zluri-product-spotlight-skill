// Dumps one project (every comp, layer, keyframe with eases, expressions) to JSON for diffing. Read-only: never saves.
// Job: { src, out }.  Text view: python aep_dump_text.py out.json out.txt
$.evalFile(ZPS_SCRIPTS + "zps_lib.jsxinc");
(function () {
    var JOB = zpsInit();
    function esc(s) {
        s = String(s);
        var r = "";
        for (var i = 0; i < s.length; i++) {
            var c = s.charAt(i), code = s.charCodeAt(i);
            if (c == "\\") r += "\\\\";
            else if (c == "\"") r += "\\\"";
            else if (c == "\n") r += "\\n";
            else if (c == "\r") r += "\\r";
            else if (c == "\t") r += "\\t";
            else if (code < 32) r += " ";
            else r += c;
        }
        return r;
    }
    function J(v) {
        if (v === null || v === undefined) return "null";
        var t = typeof v;
        if (t == "number") return isFinite(v) ? String(Math.round(v * 10000) / 10000) : "null";
        if (t == "boolean") return v ? "true" : "false";
        if (t == "string") return "\"" + esc(v) + "\"";
        if (v instanceof Array) {
            var a = [];
            for (var i = 0; i < v.length; i++) a.push(J(v[i]));
            return "[" + a.join(",") + "]";
        }
        var o = [];
        for (var k in v) if (v.hasOwnProperty(k)) o.push("\"" + esc(k) + "\":" + J(v[k]));
        return "{" + o.join(",") + "}";
    }
    function interpName(t) {
        if (t == KeyframeInterpolationType.LINEAR) return "linear";
        if (t == KeyframeInterpolationType.BEZIER) return "bezier";
        if (t == KeyframeInterpolationType.HOLD) return "hold";
        return String(t);
    }
    function textDoc(td) {
        var o = { text: td.text };
        try { o.font = td.font; o.fontSize = td.fontSize; o.fontStyle = td.fontStyle; } catch (e) {}
        try { o.fillColor = td.applyFill ? td.fillColor : null; } catch (e) {}
        try { o.strokeColor = td.applyStroke ? td.strokeColor : null; o.strokeWidth = td.strokeWidth; } catch (e) {}
        try { o.tracking = td.tracking; o.leading = td.leading; o.autoLeading = td.autoLeading; } catch (e) {}
        try { o.justification = String(td.justification); } catch (e) {}
        try { o.boxText = td.boxText; if (td.boxText) { o.boxSize = td.boxTextSize; } } catch (e) {}
        try { o.allCaps = td.allCaps; o.fauxBold = td.fauxBold; } catch (e) {}
        return o;
    }
    function val(prop, v) {
        var vt = prop.propertyValueType;
        if (vt == PropertyValueType.NO_VALUE || vt == PropertyValueType.CUSTOM_VALUE) return "<custom>";
        if (vt == PropertyValueType.TEXT_DOCUMENT) return textDoc(v);
        if (vt == PropertyValueType.SHAPE) {
            var o = { closed: v.closed, n: v.vertices.length, vertices: v.vertices };
            if (v.vertices.length <= 16) { o.inT = v.inTangents; o.outT = v.outTangents; }
            return o;
        }
        if (vt == PropertyValueType.MARKER) return { comment: v.comment, duration: v.duration };
        if (vt == PropertyValueType.LAYER_INDEX || vt == PropertyValueType.MASK_INDEX) return v;
        return v;
    }
    function eases(arr) {
        var r = [];
        for (var i = 0; i < arr.length; i++) r.push([arr[i].speed, arr[i].influence]);
        return r;
    }
    function dumpProp(p, fps) {
        var o = { n: p.name, mn: p.matchName };
        var hasKeys = p.numKeys > 0;
        var hasExpr = false;
        try { hasExpr = p.canSetExpression && p.expressionEnabled && p.expression != ""; } catch (e) {}
        var modified = false;
        try { modified = p.isModified; } catch (e) {}
        if (!hasKeys && !hasExpr && !modified) return null;
        if (hasExpr) {
            o.expr = p.expression; try { o.exprErr = p.expressionError; } catch (e) {}
            // the value UNDER the expression (what the user drags in AE, e.g. a highlight's gradient points)
            if (!hasKeys) { try { o.pre = val(p, p.valueAtTime(0, true)); } catch (e) {} }
        }
        if (hasKeys) {
            o.keys = [];
            for (var k = 1; k <= p.numKeys; k++) {
                var kf = { t: p.keyTime(k), f: Math.round(p.keyTime(k) * fps * 100) / 100 };
                try { kf.v = val(p, p.keyValue(k)); } catch (e) { kf.v = "<err>"; }
                try {
                    kf.iI = interpName(p.keyInInterpolationType(k));
                    kf.oI = interpName(p.keyOutInterpolationType(k));
                    kf.eIn = eases(p.keyInTemporalEase(k));
                    kf.eOut = eases(p.keyOutTemporalEase(k));
                    if (p.keyTemporalAutoBezier(k)) kf.autoBez = true;
                    if (p.keyTemporalContinuous(k)) kf.cont = true;
                    if (p.isSpatial) {
                        kf.sIn = p.keyInSpatialTangent(k);
                        kf.sOut = p.keyOutSpatialTangent(k);
                        if (p.keyRoving(k)) kf.rov = true;
                    }
                } catch (e) {}
                o.keys.push(kf);
            }
        } else {
            try { o.v = val(p, p.value); } catch (e) { o.v = "<err>"; }
        }
        return o;
    }
    function dumpGroup(g, fps) {
        var kids = [];
        for (var i = 1; i <= g.numProperties; i++) {
            var p = g.property(i);
            if (!p) continue;
            if (p.propertyType == PropertyType.PROPERTY) {
                var d = dumpProp(p, fps);
                if (d) kids.push(d);
            } else {
                var sub = dumpGroup(p, fps);
                var keep = sub.length > 0 || (g.matchName == "ADBE Effect Parade") || (g.matchName == "ADBE Root Vectors Group") || (g.matchName == "ADBE Vectors Group");
                if (keep) {
                    var go = { n: p.name, mn: p.matchName, c: sub };
                    try { if (p.propertyType == PropertyType.INDEXED_GROUP || p.propertyType == PropertyType.NAMED_GROUP) { if (!p.enabled) go.disabled = true; } } catch (e) {}
                    kids.push(go);
                }
            }
        }
        return kids;
    }
    function layerType(L) {
        if (L instanceof TextLayer) return "text";
        if (L instanceof ShapeLayer) return "shape";
        if (L instanceof CameraLayer) return "camera";
        if (L instanceof LightLayer) return "light";
        if (L instanceof AVLayer) {
            if (L.nullLayer) return "null";
            if (L.adjustmentLayer) return "adjustment";
            var s = L.source;
            if (s instanceof CompItem) return "precomp";
            if (s && s.mainSource instanceof SolidSource) return "solid";
            if (s && s.mainSource instanceof FileSource) return s.hasVideo ? "footage" : "audio";
            return "av";
        }
        return "?";
    }
    function dumpLayer(L, fps) {
        var o = {
            i: L.index, n: L.name, type: layerType(L),
            "in": L.inPoint, out: L.outPoint, start: L.startTime, stretch: L.stretch,
            inF: Math.round(L.inPoint * fps), outF: Math.round(L.outPoint * fps),
            en: L.enabled, label: L.label
        };
        try { if (L.parent) o.parent = L.parent.index; } catch (e) {}
        try { if (L.source) o.src = L.source.name; } catch (e) {}
        try { o.blend = String(L.blendingMode); } catch (e) {}
        try { if (L.hasTrackMatte) { o.matte = String(L.trackMatteType); try { o.matteLayer = L.trackMatteLayer ? L.trackMatteLayer.index : null; } catch (e) {} } } catch (e) {}
        try { if (L.isTrackMatte) o.isMatte = true; } catch (e) {}
        try { if (L.threeDLayer) o.threeD = true; } catch (e) {}
        try { if (L.motionBlur) o.mb = true; } catch (e) {}
        try { if (L.timeRemapEnabled) o.timeRemap = true; } catch (e) {}
        try { if (L.collapseTransformation) o.collapse = true; } catch (e) {}
        try { if (L.hasAudio) { o.audio = L.audioEnabled; } } catch (e) {}
        try { if (L.shy) o.shy = true; if (L.solo) o.solo = true; if (L.guideLayer) o.guide = true; } catch (e) {}
        try { if (L.comment) o.comment = L.comment; } catch (e) {}
        try { if (L.quality) o.quality = String(L.quality); } catch (e) {}
        o.props = dumpGroup(L, fps);
        return o;
    }
    function dumpProject(path, outPath) {
        zpsOpen(path);
        var P = app.project, items = [];
        for (var i = 1; i <= P.numItems; i++) {
            var it = P.item(i);
            var o = { id: it.id, n: it.name, kind: it.typeName };
            try { if (it.parentFolder && it.parentFolder != P.rootFolder) o.folder = it.parentFolder.name; } catch (e) {}
            try { if (it.comment) o.comment = it.comment; } catch (e) {}
            if (it instanceof CompItem) {
                o.w = it.width; o.h = it.height; o.fps = it.frameRate; o.dur = it.duration;
                o.bg = it.bgColor; o.waStart = it.workAreaStart; o.waDur = it.workAreaDuration;
                o.markers = [];
                try { var mp = it.markerProperty; for (var m = 1; m <= mp.numKeys; m++) o.markers.push({ t: mp.keyTime(m), c: mp.keyValue(m).comment }); } catch (e) {}
                o.layers = [];
                for (var l = 1; l <= it.numLayers; l++) {
                    try { o.layers.push(dumpLayer(it.layer(l), it.frameRate)); } catch (e) { o.layers.push({ i: l, err: String(e) }); }
                }
            } else if (it instanceof FootageItem) {
                try { o.file = it.file ? it.file.fsName : null; } catch (e) {}
                try { o.missing = it.footageMissing; } catch (e) {}
                o.w = it.width; o.h = it.height; o.dur = it.duration; o.fps = it.frameRate;
                try { if (it.mainSource instanceof SolidSource) o.solidColor = it.mainSource.color; } catch (e) {}
            }
            items.push(o);
        }
        writeText(outPath, J({ project: path, items: items }));
    }
    app.beginSuppressDialogs();
    step("dump " + JOB.src, function () { dumpProject(JOB.src, JOB.out); });
    app.endSuppressDialogs(false);
    zpsWriteLog();
})();
