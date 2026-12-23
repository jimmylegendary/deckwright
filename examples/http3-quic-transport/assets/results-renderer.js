/* deckwright — declarative data-viz & Pareto renderer for [data-results="..."] slots.
 * Reads window.DECK_RESULTS and renders charts, KPIs, status/provenance chips, compact
 * tabular views, and multi-view Log-Log Pareto panels synchronously BEFORE runtime.js
 * so O-key overview clones include rendered charts.
 * Every color is a CSS custom property (--viz-1..3, --text-1..3, --surface), so pressing
 * T (theme cycle) recolors all charts instantaneously without JS redraw. */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    if (typeof process !== 'undefined' && process.argv && process.argv.indexOf('--help') >= 0) {
      console.log('deckwright results-renderer.js (browser runtime asset)');
    }
    return;
  }

  /* Strip duplicate [id] inside .overview clones so inline SVG aria-labelledby IDs remain unique. */
  (function guardOverviewIds() {
    function strip(root) { Array.prototype.forEach.call(root.querySelectorAll('[id]'), function (el) { el.removeAttribute('id'); }); }
    function scan() { var ov = document.querySelector('.overview'); if (ov) { strip(ov); return true; } return false; }
    if (scan() || !window.MutationObserver) return;
    function watch() {
      if (!document.body) return;
      var mo = new MutationObserver(function () { if (scan()) mo.disconnect(); });
      mo.observe(document.body, { childList: true });
    }
    if (document.body) watch(); else document.addEventListener('DOMContentLoaded', function () { if (!scan()) watch(); });
  })();

  var R = window.DECK_RESULTS;
  var deck = document.querySelector('.deck');
  if (!deck) return;

  function qsa(root, sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }
  function slots(name) { return qsa(deck, '[data-results="' + name + '"]'); }
  function fill(name, html) { slots(name).forEach(function (el) { el.innerHTML = html; }); }

  if (!R) {
    window.DECK_RESULTS_RENDERED = { ok: true, slots: 0, empty: true };
    return;
  }

  /* ------------------------------------------------------------ formatting */
  function sig(v, d) {
    if (v == null || isNaN(v)) return '-';
    if (v === 0) return '0';
    var p = Math.pow(10, d - Math.ceil(Math.log10(Math.abs(v))));
    var x = Math.round(v * p) / p;
    return String(+x.toPrecision(d));
  }
  function compact(v) {
    if (v == null || isNaN(v)) return '-';
    var a = Math.abs(v);
    if (a >= 1e6) return sig(v / 1e6, 3) + 'M';
    if (a >= 1e4) return sig(v / 1e3, 3) + 'K';
    if (a >= 1000) return Math.round(v).toLocaleString('en-US');
    return sig(v, 3);
  }
  function fx(v, d) { return v == null || isNaN(v) ? '-' : (+v).toFixed(d == null ? 2 : d); }
  function p3(v) { return v == null || isNaN(v) ? '-' : (+v).toPrecision(3); }
  function tip(lines) { return esc((lines || []).filter(Boolean).join('|')); }
  function chip(text, title, cls) {
    if (text == null || text === '') return '';
    return '<span class="bd ' + esc(cls || 'plain') + '"' + (title ? ' title="' + esc(title) + '"' : '') + '>' + esc(text) + '</span>';
  }
  function chips(list) { return (list || []).filter(Boolean).join(''); }

  /* ------------------------------------------------------------ svg primitives */
  function svgOpen(w, h, label) {
    return '<svg viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" role="img" aria-label="' + esc(label || 'chart') + '" style="max-width:100%;height:auto">';
  }
  function barPath(x0, y, x1, h) {
    var r = Math.min(4, (x1 - x0) / 2, h / 2);
    if (x1 - x0 < 1) return '';
    return 'M' + x0 + ',' + y + 'H' + (x1 - r) + 'Q' + x1 + ',' + y + ' ' + x1 + ',' + (y + r) + 'V' + (y + h - r) + 'Q' + x1 + ',' + (y + h) + ' ' + (x1 - r) + ',' + (y + h) + 'H' + x0 + 'Z';
  }
  function niceMax(v) {
    if (!v || v <= 0) return 10;
    var e = Math.pow(10, Math.floor(Math.log10(v)));
    var m = v / e;
    var n = m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10;
    return n * e;
  }
  function ticksLin(max, n) {
    var step = niceMax(max / (n || 4));
    var out = [];
    for (var t = 0; t <= max + 1e-9; t += step) out.push(+t.toFixed(6));
    return out;
  }
  function logTicks(lo, hi) {
    var out = [];
    var a = Math.floor(Math.log10(lo)), b = Math.ceil(Math.log10(hi));
    for (var e = a; e <= b; e++) {
      [1, 2, 5].forEach(function (m) {
        var v = m * Math.pow(10, e);
        if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v);
      });
    }
    return out;
  }
  function logTickSet(lo, hi) {
    var all = logTicks(lo, hi);
    var mant = function (t) { return Math.round(t / Math.pow(10, Math.floor(Math.log10(t) + 1e-9))); };
    if (all.length <= 6) return all;
    var k15 = all.filter(function (t) { var m = mant(t); return m === 1 || m === 5; });
    return k15.length <= 6 ? k15 : all.filter(function (t) { return mant(t) === 1; });
  }

  /* Horizontal bar chart */
  function hbars(rows, o) {
    o = o || {};
    var W = o.w || 780, labelW = o.labelW || 260, rowH = o.rowH || 42, thick = Math.min(o.thick || 20, 24), top = o.top || 12, bottom = 30;
    var H = top + rows.length * rowH + bottom, x0 = labelW, x1 = W - (o.padR || 76);
    var maxVal = Math.max.apply(null, rows.map(function (r) { return +r.value || 0; }).concat([1]));
    var max = o.max || niceMax(maxVal * 1.08);
    var sx = function (v) { return x0 + (x1 - x0) * Math.min(Math.max(0, v), max) / max; };
    var unit = o.unit || '';
    var dec = o.dec != null ? o.dec : 2;
    var fmt = o.fmt || function (v) { return fx(v, dec) + unit; };
    var s = svgOpen(W, H, o.label || 'horizontal bar chart');
    ticksLin(max, o.ticks || 4).forEach(function (t) {
      var x = sx(t);
      s += '<line class="grid" x1="' + x + '" x2="' + x + '" y1="' + top + '" y2="' + (H - bottom) + '"/>';
      s += '<text class="tick" x="' + x + '" y="' + (H - 10) + '" text-anchor="middle">' + sig(t, 3) + esc(unit) + '</text>';
    });
    s += '<line class="axis" x1="' + x0 + '" x2="' + x0 + '" y1="' + top + '" y2="' + (H - bottom) + '"/>';
    rows.forEach(function (r, i) {
      var y = top + i * rowH + (rowH - thick) / 2, cy = y + thick / 2;
      if (r.sub) {
        s += '<text class="lbl" x="' + (x0 - 12) + '" y="' + (cy - 3) + '" text-anchor="end">' + esc(r.label) + '</text>';
        s += '<text class="lbl2" x="' + (x0 - 12) + '" y="' + (cy + 14) + '" text-anchor="end">' + esc(r.sub) + '</text>';
      } else {
        s += '<text class="lbl2" x="' + (x0 - 12) + '" y="' + (cy + 5) + '" text-anchor="end">' + esc(r.label) + '</text>';
      }
      var cls = r.series ? ('s' + r.series) : ('bar' + (r.alt ? ' alt' : ''));
      s += '<path class="' + cls + '" d="' + barPath(x0, y, sx(r.value), thick) + '" data-t="' + tip([r.label + (r.sub ? ' - ' + r.sub : ''), (o.metric || 'Value') + ': ' + fmt(r.value), r.note || '']) + '"/>';
      s += '<text class="lbl" x="' + (sx(r.value) + 8) + '" y="' + (cy + 5) + '">' + esc(fmt(r.value)) + '</text>';
    });
    (o.refs || []).forEach(function (rf) {
      var x = sx(rf.v);
      s += '<line class="ref" x1="' + x + '" x2="' + x + '" y1="' + (top - 2) + '" y2="' + (H - bottom) + '"/>';
      s += '<text class="lbl2" x="' + (x + 6) + '" y="' + (top + 12) + '"' + (rf.anchor ? ' text-anchor="' + esc(rf.anchor) + '"' : '') + '>' + esc(rf.label) + '</text>';
    });
    return '<div class="viz">' + s + '</svg></div>';
  }

  /* Grouped horizontal bar chart */
  function gbars(groups, series, o) {
    o = o || {};
    var W = o.w || 920, labelW = o.labelW || 230, thick = Math.min(o.thick || 18, 24), gap = 4, pad = 14, top = 28, bottom = 30;
    var inner = series.length * thick + (series.length - 1) * gap, rowH = inner + pad * 2;
    var H = top + groups.length * rowH + bottom, x0 = labelW, x1 = W - (o.padR || 86);
    var unit = o.unit != null ? o.unit : '%';
    var dec = o.dec != null ? o.dec : 2;
    var flatVals = [];
    groups.forEach(function (g) { (g.vals || []).forEach(function (v) { flatVals.push(+v || 0); }); });
    var max = o.max || niceMax(Math.max.apply(null, flatVals.concat([1])) * 1.1);
    var sx = function (v) { return x0 + (x1 - x0) * Math.min(Math.max(0, v), max) / max; };
    var s = svgOpen(W, H, o.label || 'grouped horizontal bar chart');
    ticksLin(max, o.ticks || 4).forEach(function (t) {
      var x = sx(t);
      s += '<line class="grid" x1="' + x + '" x2="' + x + '" y1="' + top + '" y2="' + (H - bottom) + '"/>';
      s += '<text class="tick" x="' + x + '" y="' + (H - 10) + '" text-anchor="middle">' + sig(t, 3) + esc(unit) + '</text>';
    });
    s += '<line class="axis" x1="' + x0 + '" x2="' + x0 + '" y1="' + top + '" y2="' + (H - bottom) + '"/>';
    groups.forEach(function (g, i) {
      var y0 = top + i * rowH + pad, cy = y0 + inner / 2;
      s += '<text class="lbl" x="' + (x0 - 12) + '" y="' + (cy - 3) + '" text-anchor="end">' + esc(g.label) + '</text>';
      if (g.sub) s += '<text class="lbl2" x="' + (x0 - 12) + '" y="' + (cy + 14) + '" text-anchor="end">' + esc(g.sub) + '</text>';
      series.forEach(function (se, k) {
        var y = y0 + k * (thick + gap), v = g.vals[k], sn = se.n || (k + 1);
        s += '<path class="s' + sn + '" d="' + barPath(x0, y, sx(v), thick) + '" data-t="' + tip([g.label + (g.sub ? ' - ' + g.sub : ''), se.name + ': ' + fx(v, dec) + unit, g.note || '']) + '"/>';
        s += '<text class="lbl" x="' + (sx(v) + 8) + '" y="' + (y + thick / 2 + 5) + '">' + fx(v, dec) + esc(unit) + '</text>';
      });
    });
    (o.refs || []).forEach(function (rf) {
      var x = sx(rf.v);
      s += '<line class="ref" x1="' + x + '" x2="' + x + '" y1="' + (top - 6) + '" y2="' + (H - bottom) + '"/>';
      s += '<text class="lbl2" x="' + (x + 6) + '" y="' + (top - 10) + '"' + (rf.anchor ? ' text-anchor="' + esc(rf.anchor) + '"' : '') + '>' + esc(rf.label) + '</text>';
    });
    var leg = o.hideLegend ? '' : ('<div class="vlegend">' +
      series.map(function (se, k) { return '<span class="key"><span class="sw' + (se.n || (k + 1)) + '"></span>' + esc(se.name) + '</span>'; }).join('') +
      (o.refs || []).map(function (rf) { return '<span class="key"><span class="swr"></span>' + esc(rf.label) + '</span>'; }).join('') +
      '</div>');
    return (leg ? '<div class="vstack" style="gap:8px">' + leg + '<div class="viz">' + s + '</svg></div></div>' : '<div class="viz">' + s + '</svg></div>');
  }

  /* Stacked distribution bar */
  function tierBar(spec) {
    var segs = spec.segments || [];
    var total = segs.reduce(function (a, k) { return a + (+k.count || 0); }, 0) || 1;
    var W = spec.w || 1744, H = 60, x0 = spec.labelW || 320, x1 = W - 2, by = 14, bh = 34;
    var styles = {
      good: 'fill:var(--viz-good);stroke:var(--viz-good)',
      primary: 'fill:color-mix(in srgb,var(--viz-1) 22%,var(--surface));stroke:var(--viz-1)',
      accent: 'fill:color-mix(in srgb,var(--viz-2) 22%,var(--surface));stroke:var(--viz-2)',
      dashed: 'fill:var(--surface-2);stroke:var(--text-3);stroke-dasharray:6 4'
    };
    var zero = segs.filter(function (k) { return !(+k.count); }).map(function (k) { return k.label + ' 0'; });
    var s = svgOpen(W, H, spec.title || (total + '-point distribution'));
    s += '<text class="ttl" x="0" y="' + (zero.length ? 26 : 36) + '">' + esc(spec.title || (total + '-point distribution')) + '</text>';
    if (zero.length) s += '<text class="lbl2" x="0" y="48">' + esc(zero.join(' / ')) + '</text>';
    var x = x0;
    segs.forEach(function (k) {
      var n = +k.count || 0;
      if (!n) return;
      var w = (x1 - x0) * n / total;
      var st = styles[k.tone || 'primary'] || styles.primary;
      s += '<rect x="' + x.toFixed(1) + '" y="' + by + '" width="' + w.toFixed(1) + '" height="' + bh + '" style="' + st + ';stroke-width:1.5" data-t="' + tip([k.label, n + ' / ' + total, k.note || '']) + '"/>';
      var lab = k.label + ': ' + n;
      if (w > lab.length * 8.6 + 24) s += '<text class="lbl" x="' + (x + 14).toFixed(1) + '" y="' + (by + bh / 2 + 5) + '">' + esc(lab) + '</text>';
      x += w;
    });
    return '<div class="viz">' + s + '</svg></div>';
  }

  /* Log-log or linear scatter with y = x reference */
  function scatterXY(pts, o) {
    o = o || {};
    var W = o.w || 480, H = o.h || 380, L = 58, Rp = 26, T = 30, B = 46;
    var lo = o.lo, hi = o.hi, isLog = o.log !== false;
    var lx = function (v) {
      return isLog
        ? L + (W - L - Rp) * (Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo))
        : L + (W - L - Rp) * (v - lo) / (hi - lo);
    };
    var ly = function (v) {
      return isLog
        ? H - B - (H - B - T) * (Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo))
        : H - B - (H - B - T) * (v - lo) / (hi - lo);
    };
    var s = svgOpen(W, H, o.label || o.title || 'scatter plot');
    if (o.title) s += '<text class="ttl" x="' + L + '" y="18">' + esc(o.title) + '</text>';
    var ticks = isLog ? logTicks(lo, hi) : ticksLin(hi, 4).filter(function (t) { return t >= lo; });
    ticks.forEach(function (t) {
      s += '<line class="grid" x1="' + lx(t) + '" x2="' + lx(t) + '" y1="' + T + '" y2="' + (H - B) + '"/><text class="tick" x="' + lx(t) + '" y="' + (H - B + 18) + '" text-anchor="middle">' + compact(t) + '</text>';
      s += '<line class="grid" x1="' + L + '" x2="' + (W - Rp) + '" y1="' + ly(t) + '" y2="' + ly(t) + '"/><text class="tick" x="' + (L - 8) + '" y="' + (ly(t) + 4) + '" text-anchor="end">' + compact(t) + '</text>';
    });
    if (o.diagonal !== false) {
      s += '<line class="ref" x1="' + lx(lo) + '" y1="' + ly(lo) + '" x2="' + lx(hi) + '" y2="' + ly(hi) + '"/>';
      var ang = Math.atan2(ly(hi) - ly(lo), lx(hi) - lx(lo)) * 180 / Math.PI;
      var ex = lx(lo) + 0.3 * (lx(hi) - lx(lo)), ey = ly(lo) + 0.3 * (ly(hi) - ly(lo));
      s += '<text class="lbl2" text-anchor="middle" y="22" transform="translate(' + ex.toFixed(1) + ' ' + ey.toFixed(1) + ') rotate(' + ang.toFixed(1) + ')">' + esc(o.diagLabel || 'y = x (parity)') + '</text>';
    }
    if (o.xl) s += '<text class="lbl2" x="' + ((L + W - Rp) / 2) + '" y="' + (H - 6) + '" text-anchor="middle">' + esc(o.xl) + '</text>';
    if (o.yl) s += '<text class="lbl2" transform="translate(14 ' + ((T + H - B) / 2) + ') rotate(-90)" text-anchor="middle">' + esc(o.yl) + '</text>';
    pts.forEach(function (p) {
      var cls = p.cls || ('s' + (p.series || 1));
      s += '<circle class="' + esc(cls) + ' ring" cx="' + lx(p.x) + '" cy="' + ly(p.y) + '" r="' + (p.r || 5.5) + '" data-t="' + tip(p.t || [p.label || '', 'x ' + compact(p.x) + ' / y ' + compact(p.y)]) + '"/>';
    });
    return '<div class="viz">' + s + '</svg></div>';
  }

  /* Multi-series categorical line chart */
  function linesPanel(series, cats, o) {
    o = o || {};
    var W = o.w || 680, H = o.h || 260, L = 54, Rp = 104, T = 30, B = 40;
    var ymin = o.ymin != null ? o.ymin : 0, ymax = o.ymax != null ? o.ymax : 100, step = o.step || ((ymax - ymin) / 4);
    var unit = o.unit != null ? o.unit : '%';
    var sx = function (i) { return L + (W - L - Rp) * i / Math.max(1, cats.length - 1); };
    var sy = function (v) { return T + (H - T - B) * (ymax - v) / Math.max(1e-9, ymax - ymin); };
    var s = svgOpen(W, H, o.label || o.title || 'line chart');
    if (o.title) s += '<text class="ttl" x="' + L + '" y="18">' + esc(o.title) + '</text>';
    for (var t = ymin; t <= ymax + 1e-9; t += step) {
      s += '<line class="grid" x1="' + L + '" x2="' + (W - Rp) + '" y1="' + sy(t) + '" y2="' + sy(t) + '"/><text class="tick" x="' + (L - 8) + '" y="' + (sy(t) + 4) + '" text-anchor="end">' + sig(t, 3) + esc(unit) + '</text>';
    }
    if (o.refY != null && o.refY >= ymin && o.refY <= ymax) {
      s += '<line class="ref" x1="' + L + '" x2="' + (W - Rp) + '" y1="' + sy(o.refY) + '" y2="' + sy(o.refY) + '"/>';
      if (o.refLabel) s += '<text class="lbl2" x="' + (W - Rp + 6) + '" y="' + (sy(o.refY) + 4) + '">' + esc(o.refLabel) + '</text>';
    }
    cats.forEach(function (c, i) { s += '<text class="tick" x="' + sx(i) + '" y="' + (H - B + 18) + '" text-anchor="middle">' + esc(c) + '</text>'; });
    if (o.xl) s += '<text class="lbl2" x="' + ((L + W - Rp) / 2) + '" y="' + (H - 4) + '" text-anchor="middle">' + esc(o.xl) + '</text>';
    series.forEach(function (se, k) {
      var sn = se.n || (k + 1);
      var d = se.vals.map(function (v, i) { return (i ? 'L' : 'M') + sx(i) + ',' + sy(v); }).join('');
      s += '<path class="l' + sn + '" d="' + d + '" style="stroke:var(--viz-' + sn + ')"/>';
      se.vals.forEach(function (v, i) {
        s += '<circle class="s' + sn + ' ring" cx="' + sx(i) + '" cy="' + sy(v) + '" r="5" data-t="' + tip([se.name, cats[i], fx(v, 1) + unit]) + '"/>';
      });
      var lv = se.vals[se.vals.length - 1];
      s += '<text class="lbl2" x="' + (sx(cats.length - 1) + 10) + '" y="' + (sy(lv) + 4 + (se.dy || 0)) + '">' + esc(se.short || se.name) + '</text>';
    });
    return '<div class="viz">' + s + '</svg></div>';
  }

  /* Compact tabular view */
  function renderTable(spec) {
    var cols = spec.columns || [];
    var rows = spec.rows || [];
    var sizeCls = spec.size ? (' ' + spec.size) : ' sm';
    var alignCls = function (a) { return a === 'r' ? 'r' : (a === 'c' ? 'c' : ''); };
    var html = '<table class="tb' + sizeCls + '"><thead><tr>' +
      cols.map(function (c) {
        var ac = alignCls(c.align);
        return '<th' + (ac ? ' class="' + ac + '"' : '') + '>' + esc(c.label) + '</th>';
      }).join('') + '</tr></thead><tbody>';
    rows.forEach(function (r) {
      var cells = Array.isArray(r) ? r : (r.cells || []);
      var trCls = (!Array.isArray(r) && r.tone) ? (' class="' + esc(r.tone) + '"') : '';
      html += '<tr' + trCls + '>' + cells.map(function (cell, ci) {
        var col = cols[ci] || {};
        var ac = alignCls(col.align);
        if (cell && typeof cell === 'object' && cell.badge) {
          return '<td' + (ac ? ' class="' + ac + '"' : '') + '>' + chip(cell.badge, cell.tooltip || '', cell.tone || 'impl') + '</td>';
        }
        var txt = (cell && typeof cell === 'object') ? cell.text : cell;
        var strong = (!Array.isArray(r) && r.bold_first && ci === 0) || col.bold;
        return '<td' + (ac ? ' class="' + ac + '"' : '') + '>' + (strong ? '<strong>' + esc(txt) + '</strong>' : esc(txt)) + '</td>';
      }).join('') + '</tr>';
    });
    return html + '</tbody></table>';
  }

  /* KPI tile grid */
  function renderKpis(spec) {
    var items = spec.items || [];
    var compactCls = spec.compact !== false ? ' compact' : '';
    var smCls = spec.small ? ' sm' : '';
    return items.map(function (t) {
      return '<div class="c kpi' + compactCls + smCls + '"' + (t.tooltip ? ' title="' + esc(t.tooltip) + '"' : '') + '>' +
        '<span class="kl">' + esc(t.label) + '</span>' +
        '<span class="kv">' + esc(t.value) + (t.unit ? '<small>' + esc(t.unit) + '</small>' : '') + '</span>' +
        (t.sub ? '<span class="ks">' + esc(t.sub) + '</span>' : '') +
        (t.badge ? '<span class="bd ' + esc(t.badge_tone || 'plain mono') + ' kn">' + esc(t.badge) + '</span>' : '') +
        '</div>';
    }).join('');
  }

  /* Tooltip layer (one per .viz) */
  function bindTips(root) {
    qsa(root, '.viz').forEach(function (v) {
      if (v.__tip) return;
      var tipEl = document.createElement('div');
      tipEl.className = 'viz-tip';
      tipEl.setAttribute('aria-hidden', 'true');
      v.appendChild(tipEl);
      v.__tip = tipEl;
      v.addEventListener('mousemove', function (e) {
        var t = e.target.closest && e.target.closest('[data-t]');
        if (!t || !v.contains(t)) { tipEl.classList.remove('on'); return; }
        var parts = t.getAttribute('data-t').split('|');
        tipEl.innerHTML = '<b>' + esc(parts[0]) + '</b>' + parts.slice(1).map(function (p) { return '<div class="tr"><span>' + esc(p) + '</span></div>'; }).join('');
        var rect = v.getBoundingClientRect();
        var scale = rect.width / (v.offsetWidth || rect.width) || 1;
        var x = (e.clientX - rect.left) / scale, y = (e.clientY - rect.top) / scale;
        var tw = tipEl.offsetWidth, th = tipEl.offsetHeight, vw = v.offsetWidth, vh = v.offsetHeight;
        var left = x + 14, topY = y + 14;
        if (left + tw > vw) left = Math.max(0, x - tw - 14);
        if (topY + th > vh) topY = Math.max(0, y - th - 14);
        tipEl.style.left = left + 'px'; tipEl.style.top = topY + 'px';
        tipEl.classList.add('on');
      });
      v.addEventListener('mouseleave', function () { tipEl.classList.remove('on'); });
    });
  }

  /* Multi-view small-multiple Log-Log Pareto explorer */
  function mountPareto(slotName, spec) {
    var roots = slots(slotName);
    if (!roots.length || !spec || !spec.candidates || !spec.points) return;
    var cands = spec.candidates;
    var pts = spec.points;
    var xUnit = spec.x_unit || 'ops/s';
    var yUnit = spec.y_unit || 'eff';
    if (spec.grade_slot) fill(spec.grade_slot, chip(spec.grade_badge || 'Evaluation Grid', spec.grade_tooltip || '', 'hyp'));
    if (spec.workload_slot && spec.workload_label) fill(spec.workload_slot, esc(spec.workload_label));
    if (spec.counts_slot && spec.counts_label) fill(spec.counts_slot, esc(spec.counts_label));
    if (spec.prov_slot && spec.provenance_label) fill(spec.prov_slot, esc(spec.provenance_label));
    if (spec.limits_slot && spec.limits) {
      fill(spec.limits_slot, '<ul class="ul">' + spec.limits.map(function (l) {
        var shortTxt = typeof l === 'string' ? l : l.short;
        var fullTxt = typeof l === 'string' ? '' : (l.full || '');
        return '<li' + (fullTxt ? ' title="' + esc(fullTxt) + '"' : '') + '>' + esc(shortTxt) + '</li>';
      }).join('') + '</ul>');
    }

    function computeStats(view) {
      var byCand = cands.map(function () { return []; });
      var all = [];
      pts.forEach(function (p, idx) {
        var vx = p.views && p.views[view] ? p.views[view][0] : p.x;
        var vy = p.views && p.views[view] ? p.views[view][1] : p.y;
        if (!(vx > 0 && vy > 0)) return;
        var item = { idx: idx, cand: p.cand, x: vx, y: vy, meta: p.meta || [] };
        if (byCand[p.cand]) byCand[p.cand].push(item);
        all.push(item);
      });
      function frontierOf(list) {
        var sorted = list.slice().sort(function (a, b) { return b.x - a.x || b.y - a.y; });
        var front = [], maxY = -Infinity;
        sorted.forEach(function (pt) {
          if (pt.y > maxY) { front.push(pt); maxY = pt.y; }
        });
        return front.sort(function (a, b) { return a.x - b.x; });
      }
      var globalF = frontierOf(all);
      var candStats = cands.map(function (c, ci) {
        var list = byCand[ci];
        var front = frontierOf(list);
        var bestY = list.slice().sort(function (a, b) { return b.y - a.y; })[0] || null;
        var maxX = list.slice().sort(function (a, b) { return b.x - a.x; })[0] || null;
        return { cand: c, idx: ci, list: list, frontier: front, best: bestY, maxX: maxX };
      });
      var xs = all.map(function (p) { return Math.log10(p.x); });
      var ys = all.map(function (p) { return Math.log10(p.y); });
      var dom = {
        x0: Math.floor(Math.min.apply(null, xs) * 4) / 4,
        x1: Math.ceil(Math.max.apply(null, xs) * 4) / 4,
        y0: Math.floor(Math.min.apply(null, ys) * 4) / 4,
        y1: Math.ceil(Math.max.apply(null, ys) * 4) / 4
      };
      return { all: all, globalF: globalF, candStats: candStats, dom: dom };
    }

    function drawPanel(cs, st, view, W, H) {
      var L = 54, Rp = 26, T = 46, B = 34, dom = st.dom;
      var lx = function (v) { return L + (W - L - Rp) * (Math.log10(v) - dom.x0) / Math.max(1e-6, dom.x1 - dom.x0); };
      var ly = function (v) { return H - B - (H - B - T) * (Math.log10(v) - dom.y0) / Math.max(1e-6, dom.y1 - dom.y0); };
      var s = svgOpen(W, H, cs.cand.label + ' Pareto ' + view);
      s += '<text class="ttl" x="' + L + '" y="19">' + esc(cs.cand.label) + '</text>';
      var sub = (cs.cand.sub ? cs.cand.sub + ' / ' : '') + 'Valid ' + cs.list.length + (cs.best ? ' / Peak ' + p3(cs.best.y) + ' ' + yUnit : '');
      s += '<text class="lbl2" x="' + L + '" y="37">' + esc(sub) + '</text>';
      logTickSet(Math.pow(10, dom.x0), Math.pow(10, dom.x1)).forEach(function (t) {
        s += '<line class="grid" x1="' + lx(t) + '" x2="' + lx(t) + '" y1="' + T + '" y2="' + (H - B) + '"/><text class="tick" x="' + lx(t) + '" y="' + (H - B + 16) + '" text-anchor="middle">' + compact(t) + '</text>';
      });
      logTickSet(Math.pow(10, dom.y0), Math.pow(10, dom.y1)).forEach(function (t) {
        s += '<line class="grid" x1="' + L + '" x2="' + (W - Rp) + '" y1="' + ly(t) + '" y2="' + ly(t) + '"/><text class="tick" x="' + (L - 6) + '" y="' + (ly(t) + 4) + '" text-anchor="end">' + compact(t) + '</text>';
      });
      st.all.forEach(function (p) { if (p.cand !== cs.idx) s += '<circle class="ctx" cx="' + lx(p.x) + '" cy="' + ly(p.y) + '" r="2.4"/>'; });
      if (st.globalF.length > 1) {
        s += '<path class="ref" d="' + st.globalF.map(function (p, i) { return (i ? 'L' : 'M') + lx(p.x) + ',' + ly(p.y); }).join('') + '"/>';
      }
      if (cs.frontier.length > 1) {
        s += '<path class="l1" d="' + cs.frontier.map(function (p, i) { return (i ? 'L' : 'M') + lx(p.x) + ',' + ly(p.y); }).join('') + '"/>';
      }
      cs.list.forEach(function (p) {
        var lines = [cs.cand.label + ' #' + p.idx].concat(p.meta || []).concat([xUnit + ' ' + compact(p.x) + ' / ' + yUnit + ' ' + p3(p.y)]);
        s += '<circle class="s1 ring" cx="' + lx(p.x) + '" cy="' + ly(p.y) + '" r="4.8" data-t="' + tip(lines) + '"/>';
      });
      if (cs.best) {
        s += '<circle class="best" cx="' + lx(cs.best.x) + '" cy="' + ly(cs.best.y) + '" r="8.5"/>';
      }
      return '<div class="viz">' + s + '</svg></div>';
    }

    roots.forEach(function (root) {
      var cols = spec.cols || (cands.length <= 4 ? 2 : 3);
      var plot = root.querySelector('.pv-plot');
      if (plot) plot.style.setProperty('--pv-cols', String(cols));
      var panelW = cols === 2 ? 540 : 372;
      var panelH = cols === 2 ? 276 : 290;

      function renderView(view) {
        var st = computeStats(view);
        var ordered = st.candStats.slice().sort(function (a, b) { return ((b.best && b.best.y) || 0) - ((a.best && a.best.y) || 0); });
        if (plot) plot.innerHTML = ordered.map(function (cs) { return drawPanel(cs, st, view, panelW, panelH); }).join('');
        var tb = root.querySelector('.pv-table');
        if (tb) {
          tb.innerHTML = '<table class="tb sm"><thead><tr><th>Candidate (' + esc((spec.view_labels && spec.view_labels[view]) || view) + ')</th><th class="r">Peak<br>' + esc(yUnit) + '</th><th class="r">At<br>' + esc(xUnit) + '</th><th class="r">Max<br>' + esc(xUnit) + '</th><th class="r">Frontier</th></tr></thead><tbody>' +
            ordered.map(function (cs, ri) {
              var b = cs.best, mx = cs.maxX;
              return '<tr' + (ri === 0 ? ' class="primary"' : '') + '><td>' + esc(cs.cand.label) + '</td><td class="r">' + (b ? p3(b.y) : '-') + '</td><td class="r">' + (b ? compact(b.x) : '-') + '</td><td class="r">' + (mx ? compact(mx.x) : '-') + '</td><td class="r">' + cs.frontier.length + '</td></tr>';
            }).join('') + '</tbody></table>';
        }
        var ratioEl = root.querySelector('.pv-ratio');
        if (ratioEl && ordered.length >= 2 && ordered[0].best && ordered[ordered.length - 1].best) {
          var hi = ordered[0], lo = ordered[ordered.length - 1];
          var ratioVal = hi.best.y / Math.max(1e-9, lo.best.y);
          var vLab = (spec.view_labels && spec.view_labels[view]) || view;
          ratioEl.innerHTML = esc(hi.cand.short || hi.cand.label) + ' / ' + esc(lo.cand.short || lo.cand.label) + ' Peak ' + esc(yUnit) + ' (' + esc(vLab) + '): <strong>' + sig(ratioVal, 3) + 'x</strong>';
        }
        qsa(root, 'button[data-pview]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-pview') === view)); });
        root.setAttribute('data-view', view);
        bindTips(root);
      }

      qsa(root, 'button[data-pview]').forEach(function (b) {
        b.addEventListener('click', function (e) {
          renderView(b.getAttribute('data-pview'));
          if (e && e.detail > 0 && b.blur) b.blur();
        });
      });
      var initView = root.getAttribute('data-initial') || (spec.views && spec.views[0]) || 'combined';
      renderView(initView);
    });
  }

  /* Dispatch declarative slot definitions */
  function renderSpec(spec) {
    if (!spec) return '';
    if (typeof spec === 'string') return spec;
    if (spec.kind === 'kpis') return renderKpis(spec);
    if (spec.kind === 'chips') return chips((spec.items || []).map(function (it) { return typeof it === 'string' ? chip(it) : chip(it.text, it.tooltip, it.tone); }));
    if (spec.kind === 'hbars') return hbars(spec.rows || [], spec.options || spec);
    if (spec.kind === 'gbars') return gbars(spec.groups || [], spec.series || [], spec.options || spec);
    if (spec.kind === 'tiers') return tierBar(spec);
    if (spec.kind === 'scatter') return scatterXY(spec.points || [], spec.options || spec);
    if (spec.kind === 'lines') return linesPanel(spec.series || [], spec.categories || [], spec.options || spec);
    if (spec.kind === 'table') return renderTable(spec);
    if (spec.kind === 'combo') {
      var layout = spec.layout || 'cols r-7-5';
      return '<div class="' + esc(layout) + '" style="align-items:start">' +
        (spec.children || []).map(function (ch) { return renderSpec(ch); }).join('') +
        '</div>';
    }
    if (spec.kind === 'vstack') {
      return '<div class="vstack" style="gap:' + (spec.gap || 10) + 'px">' +
        (spec.children || []).map(function (ch) { return renderSpec(ch); }).join('') +
        '</div>';
    }
    if (spec.kind === 'hstack') {
      return '<div class="hstack" style="gap:6px 8px">' +
        (spec.children || []).map(function (ch) { return renderSpec(ch); }).join('') +
        '</div>';
    }
    return '';
  }

  /* Top-level status & provenance badges */
  if (R.status) {
    var stCls = R.status === 'final' || R.status === 'campaign_final' ? 'fin' : (/part/.test(R.status) ? 'part' : 'prev');
    var stLbl = (R.status_labels && R.status_labels[R.status]) || R.status;
    fill('status', '<span class="bd ' + stCls + '" data-status="' + esc(R.status) + '">' + esc(stLbl) + '</span>' +
      (R.generated_at ? '<span class="bd plain mono">' + esc(R.generated_at) + '</span>' : ''));
  }
  if (R.baseline_note || R.provenance) {
    var pv = R.provenance || [];
    fill('baseline-note', chips([
      R.baseline_label ? chip(R.baseline_label, R.baseline_note || '', R.status === 'final' || R.status === 'campaign_final' ? 'fin' : 'prev') : '',
      pv[0] ? chip(pv[0].label || (pv[0].what + (pv[0].commit ? ' @' + pv[0].commit : '')), pv[0].detail || R.baseline_note || '') : '',
      pv[1] ? chip(pv[1].label || pv[1].section || '', pv[1].detail || R.baseline_note || '') : ''
    ]));
  }

  /* Render all declarative R.slots */
  var renderedCount = 0;
  var slotMap = R.slots || {};
  Object.keys(slotMap).forEach(function (key) {
    var spec = slotMap[key];
    if (spec && spec.kind === 'pareto') {
      mountPareto(key, spec);
      renderedCount++;
    } else {
      fill(key, renderSpec(spec));
      renderedCount++;
    }
  });

  bindTips(deck);
  window.DECK_RESULTS_RENDERED = { ok: true, slots: renderedCount };
})();
