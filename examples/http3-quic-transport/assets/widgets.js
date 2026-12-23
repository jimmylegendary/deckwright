/* deckwright — interactive widgets (runs synchronously BEFORE runtime.js so the
 * overview (O) thumbnails clone fully rendered slides). No element IDs inside slides:
 * everything is scoped by [data-widget] and queried relative to its root. */
(function () {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    if (typeof process !== 'undefined' && process.argv && process.argv.indexOf('--help') >= 0) {
      console.log('deckwright widgets.js (browser runtime asset)');
    }
    return;
  }

  var deck = document.querySelector('.deck');
  if (!deck) return;

  function qsa(root, sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }
  function settle(e) { if (e && e.detail > 0 && e.currentTarget && e.currentTarget.blur) e.currentTarget.blur(); }

  deck.addEventListener('keydown', function (e) {
    var k = e.key;
    if (k !== 'Enter' && k !== ' ' && k !== 'Backspace') return;
    var t = e.target;
    if (t && t.closest && t.closest('[data-widget]') && t !== document.body) {
      e.stopPropagation();
      if (t.matches && t.matches('[data-kbd-click]') && (k === 'Enter' || k === ' ')) {
        e.preventDefault();
        if (typeof t.click === 'function') t.click();
        else t.dispatchEvent(new MouseEvent('click', { bubbles: true }));
      }
    }
  });

  /* 7-step ordinal grades (English + Unicode-escaped Korean aliases) */
  var M = window.DECK_MATRIX || { tools: [], classes: [], lenses: {}, scale: [] };
  var GMAP = {
    'N/A': 0, 'Impossible': 0, 'None': 0, '\ubd88\uac00': 0, '\ucd5c\ud558\u00b7\ubd88\uac00': 0,
    'Lowest': 1, 'Very Low': 1, '\ucd5c\ud558': 1, '\ucd5c\ud558~\ud558': 1,
    'Low': 2, '\ud558': 2,
    'Low-Mid': 3, '\ud558~\uc911': 3,
    'Mid': 4, 'Medium': 4, '\uc911': 4,
    'Mid-High': 5, '\uc911~\uc0c1': 5,
    'High': 6, '\uc0c1': 6,
    'Highest': 7, 'Best': 7, '\uc0c1+': 7, '\uc0c1~\ucd5c\uc0c1': 7, '\ucd5c\uc0c1': 7
  };
  function chip(g, q) {
    var lvl = GMAP.hasOwnProperty(g) ? GMAP[g] : 4;
    return '<span class="gr" data-g="' + lvl + '">' + esc(g) + (q ? ' <span class="gq">' + esc(q) + '</span>' : '') + '</span>';
  }
  function gradeHTML(v) {
    if (v == null) return '<span class="gr na">&mdash;</span>';
    if (typeof v === 'string') return chip(v);
    if (Array.isArray(v)) return '<span class="grs">' + v.map(function (s) { return chip(s[0], s[1]); }).join('<span class="sep">/</span>') + '</span>';
    if (v.goal !== undefined) return '<span class="gr goal" title="Target: ' + esc(v.goal || '') + '">' + esc(v.goal_label ? (v.goal_label + (v.goal ? ' ' + v.goal : '')) : (v.goal || 'Target')) + '</span>';
    if (v.na) return '<span class="gr na">' + esc(v.na) + '</span>';
    if (v.segs) return '<span class="grs">' + v.segs.map(function (s) { return chip(s[0], s[1]); }).join('<span class="sep">' + esc(v.sep || '/') + '</span>') + '</span>';
    return '';
  }
  function gradeText(v) {
    if (v == null) return '-';
    if (typeof v === 'string') return v;
    if (Array.isArray(v)) return v.map(function (s) { return s[0] + (s[1] ? '(' + s[1] + ')' : ''); }).join(' / ');
    if (v.goal !== undefined) return (v.goal_label || 'Target') + (v.goal ? ' ' + v.goal : '');
    if (v.na) return v.na;
    if (v.segs) return v.segs.map(function (s) { return s[0] + (s[1] ? '(' + s[1] + ')' : ''); }).join(' ' + (v.sep || '/') + ' ');
    return '';
  }

  /* Multi-Lens comparison matrix */
  qsa(deck, '[data-widget="matrix"]').forEach(function (root) {
    var lensKeys = Object.keys(M.lenses || {});
    var defaultTool = root.getAttribute('data-initial-tool') ||
      ((M.tools.filter(function (t) { return t.primary; })[0] || M.tools[0] || {}).id) || '';
    var defaultLens = root.getAttribute('data-initial-lens') || lensKeys[0] || 't1';
    var state = { lens: defaultLens, view: root.getAttribute('data-initial-view') || 'core', sel: defaultTool };
    var scroller = root.querySelector('.mx-scroll');
    var insp = root.querySelector('.insp');
    if (!scroller || !lensKeys.length) return;
    var clsById = {};
    (M.classes || []).forEach(function (c) { clsById[c.id] = c; });

    function visible() { return (M.tools || []).filter(function (t) { return state.view === 'full' || t.core; }); }

    function colgroup(L) {
      var full = state.view === 'full';
      var custom = full ? L.col_widths_full : L.col_widths_core;
      if (custom && custom.length) {
        return '<colgroup>' + custom.map(function (x) { return x ? '<col style="width:' + x + 'px">' : '<col>'; }).join('') + '</colgroup>';
      }
      var nGrades = (L.grades || []).length;
      var gw = nGrades >= 5 ? (full ? 80 : 86) : (full ? 155 : 170);
      var cols = [142, full ? 144 : 164, 0];
      for (var i = 0; i < nGrades; i++) cols.push(gw);
      return '<colgroup>' + cols.map(function (x) { return x ? '<col style="width:' + x + 'px">' : '<col>'; }).join('') + '</colgroup>';
    }

    function render() {
      var L = M.lenses[state.lens] || M.lenses[lensKeys[0]];
      if (!L) return;
      var rows = visible();
      var hdrClass = M.col_class_label || 'Category';
      var hdrTool = M.col_tool_label || 'System';
      var hdrSub = M.col_tool_sub !== undefined ? M.col_tool_sub : 'Baseline';
      var html = '<table class="mx ' + state.view + '" data-lens="' + state.lens + '">' + colgroup(L) + '<thead><tr>' +
        '<th scope="col">' + esc(hdrClass) + '</th><th scope="col">' + esc(hdrTool) + (hdrSub ? ' <span class="gq">' + esc(hdrSub) + '</span>' : '') + '</th><th scope="col">' + esc(L.text) + '</th>' +
        (L.grades || []).map(function (g) { return '<th scope="col">' + esc(g[1]) + (g[2] ? '<br><span class="gq">' + esc(g[2]) + '</span>' : '') + '</th>'; }).join('') +
        '</tr></thead><tbody>';
      var counts = {};
      rows.forEach(function (t) { counts[t.cls] = (counts[t.cls] || 0) + 1; });
      var seen = {};
      rows.forEach(function (t) {
        var d = t[state.lens] || {};
        var cl = ['row'];
        if (t.primary) cl.push('primary');
        if (t.goal) cl.push('goal');
        if (t.id === state.sel) cl.push('sel');
        html += '<tr class="' + cl.join(' ') + '" data-tool="' + esc(t.id) + '" tabindex="0" aria-selected="' + (t.id === state.sel) + '">';
        if (!seen[t.cls]) {
          seen[t.cls] = 1;
          var c = clsById[t.cls] || { name: t.cls };
          html += '<td class="cls" rowspan="' + counts[t.cls] + '" data-cls="' + esc(t.cls) + '">' + esc(c.name) + (state.view === 'core' && c.sub ? '<span class="cls-sub">' + esc(c.sub) + '</span>' : '') + '</td>';
        }
        var whenShort = String(t.when || '').split(' \u00b7 ')[0];
        html += '<td class="tool">' + esc(t.name) + (whenShort ? '<span class="when">' + esc(whenShort) + (t.ref ? ' \u00b7 ref' : '') + '</span>' : '') + '</td>';
        html += '<td class="meth">' + (d.acc ? '<b>' + esc(d.m || '') + '</b><span class="acc">' + esc(d.acc) + '</span>' : esc(d.m || '')) + '</td>';
        (L.grades || []).forEach(function (g) { html += '<td class="g" data-col="' + esc(g[0]) + '">' + gradeHTML(d[g[0]]) + '</td>'; });
        html += '</tr>';
      });
      html += '</tbody></table>';
      scroller.innerHTML = html;
      scroller.scrollTop = 0;
      qsa(root, '[data-lens]').forEach(function (b) { if (b.tagName === 'BUTTON') b.setAttribute('aria-selected', String(b.getAttribute('data-lens') === state.lens)); });
      qsa(root, '[data-view]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === state.view)); });
      var foot = root.querySelector('.mx-foot');
      if (foot) foot.textContent = (L.foot ? L.foot + ' ' : '') + 'Showing ' + rows.length + ' rows.';
      root.setAttribute('data-state', state.lens + ':' + state.view + ':' + state.sel);
      renderInspector();
    }

    function gradeScore(v) {
      if (v == null) return { n: 0, kind: 'na' };
      if (typeof v === 'string') return { n: GMAP.hasOwnProperty(v) ? GMAP[v] : 4, kind: 'std' };
      if (Array.isArray(v)) return gradeScore(v[0] && v[0][0]);
      if (v.goal !== undefined) return { n: GMAP.hasOwnProperty(v.goal) ? GMAP[v.goal] : 7, kind: 'goal' };
      if (v.na) return { n: 0, kind: 'na' };
      if (v.segs) {
        var nums = v.segs.map(function (s) { return GMAP.hasOwnProperty(s[0]) ? GMAP[s[0]] : 4; });
        return { n: Math.max.apply(null, nums), lo: Math.min.apply(null, nums), kind: 'range' };
      }
      return { n: 0, kind: 'na' };
    }

    function inspectorBarsSVG(L, d) {
      var grades = L.grades || [];
      var W = 408, rowH = 26, H = grades.length * rowH + 8, Lx = 114, Bw = 180;
      var out = '<div class="insp-bars"><svg class="dg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Lens grade profile">';
      grades.forEach(function (g, idx) {
        var y = 4 + idx * rowH, sc = gradeScore(d[g[0]]), w = Math.round((sc.n / 7) * Bw);
        out += '<text class="t-s" x="0" y="' + (y + 16) + '">' + esc(g[1]) + '</text>';
        out += '<rect class="bar-track" x="' + Lx + '" y="' + (y + 4) + '" width="' + Bw + '" height="14" rx="3"/>';
        if (sc.kind === 'goal' && w > 0) {
          out += '<rect class="bx-dash" x="' + Lx + '" y="' + (y + 4) + '" width="' + w + '" height="14" rx="3"/>';
        } else if (w > 0) {
          var cls = sc.n >= 6 ? 'bar-1' : (sc.n >= 4 ? 'bar-3' : 'bar-2');
          out += '<rect class="' + cls + '" x="' + Lx + '" y="' + (y + 4) + '" width="' + w + '" height="14" rx="3"/>';
        }
        out += '<text class="t-s" x="' + (Lx + Bw + 8) + '" y="' + (y + 16) + '">' + esc(gradeText(d[g[0]]).slice(0, 14)) + '</text>';
      });
      return out + '</svg></div>';
    }

    function renderInspector() {
      var t = (M.tools || []).filter(function (x) { return x.id === state.sel; })[0];
      if (!t || !insp) return;
      var L = M.lenses[state.lens] || {}, d = t[state.lens] || {}, n = d.n || {};
      var sec = M.section_labels || {};
      var badges = '<span class="bd plain">' + esc((clsById[t.cls] || {}).name || t.cls || '') + '</span>';
      if (t.goal) badges += '<span class="bd design">' + esc(t.badge_goal || 'Design Target') + '</span>';
      if (t.primary) badges += '<span class="bd impl">' + esc(t.badge_impl || 'Implemented') + '</span>';
      if (t.ref) badges += '<span class="bd part">' + esc(t.badge_ref || 'Reference') + '</span>';
      if (!t.core) badges += '<span class="bd plain">Full View Only</span>';
      var noteLabels = M.note_labels || { w: 'Workload', k: 'Execution', s: 'Platform' };
      var notes = Object.keys(n).map(function (k) {
        return '<li><b>' + esc(noteLabels[k] || k) + '</b> \u00b7 ' + esc(n[k]) + '</li>';
      }).join('');
      var I = t.insp || {};
      insp.innerHTML =
        '<div class="insp-top"><h4 class="insp-name">' + esc(t.name) + '</h4><p class="insp-when">' + esc(t.when || '') + '</p><div class="insp-meta">' + badges + '</div></div>' +
        '<div class="insp-body">' +
        '<div class="insp-sec"><h5>' + esc(L.short || state.lens.toUpperCase()) + '</h5><p>' + esc(d.m || '') + (d.acc ? '<br><span class="fn">' + esc(d.acc) + '</span>' : '') + '</p>' +
        inspectorBarsSVG(L, d) + (notes ? '<ul class="ul dash" style="margin-top:6px">' + notes + '</ul>' : '') + '</div>' +
        (I.facts && I.facts.length ? '<div class="insp-sec"><h5>' + esc(sec.facts || 'Primary Evidence') + '</h5><ul class="ul">' + I.facts.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul></div>' : '') +
        (I.trade ? '<div class="insp-sec"><h5>' + esc(sec.trade || 'Trade-off') + '</h5><p>' + esc(I.trade) + '</p></div>' : '') +
        (I.caveat && I.caveat.length ? '<div class="insp-sec"><h5>' + esc(sec.caveat || 'Caveats & Limits') + '</h5><ul class="ul">' + I.caveat.map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul></div>' : '') +
        '<div class="insp-sec"><h5>' + esc(sec.src || 'Source') + '</h5><p class="fn">' + esc(I.src || t.when || '') + '</p></div>' +
        '</div>';
      insp.setAttribute('data-tool', t.id);
    }

    function select(id) {
      state.sel = id;
      qsa(scroller, 'tr.row').forEach(function (tr) {
        var on = tr.getAttribute('data-tool') === id;
        tr.classList.toggle('sel', on);
        tr.setAttribute('aria-selected', String(on));
      });
      root.setAttribute('data-state', state.lens + ':' + state.view + ':' + state.sel);
      renderInspector();
    }

    scroller.addEventListener('click', function (e) {
      var tr = e.target.closest && e.target.closest('tr.row');
      if (tr) { select(tr.getAttribute('data-tool')); if (e.detail > 0) tr.blur(); }
    });
    scroller.addEventListener('keydown', function (e) {
      var tr = e.target.closest && e.target.closest('tr.row');
      if (tr && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); select(tr.getAttribute('data-tool')); }
    });
    qsa(root, 'button[data-lens]').forEach(function (b) {
      b.addEventListener('click', function (e) { state.lens = b.getAttribute('data-lens'); render(); settle(e); });
    });
    qsa(root, 'button[data-view]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        state.view = b.getAttribute('data-view');
        var t = (M.tools || []).filter(function (x) { return x.id === state.sel; })[0];
        if (state.view === 'core' && t && !t.core) state.sel = defaultTool;
        render(); settle(e);
      });
    });
    render();
  });

  /* Generic selector: [data-key] triggers <-> [data-panel] panels */
  qsa(deck, '[data-widget="select"]').forEach(function (root) {
    var triggers = qsa(root, '[data-key]');
    var panels = qsa(root, '[data-panel]');
    function pick(key, fire) {
      triggers.forEach(function (t) {
        var on = t.getAttribute('data-key') === key;
        t.classList.toggle('on', on);
        if (t.getAttribute('role') === 'tab') t.setAttribute('aria-selected', String(on));
        else if (t.tagName === 'BUTTON') t.setAttribute('aria-pressed', String(on));
        else t.setAttribute('aria-current', on ? 'true' : 'false');
      });
      panels.forEach(function (p) {
        var on = p.getAttribute('data-panel') === key;
        p.classList.toggle('on', on);
        if (on) p.removeAttribute('hidden'); else p.setAttribute('hidden', '');
      });
      root.setAttribute('data-current', key);
      if (fire) root.dispatchEvent(new CustomEvent('deck:select', { detail: { key: key }, bubbles: true }));
    }
    triggers.forEach(function (t) {
      t.addEventListener('click', function (e) { pick(t.getAttribute('data-key'), true); settle(e); });
      if (t.tagName !== 'BUTTON') {
        t.setAttribute('data-kbd-click', '');
        if (!t.hasAttribute('tabindex')) t.setAttribute('tabindex', '0');
      }
    });
    var init = root.getAttribute('data-initial') || (triggers[0] && triggers[0].getAttribute('data-key'));
    if (init) pick(init, false);
  });

  /* Counterfactual switches: button.sw[data-cf] <-> [data-variant] */
  qsa(deck, '[data-widget="cf"]').forEach(function (root) {
    var sws = qsa(root, 'button.sw[data-cf]');
    var variants = qsa(root, '[data-variant]');
    function show(off) {
      sws.forEach(function (s) {
        var isOff = s.getAttribute('data-cf') === off;
        s.setAttribute('aria-checked', String(!isOff));
        var st = s.querySelector('.swst');
        if (st) st.textContent = isOff ? 'OFF' : 'ON';
      });
      variants.forEach(function (v) {
        var on = v.getAttribute('data-variant') === (off || 'all');
        v.classList.toggle('on', on);
        if (on) v.removeAttribute('hidden'); else v.setAttribute('hidden', '');
      });
      root.setAttribute('data-off', off || 'none');
    }
    sws.forEach(function (s) {
      s.addEventListener('click', function (e) {
        var cur = root.getAttribute('data-off');
        var key = s.getAttribute('data-cf');
        show(cur === key ? null : key);
        settle(e);
      });
    });
    show(root.getAttribute('data-initial-off') || null);
  });

  /* Multi-step sequence stepper */
  qsa(deck, '[data-widget="stepper"]').forEach(function (root) {
    var dots = qsa(root, '.stp-dot[data-step]');
    var cards = qsa(root, '.stp-card[data-step]');
    var nodes = qsa(root, '[data-steps]');
    var prev = root.querySelector('[data-nav="prev"]');
    var next = root.querySelector('[data-nav="next"]');
    var cnt = root.querySelector('.cnt');
    var n = dots.length, cur = 1;
    function go(k) {
      cur = Math.max(1, Math.min(n, k));
      dots.forEach(function (d) {
        var s = +d.getAttribute('data-step');
        if (s === cur) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current');
        d.classList.toggle('done', s < cur);
      });
      cards.forEach(function (c) {
        var on = +c.getAttribute('data-step') === cur;
        c.classList.toggle('on', on);
        if (on) c.removeAttribute('hidden'); else c.setAttribute('hidden', '');
      });
      nodes.forEach(function (nd) {
        var list = nd.getAttribute('data-steps').split(/\s+/).map(Number);
        var on = list.indexOf(cur) >= 0;
        nd.classList.toggle('on', on);
        nd.classList.toggle('dim', !on);
      });
      if (prev) prev.disabled = cur === 1;
      if (next) next.disabled = cur === n;
      if (cnt) cnt.textContent = cur + ' / ' + n;
      root.setAttribute('data-cur', String(cur));
    }
    dots.forEach(function (d) { d.addEventListener('click', function (e) { go(+d.getAttribute('data-step')); settle(e); }); });
    if (prev) prev.addEventListener('click', function (e) { go(cur - 1); settle(e); });
    if (next) next.addEventListener('click', function (e) { go(cur + 1); settle(e); });
    go(1);
  });

  /* 2-way presenter action bridge */
  var slides = qsa(deck, '.slide');
  var suppressActEmit = false;

  function slideIndexOf(el) {
    var s = el && el.closest && el.closest('.deck > .slide');
    return s ? slides.indexOf(s) : -1;
  }
  function emitAct(el, act) {
    if (suppressActEmit || !act) return;
    var si = slideIndexOf(el);
    if (si >= 0) {
      document.dispatchEvent(new CustomEvent('deck:widget-state', { detail: { idx: si, act: act } }));
    }
  }
  function fireClick(el) {
    if (!el) return false;
    if (typeof el.click === 'function' && !(el instanceof SVGElement)) el.click();
    else el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }));
    return true;
  }

  function execAct(slideIdx, act, fromRemote) {
    var s = slides[slideIdx];
    if (!s || !act) return false;
    var c = act.indexOf(':');
    if (c < 0) return false;
    var kind = act.slice(0, c), val = act.slice(c + 1);
    var prev = suppressActEmit;
    if (fromRemote) suppressActEmit = true;
    var ok = false;
    try {
      if (kind === 'lens') {
        ok = fireClick(s.querySelector('button[data-lens="' + val + '"]'));
      } else if (kind === 'view') {
        ok = fireClick(s.querySelector('button[data-view="' + val + '"]'));
      } else if (kind === 'tool') {
        var tr = s.querySelector('tr.row[data-tool="' + val + '"]');
        if (!tr) {
          fireClick(s.querySelector('button[data-view="full"]'));
          tr = s.querySelector('tr.row[data-tool="' + val + '"]');
        }
        ok = fireClick(tr);
        if (tr && tr.scrollIntoView) tr.scrollIntoView({ block: 'nearest' });
      } else if (kind === 'select') {
        ok = fireClick(s.querySelector('[data-widget="select"] [data-key="' + val + '"]'));
      } else if (kind === 'cf') {
        var cfRoot = s.querySelector('[data-widget="cf"]');
        if (cfRoot) {
          var curOff = cfRoot.getAttribute('data-off') || 'none';
          if (val === 'all' || val === 'none') {
            if (curOff !== 'none') ok = fireClick(cfRoot.querySelector('button.sw[data-cf="' + curOff + '"]'));
            else ok = true;
          } else {
            if (curOff !== val) ok = fireClick(cfRoot.querySelector('button.sw[data-cf="' + val + '"]'));
            else ok = true;
          }
        }
      } else if (kind === 'step') {
        ok = fireClick(s.querySelector('.stp-dot[data-step="' + val + '"]'));
      } else if (kind === 'pview') {
        ok = fireClick(s.querySelector('button[data-pview="' + val + '"]'));
      }
    } finally {
      suppressActEmit = prev;
    }
    return ok;
  }

  deck.addEventListener('click', function (e) {
    if (suppressActEmit) return;
    var t = e.target;
    if (!t || !t.closest) return;
    var el;
    if ((el = t.closest('button[data-lens]'))) emitAct(el, 'lens:' + el.getAttribute('data-lens'));
    else if ((el = t.closest('button[data-view]'))) emitAct(el, 'view:' + el.getAttribute('data-view'));
    else if ((el = t.closest('tr.row[data-tool]'))) emitAct(el, 'tool:' + el.getAttribute('data-tool'));
    else if ((el = t.closest('button[data-pview]'))) emitAct(el, 'pview:' + el.getAttribute('data-pview'));
    else if ((el = t.closest('[data-widget="select"] [data-key]'))) emitAct(el, 'select:' + el.getAttribute('data-key'));
    else if ((el = t.closest('button.sw[data-cf]'))) {
      var r = el.closest('[data-widget="cf"]');
      setTimeout(function () {
        var off = r && r.getAttribute('data-off');
        emitAct(el, 'cf:' + (!off || off === 'none' ? 'all' : off));
      }, 0);
    } else if ((el = t.closest('[data-widget="stepper"] .stp-dot[data-step], [data-widget="stepper"] [data-nav]'))) {
      var sr = el.closest('[data-widget="stepper"]');
      setTimeout(function () {
        var cur = sr && sr.getAttribute('data-cur');
        if (cur) emitAct(el, 'step:' + cur);
      }, 0);
    }
  });

  var mo = new MutationObserver(function (recs) {
    recs.forEach(function (r) {
      var s = r.target;
      if (s.classList.contains('is-active') && !s.__deckActive) {
        s.__deckActive = true;
        s.dispatchEvent(new CustomEvent('deck:enter', { bubbles: true }));
      } else if (!s.classList.contains('is-active')) {
        s.__deckActive = false;
      }
    });
  });
  slides.forEach(function (s) { mo.observe(s, { attributes: true, attributeFilter: ['class'] }); });
  window.DECK_WIDGETS = { gradeHTML: gradeHTML, gradeText: gradeText, esc: esc, execAct: execAct };
})();
