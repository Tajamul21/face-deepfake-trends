/* Face & Deepfake Trends at ICLR — front-end. Reads window.FD (data/data.js). Vanilla JS, inline SVG. */
(function () {
  'use strict';
  var FD = window.FD || {};
  var META = FD.meta || {};
  var YEARS = (META.years && META.years.length ? META.years : [2024, 2025, 2026, 2027]).map(Number);
  var ACC_YEARS = (META.accepted_years || [2024, 2025, 2026]).map(Number);
  var AREAS = FD.areas || [];
  var METHODS = FD.methods || [];
  var PAPERS = (FD.papers || []).filter(function (p) { return p && p.id != null; });
  var TOTALS = FD.totals || {};
  var ACC = { oral: 1, spotlight: 1, poster: 1 };
  var AREA_COLORS = ['#0969da', '#8250df', '#bf3989', '#cf222e', '#1a7f37'];
  var METHOD_COLOR = '#59636e';
  var KW_COLORS = ['#0969da', '#bf3989', '#1a7f37'];
  var DEC_LABEL = { oral: 'Oral', spotlight: 'Spotlight', poster: 'Poster', reject: 'Rejected', withdrawn: 'Withdrawn', desk_rejected: 'Desk rejected', pending: 'Pending' };
  var PAGE = 25;

  var areaColor = {}, areaName = {}, methodName = {};
  AREAS.forEach(function (a, i) { areaColor[a.id] = AREA_COLORS[i % AREA_COLORS.length]; areaName[a.id] = a.name || a.id; });
  METHODS.forEach(function (m) { methodName[m.id] = m.name || m.id; });

  var params = new URLSearchParams(location.search);
  var state = {
    view: params.get('view') === 'accepted' ? 'accepted' : 'all',
    metric: 'share', kwMetric: 'share',
    f: { q: '', year: '', area: '', method: '', dec: '', score: '', sort: 'new' },
    page: 0
  };

  /* ---------- helpers ---------- */
  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function num(n) { return n == null || isNaN(n) ? '–' : Number(n).toLocaleString('en-US'); }
  function pct(x, d) { return x == null || isNaN(x) ? '–' : (x * 100).toFixed(d == null ? 2 : d) + '%'; }
  function isAcc(p) { return !!ACC[p.dec]; }
  function arr(x) { return Array.isArray(x) ? x : []; }
  function inView(p) { return state.view === 'all' || isAcc(p); }
  function yearOk(y) { return state.view === 'all' || ACC_YEARS.indexOf(y) >= 0; }
  function denom(y) {
    var t = TOTALS[String(y)] || {};
    var d = state.view === 'all' ? t.all : t.accepted;
    return d ? Number(d) : null;
  }
  function viewPapers() { return PAPERS.filter(inView); }
  function countBy(list, pred) {
    var out = {};
    YEARS.forEach(function (y) { out[y] = 0; });
    list.forEach(function (p) { if (out[p.y] != null && pred(p)) out[p.y]++; });
    return out;
  }
  // series of {year, count, share} for the current view; null when the year has no data in this view
  function series(list, pred) {
    var c = countBy(list, pred);
    return YEARS.map(function (y) {
      if (!yearOk(y)) return { year: y, count: null, share: null };
      var d = denom(y);
      return { year: y, count: c[y], share: d ? c[y] / d : null };
    });
  }
  function norm(s) { return String(s || '').toLowerCase().replace(/[-‐-―_\s]+/g, ' ').trim(); }

  /* ---------- SVG charts ---------- */
  function niceMax(v) {
    if (!(v > 0)) return 1;
    var e = Math.pow(10, Math.floor(Math.log10(v))), f = v / e;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * e;
  }
  // bars per year; values may be null (pending)
  function barChart(vals, opt) {
    var W = 200, H = opt.h || 110, L = 2, R = 4, T = 16, B = 18;
    var max = niceMax(Math.max.apply(null, vals.map(function (v) { return v.v || 0; })));
    var bw = (W - L - R) / vals.length;
    var s = '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opt.label || '') + '">';
    s += '<line class="axis" x1="' + L + '" x2="' + (W - R) + '" y1="' + (H - B) + '" y2="' + (H - B) + '"/>';
    vals.forEach(function (v, i) {
      var x = L + i * bw + bw * 0.18, w = bw * 0.64;
      if (v.v == null) {
        s += '<text x="' + (x + w / 2) + '" y="' + (H - B - 6) + '" text-anchor="middle">pending</text>';
      } else {
        var h = Math.max(1, (H - T - B) * v.v / max);
        s += '<rect x="' + x + '" y="' + (H - B - h) + '" width="' + w + '" height="' + h + '" rx="2" fill="' + opt.color + '"><title>' + esc(v.year + ': ' + v.txt) + '</title></rect>';
        s += '<text class="lbl" x="' + (x + w / 2) + '" y="' + (H - B - h - 4) + '" text-anchor="middle">' + esc(v.txt) + '</text>';
      }
      s += '<text x="' + (x + w / 2) + '" y="' + (H - 4) + '" text-anchor="middle">' + v.year + '</text>';
    });
    return s + '</svg>';
  }
  // multi-series line chart over YEARS; series: [{name,color,pts:[{year,v,txt}]}]
  function lineChart(ser, opt) {
    var W = opt.w || 760, H = opt.h || 260, L = 48, R = 20, T = 16, B = 26;
    var all = [];
    ser.forEach(function (s) { s.pts.forEach(function (p) { if (p.v != null) all.push(p.v); }); });
    var max = niceMax(Math.max.apply(null, all.concat([0])));
    var x = function (i) { return L + (W - L - R) * (YEARS.length < 2 ? 0.5 : i / (YEARS.length - 1)); };
    var y = function (v) { return T + (H - T - B) * (1 - v / max); };
    var s = '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(opt.label || '') + '">';
    for (var g = 0; g <= 4; g++) {
      var gv = max * g / 4;
      s += '<line class="grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(gv) + '" y2="' + y(gv) + '"/>';
      s += '<text x="' + (L - 6) + '" y="' + (y(gv) + 4) + '" text-anchor="end">' + esc(opt.fmt(gv, true)) + '</text>';
    }
    YEARS.forEach(function (yr, i) { s += '<text x="' + x(i) + '" y="' + (H - 6) + '" text-anchor="middle">' + yr + (yearOk(yr) ? '' : ' (pending)') + '</text>'; });
    ser.forEach(function (se) {
      var d = '', pen = false;
      se.pts.forEach(function (p, i) {
        if (p.v == null) { pen = false; return; }
        d += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(p.v).toFixed(1); pen = true;
      });
      if (d) s += '<path d="' + d + '" fill="none" stroke="' + se.color + '" stroke-width="2.5" stroke-linejoin="round"/>';
      se.pts.forEach(function (p, i) {
        if (p.v == null) return;
        s += '<circle cx="' + x(i) + '" cy="' + y(p.v) + '" r="4" fill="' + se.color + '"><title>' + esc(se.name + ', ' + p.year + ': ' + p.txt) + '</title></circle>';
      });
    });
    return s + '</svg>';
  }
  function sparkline(pts, color, fmt) {
    var W = 280, H = 70, L = 10, R = 10, T = 18, B = 16;
    var vs = pts.filter(function (p) { return p.v != null; }).map(function (p) { return p.v; });
    if (!vs.length) return '<p class="muted small">No data.</p>';
    var mx = Math.max.apply(null, vs), mn = Math.min(0, Math.min.apply(null, vs));
    var n = pts.length;
    var x = function (i) { return L + (W - L - R) * (n < 2 ? 0.5 : i / (n - 1)); };
    var y = function (v) { return T + (H - T - B) * (mx === mn ? 0.5 : 1 - (v - mn) / (mx - mn)); };
    var s = '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="trend">', d = '', pen = false;
    pts.forEach(function (p, i) { if (p.v == null) { pen = false; return; } d += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(p.v).toFixed(1); pen = true; });
    s += '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="2"/>';
    pts.forEach(function (p, i) {
      s += '<text x="' + x(i) + '" y="' + (H - 2) + '" text-anchor="middle">' + p.year + '</text>';
      if (p.v == null) return;
      s += '<circle cx="' + x(i) + '" cy="' + y(p.v) + '" r="3" fill="' + color + '"><title>' + esc(p.year + ': ' + fmt(p)) + '</title></circle>';
      s += '<text class="lbl" x="' + x(i) + '" y="' + (y(p.v) - 6) + '" text-anchor="middle">' + esc(fmt(p)) + '</text>';
    });
    return s + '</svg>';
  }

  /* ---------- view switch ---------- */
  function setView(v) {
    state.view = v;
    var u = new URL(location.href);
    if (v === 'accepted') u.searchParams.set('view', 'accepted'); else u.searchParams.delete('view');
    history.replaceState(null, '', u.pathname + u.search + u.hash);
    state.page = 0;
    renderAll();
  }
  function pressSeg(root, attr, val) {
    root.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute(attr) === val ? 'true' : 'false'); });
  }

  /* ---------- overview ---------- */
  function fieldPred(p) { return arr(p.ar).length > 0; }
  function renderOverview() {
    var list = viewPapers();
    var se = series(list, fieldPred);
    $('kpis').innerHTML = se.map(function (s) {
      if (s.count == null) {
        return '<div class="kpi pending"><div class="y">' + s.year + '</div><div class="v">Decisions pending</div><div class="s">expected late January ' + s.year + '</div></div>';
      }
      return '<div class="kpi"><div class="y">' + s.year + (state.view === 'accepted' ? ' · accepted' : ' · submissions') + '</div><div class="v">' + num(s.count) +
        '</div><div class="s">' + pct(s.share) + ' of ' + num(denom(s.year)) + ' ICLR papers</div></div>';
    }).join('');
    $('ov-lead').textContent = 'Field papers (any of the five areas) per year, and their share of all ICLR main-track ' +
      (state.view === 'accepted' ? 'accepted papers.' : 'submissions.');
    var F = arr(FD.findings);
    $('findings').innerHTML = F.length ? F.map(function (f, i) {
      var isShare = f.metric !== 'count';
      var pts = YEARS.map(function (y) {
        var r = arr(f.series).filter(function (q) { return Number(q.year) === y; })[0];
        if (!r) return { year: y, v: null };
        var v = r.value;
        if (isShare) {
          if (r.num != null && r.den) v = 100 * r.num / r.den; else if (v != null && v <= 1) v = v * 100;
        }
        return { year: y, v: v == null ? null : Number(v), r: r };
      });
      var fmt = function (p) { return isShare ? p.v.toFixed(p.v < 1 ? 2 : 1) + '%' : num(p.v); };
      return '<article class="card"><h3>' + esc(f.headline) + '</h3><p>' + esc(f.lead) + '</p>' +
        sparkline(pts, AREA_COLORS[i % AREA_COLORS.length], fmt) + '</article>';
    }).join('') : '';
  }

  /* ---------- areas + methods ---------- */
  function fmtMetric(s) { return state.metric === 'share' ? pct(s.share, 2) : num(s.count); }
  function multiples(elId, items, key, colorOf) {
    var list = viewPapers();
    $(elId).innerHTML = items.map(function (it) {
      var se = series(list, function (p) { return arr(p[key]).indexOf(it.id) >= 0; });
      var vals = se.map(function (s) {
        return { year: s.year, v: state.metric === 'share' ? (s.share == null ? null : s.share) : s.count, txt: s.count == null ? '' : fmtMetric(s) };
      });
      var tot = se.reduce(function (a, s) { return a + (s.count || 0); }, 0);
      return '<button type="button" class="mult" data-key="' + key + '" data-id="' + esc(it.id) + '" title="' + esc(it.desc || '') + '">' +
        '<div class="name"><span class="swatch" style="background:' + colorOf(it.id) + '"></span>' + esc(it.name || it.id) + '</div>' +
        '<div class="meta">' + num(tot) + ' papers · click to list</div>' +
        barChart(vals, { color: colorOf(it.id), label: (it.name || it.id) + ' per year' }) + '</button>';
    }).join('') || '<p class="muted">No data.</p>';
  }
  function renderMovers() {
    var list = viewPapers();
    var ys = YEARS.filter(yearOk);
    if (ys.length < 2) { $('movers').innerHTML = '<p class="muted">Not enough years.</p>'; return; }
    var y1 = ys[ys.length - 2], y2 = ys[ys.length - 1];
    $('movers-title').textContent = 'Movers, ' + y1 + '→' + y2;
    $('movers-lead').textContent = 'Change in share of ICLR ' + (state.view === 'accepted' ? 'accepted papers' : 'submissions') +
      ', in percentage points. Click a bar to list its papers.' + (state.view === 'accepted' ? ' 2027 decisions are pending.' : '');
    var rows = [];
    AREAS.forEach(function (a) { rows.push({ key: 'ar', id: a.id, name: a.name || a.id, color: areaColor[a.id] }); });
    METHODS.forEach(function (m) { rows.push({ key: 'me', id: m.id, name: (m.name || m.id), color: METHOD_COLOR, method: true }); });
    rows.forEach(function (r) {
      var se = series(list, function (p) { return arr(p[r.key]).indexOf(r.id) >= 0; });
      var a = se.filter(function (s) { return s.year === y1; })[0], b = se.filter(function (s) { return s.year === y2; })[0];
      r.d = (a && b && a.share != null && b.share != null) ? (b.share - a.share) * 100 : 0;
    });
    rows.sort(function (p, q) { return q.d - p.d; });
    var narrow = window.innerWidth < 640;
    var W = narrow ? 360 : 760, rh = 24, H = rows.length * rh + 10, LW = narrow ? 150 : 270, mid = LW + (W - LW) / 2;
    var mx = Math.max.apply(null, rows.map(function (r) { return Math.abs(r.d); }).concat([0.0001]));
    var half = (W - LW) / 2 - 44;
    var s = '<svg class="chart" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Share change per area and method">';
    s += '<line class="axis" x1="' + mid + '" x2="' + mid + '" y1="0" y2="' + H + '"/>';
    rows.forEach(function (r, i) {
      var y = 5 + i * rh, w = Math.abs(r.d) / mx * half, x = r.d >= 0 ? mid : mid - w;
      var nm = r.name.length > (narrow ? 22 : 40) ? r.name.slice(0, narrow ? 21 : 39) + '…' : r.name;
      s += '<g class="mrow" data-key="' + r.key + '" data-id="' + esc(r.id) + '" tabindex="0" role="button"><title>' + esc(r.name + ': ' + (r.d >= 0 ? '+' : '') + r.d.toFixed(3) + ' pp') + '</title>';
      s += '<rect x="0" y="' + y + '" width="' + W + '" height="' + rh + '" fill="transparent"/>';
      s += '<text x="0" y="' + (y + 16) + '"' + (r.method ? '' : ' class="lbl"') + '>' + esc((r.method ? 'Method · ' : '') + nm) + '</text>';
      s += '<rect x="' + x + '" y="' + (y + 5) + '" width="' + Math.max(1, w) + '" height="' + (rh - 10) + '" rx="2" fill="' + (r.d >= 0 ? r.color : '#bc4c00') + '" opacity="' + (r.method ? 0.75 : 1) + '"/>';
      var tx = r.d >= 0 ? x + w + 4 : x - 4;
      s += '<text x="' + tx + '" y="' + (y + 16) + '" text-anchor="' + (r.d >= 0 ? 'start' : 'end') + '">' + (r.d >= 0 ? '+' : '') + r.d.toFixed(2) + '</text></g>';
    });
    $('movers').innerHTML = s + '</svg>';
  }
  function renderAreas() {
    multiples('area-mults', AREAS, 'ar', function (id) { return areaColor[id] || '#0969da'; });
    multiples('method-mults', METHODS, 'me', function () { return METHOD_COLOR; });
    renderMovers();
  }
  function jumpTo(key, id) {
    state.f.area = key === 'ar' ? id : '';
    state.f.method = key === 'me' ? id : '';
    state.page = 0;
    syncFilterInputs(); renderPapers();
    $('papers').scrollIntoView();
  }

  /* ---------- keywords ---------- */
  function renderKeywords() {
    var terms = $('kw').value.split(',').map(norm).filter(Boolean).slice(0, 3);
    var list = viewPapers().filter(fieldPred);
    var field = countBy(list, function () { return true; });
    if (!terms.length) { $('kw-legend').innerHTML = ''; $('kw-chart').innerHTML = '<p class="muted">Type a term above.</p>'; return; }
    var texts = list.map(function (p) { return ' ' + norm((p.t || '') + ' ' + (p.a || '')) + ' '; });
    var ser = terms.map(function (t, i) {
      var c = {}; YEARS.forEach(function (y) { c[y] = 0; });
      list.forEach(function (p, j) { if (c[p.y] != null && texts[j].indexOf(t) >= 0) c[p.y]++; });
      return {
        name: t, color: KW_COLORS[i],
        pts: YEARS.map(function (y) {
          if (!yearOk(y)) return { year: y, v: null };
          var sh = field[y] ? c[y] / field[y] : null;
          var v = state.kwMetric === 'share' ? (sh == null ? null : sh * 100) : c[y];
          return { year: y, v: v, txt: c[y] + ' papers (' + (sh == null ? '–' : (sh * 100).toFixed(1) + '%') + ' of ' + field[y] + ' field papers)' };
        })
      };
    });
    $('kw-legend').innerHTML = ser.map(function (s) {
      var tot = s.pts.reduce(function (a, p) { return a + (p.v != null && state.kwMetric === 'count' ? p.v : 0); }, 0);
      return '<span><span class="swatch" style="background:' + s.color + '"></span>“' + esc(s.name) + '”' + (state.kwMetric === 'count' ? ' · ' + num(tot) : '') + '</span>';
    }).join('');
    $('kw-chart').innerHTML = lineChart(ser, {
      label: 'Keyword trend', h: window.innerWidth < 640 ? 360 : 260, w: window.innerWidth < 640 ? 420 : 760,
      fmt: function (v) { return state.kwMetric === 'share' ? (v < 10 && v > 0 ? v.toFixed(1) : Math.round(v)) + '%' : (v >= 10 ? Math.round(v) : +v.toFixed(1)); }
    });
  }

  /* ---------- papers ---------- */
  function fillSelect(el, opts) {
    el.innerHTML = opts.map(function (o) { return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + '</option>'; }).join('');
  }
  function buildFilterOptions() {
    fillSelect($('f-year'), [['', 'All years']].concat(YEARS.map(function (y) { return [String(y), String(y)]; })));
    fillSelect($('f-area'), [['', 'All areas']].concat(AREAS.map(function (a) { return [a.id, a.name || a.id]; })));
    fillSelect($('f-method'), [['', 'All methods']].concat(METHODS.map(function (m) { return [m.id, m.name || m.id]; })));
    var decs = state.view === 'accepted' ? ['oral', 'spotlight', 'poster'] : ['oral', 'spotlight', 'poster', 'reject', 'withdrawn', 'desk_rejected', 'pending'];
    fillSelect($('f-dec'), [['', 'All decisions']].concat(state.view === 'all' ? [['accepted', 'Accepted (any)']] : []).concat(decs.map(function (d) { return [d, DEC_LABEL[d]]; })));
    if (state.view === 'accepted' && (state.f.dec === 'accepted' || ['reject', 'withdrawn', 'desk_rejected', 'pending'].indexOf(state.f.dec) >= 0)) state.f.dec = '';
  }
  function syncFilterInputs() {
    $('f-q').value = state.f.q; $('f-year').value = state.f.year; $('f-area').value = state.f.area;
    $('f-method').value = state.f.method; $('f-dec').value = state.f.dec; $('f-score').value = state.f.score; $('f-sort').value = state.f.sort;
  }
  function filtered() {
    var f = state.f, q = norm(f.q), ms = f.score === '' ? null : parseFloat(f.score);
    if (ms != null && isNaN(ms)) ms = null;
    var out = viewPapers().filter(function (p) {
      if (f.year && String(p.y) !== f.year) return false;
      if (f.area && arr(p.ar).indexOf(f.area) < 0) return false;
      if (f.method && arr(p.me).indexOf(f.method) < 0) return false;
      if (f.dec === 'accepted' ? !isAcc(p) : (f.dec && p.dec !== f.dec)) return false;
      if (ms != null && (p.sc == null || Number(p.sc) < ms)) return false;
      if (q && norm((p.t || '') + ' ' + (p.a || '') + ' ' + p.id).indexOf(q) < 0) return false;
      return true;
    });
    var sc = function (p) { return p.sc == null ? null : Number(p.sc); };
    out.sort(function (a, b) {
      if (f.sort === 'hi' || f.sort === 'lo') {
        var x = sc(a), y = sc(b);
        if (x == null && y == null) return b.y - a.y;
        if (x == null) return 1; if (y == null) return -1;
        return f.sort === 'hi' ? y - x : x - y;
      }
      return (b.y - a.y) || String(a.t || '').localeCompare(String(b.t || ''));
    });
    return out;
  }
  function highlight(text, ev) {
    var t = esc(text || '');
    if (!ev) return t;
    var e = esc(ev), i = t.toLowerCase().indexOf(e.toLowerCase());
    return i < 0 ? t : t.slice(0, i) + '<mark class="ev">' + t.slice(i, i + e.length) + '</mark>' + t.slice(i + e.length);
  }
  function renderPapers() {
    var list = filtered();
    var pages = Math.max(1, Math.ceil(list.length / PAGE));
    if (state.page >= pages) state.page = pages - 1;
    var slice = list.slice(state.page * PAGE, state.page * PAGE + PAGE);
    $('p-count').textContent = num(list.length) + ' papers' + (state.view === 'accepted' ? ' (accepted only)' : '');
    $('p-page').textContent = 'Page ' + (state.page + 1) + ' of ' + pages;
    $('p-prev').disabled = state.page === 0; $('p-next').disabled = state.page >= pages - 1;
    $('plist').innerHTML = slice.length ? slice.map(function (p) {
      var title = p.mf === 'title' ? highlight(p.t, p.ev) : esc(p.t || '(untitled)');
      var chips = arr(p.ar).map(function (a) { return '<span class="chip" style="border-color:' + (areaColor[a] || '#d0d7de') + '">' + esc(areaName[a] || a) + '</span>'; })
        .concat(arr(p.me).map(function (m) { return '<span class="chip">' + esc(methodName[m] || m) + '</span>'; })).join('');
      var ev = p.ev ? '<p class="small muted">Matched in ' + esc(p.mf || 'text') + ': <mark class="ev">' + esc(p.ev) + '</mark></p>' : '';
      return '<li class="paper"><div class="t">' + (p.url ? '<a href="' + esc(p.url) + '" target="_blank" rel="noopener">' + title + '</a>' : title) + '</div>' +
        '<div class="m"><span>' + esc(p.y) + '</span><span class="dec ' + esc(p.dec || '') + '">' + esc(DEC_LABEL[p.dec] || p.dec || 'unknown') + '</span>' +
        '<span>' + (p.sc == null ? 'no score' : 'score ' + Number(p.sc).toFixed(2) + (p.nr ? ' (' + p.nr + ' ratings)' : '')) + '</span>' +
        '<span class="chips">' + chips + '</span></div>' +
        '<details><summary>Abstract &amp; evidence</summary>' + ev + '<p class="abs">' + (p.mf === 'abstract' ? highlight(p.a, p.ev) : esc(p.a || 'No abstract.')) + '</p>' +
        (p.url ? '<a href="' + esc(p.url) + '" target="_blank" rel="noopener">OpenReview forum</a>' : '') + '</details></li>';
    }).join('') : '<li class="paper muted">No papers match these filters.</li>';
  }
  function exportCsv() {
    var rows = [['id', 'year', 'title', 'decision', 'mean_score', 'n_ratings', 'areas', 'methods', 'matched_in', 'evidence', 'url']];
    filtered().forEach(function (p) {
      rows.push([p.id, p.y, p.t, p.dec, p.sc == null ? '' : p.sc, p.nr == null ? '' : p.nr, arr(p.ar).join(';'), arr(p.me).join(';'), p.mf || '', p.ev || '', p.url || '']);
    });
    var csv = rows.map(function (r) {
      return r.map(function (c) { var s = String(c == null ? '' : c); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(',');
    }).join('\r\n');
    var url = URL.createObjectURL(new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' }));
    var a = document.createElement('a');
    a.href = url; a.download = 'face-deepfake-iclr-' + state.view + '.csv';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  /* ---------- methods ---------- */
  function renderMethods() {
    var pin = META.pin || '';
    var pinUrl = 'https://github.com/papercopilot/paperlists/tree/' + encodeURIComponent(pin) + '/iclr';
    var au = FD.audit || {};
    var rules = arr(FD.rules);
    var tot = YEARS.map(function (y) {
      var t = TOTALS[String(y)] || {};
      return '<tr><td>' + y + '</td><td>' + num(t.all) + '</td><td>' + (t.accepted == null ? 'pending' : num(t.accepted)) + '</td><td>' + num(t.scored) + '</td></tr>';
    }).join('');
    var auditTxt = au.sample_n ? 'A manual audit of <strong>' + num(au.sample_n) + '</strong> randomly sampled matched papers found <strong>' + num(au.in_scope) +
      '</strong> in scope, <strong>' + num(au.borderline) + '</strong> borderline and <strong>' + num(au.out_of_scope) + '</strong> out of scope' +
      (au.in_scope != null ? ' (' + pct(au.in_scope / au.sample_n, 0) + ' in scope).' : '.') + (au.note ? ' ' + esc(au.note) : '') : 'Audit numbers are not available yet.';
    var areaList = AREAS.map(function (a) { return '<li><span class="swatch" style="background:' + areaColor[a.id] + '"></span> <strong>' + esc(a.name) + '</strong> — ' + esc(a.desc || '') + '</li>'; }).join('');
    var methList = METHODS.map(function (m) { return '<li><strong>' + esc(m.name) + '</strong> — ' + esc(m.desc || '') + '</li>'; }).join('');
    var ruleRows = rules.map(function (r) {
      return '<tr><td>' + esc(r.kind) + '</td><td>' + esc(r.name || r.id) + '</td><td class="pat">' + esc(r.pattern) + '</td></tr>';
    }).join('');
    $('methods-body').innerHTML =
      '<h3>Sources</h3><ul>' +
      '<li>ICLR main-track submissions, decisions and review scores from <a href="' + esc(pinUrl) + '" target="_blank" rel="noopener">Paper Copilot paperlists</a>' +
      (pin ? ', pinned at commit <code>' + esc(pin.slice(0, 10)) + '</code>' + (META.pin_date ? ' (' + esc(META.pin_date) + ')' : '') : '') + '.</li>' +
      '<li>Each paper links to its <a href="https://openreview.net/" target="_blank" rel="noopener">OpenReview</a> forum.</li></ul>' +
      '<details class="more"><summary>ICLR totals per year</summary><div class="tbl-wrap"><table><thead><tr><th>Year</th><th>Submissions</th><th>Accepted</th><th>With scores</th></tr></thead><tbody>' + tot + '</tbody></table></div></details>' +
      '<h3>How papers are classified</h3>' +
      '<p>A paper is a field paper if its title or abstract matches a face or synthetic-media signal and at least one area rule. Areas and methods are assigned by regular-expression rules; a paper can have several. The matched text is shown with every paper. ' + auditTxt + '</p>' +
      '<details class="more"><summary>The five areas</summary><ul>' + areaList + '</ul></details>' +
      '<details class="more"><summary>Method families</summary><ul>' + methList + '</ul></details>' +
      '<details class="more"><summary>All rules (' + rules.length + ')</summary><div class="tbl-wrap"><table><thead><tr><th>Kind</th><th>Name</th><th>Pattern</th></tr></thead><tbody>' +
      (ruleRows || '<tr><td colspan="3">No rules in this build.</td></tr>') + '</tbody></table></div></details>' +
      '<h3>Caveats</h3><ul>' +
      '<li>ICLR is only the machine-learning-venue slice of this field; most face and forensics work appears at vision, biometrics and security venues.</li>' +
      '<li>A text match can be a passing mention; the audit above estimates how often.</li>' +
      '<li>Review score scales differ by year, so compare scores within a year.</li>' +
      '<li>2027 decisions are pending (expected late January 2027); the accepted view covers 2024–2026.</li>' +
      '<li>Shares use all ICLR main-track papers of that year (and view) as the denominator.</li></ul>' +
      '<h3>Credits</h3><p>Format inspired by <a href="https://humblegamer.github.io/geoai-trends/" target="_blank" rel="noopener">GeoAI Trends</a>. For the wider field beyond ICLR, read the <a href="survey.html">survey</a>.</p>';
    $('footer').innerHTML = 'Face &amp; Deepfake Trends at ICLR · data pinned ' + esc(META.pin_date || '') + ' · built ' + esc(META.built || '') +
      ' · <a href="survey.html">Survey</a> · <a href="#methods">Methods &amp; caveats</a>';
  }

  /* ---------- wiring ---------- */
  function renderAll() {
    pressSeg(document.querySelector('.site-header .seg'), 'data-view', state.view);
    buildFilterOptions(); syncFilterInputs();
    renderOverview(); renderAreas(); renderKeywords(); renderPapers();
    $('papers-lead').textContent = 'Every field paper in the current view (' + (state.view === 'accepted' ? 'accepted papers, 2024–2026' : 'all submissions') + '), with the text that matched.';
  }
  function init() {
    if (!window.FD) {
      document.querySelector('main').innerHTML = '<section><h2>Data not loaded</h2><p class="muted">data/data.js is missing.</p></section>';
      return;
    }
    document.querySelectorAll('.site-header .seg button').forEach(function (b) {
      b.addEventListener('click', function () { setView(b.getAttribute('data-view')); });
    });
    $('metric-seg').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      state.metric = b.getAttribute('data-metric'); pressSeg($('metric-seg'), 'data-metric', state.metric); renderAreas();
    });
    $('kw-seg').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      state.kwMetric = b.getAttribute('data-metric'); pressSeg($('kw-seg'), 'data-metric', state.kwMetric); renderKeywords();
    });
    var kwT; $('kw').addEventListener('input', function () { clearTimeout(kwT); kwT = setTimeout(renderKeywords, 200); });
    ['area-mults', 'method-mults'].forEach(function (id) {
      $(id).addEventListener('click', function (e) { var b = e.target.closest('.mult'); if (b) jumpTo(b.getAttribute('data-key'), b.getAttribute('data-id')); });
    });
    $('movers').addEventListener('click', function (e) { var g = e.target.closest('.mrow'); if (g) jumpTo(g.getAttribute('data-key'), g.getAttribute('data-id')); });
    $('movers').addEventListener('keydown', function (e) {
      var g = e.target.closest('.mrow'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); jumpTo(g.getAttribute('data-key'), g.getAttribute('data-id')); }
    });
    var map = { 'f-q': 'q', 'f-year': 'year', 'f-area': 'area', 'f-method': 'method', 'f-dec': 'dec', 'f-score': 'score', 'f-sort': 'sort' };
    var qT;
    Object.keys(map).forEach(function (id) {
      var ev = (id === 'f-q' || id === 'f-score') ? 'input' : 'change';
      $(id).addEventListener(ev, function () {
        state.f[map[id]] = $(id).value; state.page = 0;
        clearTimeout(qT); qT = setTimeout(renderPapers, id === 'f-q' ? 150 : 0);
      });
    });
    $('p-reset').addEventListener('click', function () { state.f = { q: '', year: '', area: '', method: '', dec: '', score: '', sort: 'new' }; state.page = 0; syncFilterInputs(); renderPapers(); });
    $('p-prev').addEventListener('click', function () { if (state.page > 0) { state.page--; renderPapers(); $('papers').scrollIntoView(); } });
    $('p-next').addEventListener('click', function () { state.page++; renderPapers(); $('papers').scrollIntoView(); });
    $('p-csv').addEventListener('click', exportCsv);
    var rT, lastW = window.innerWidth;
    window.addEventListener('resize', function () {
      clearTimeout(rT); rT = setTimeout(function () {
        if ((lastW < 640) !== (window.innerWidth < 640)) { renderMovers(); renderKeywords(); }
        lastW = window.innerWidth;
      }, 200);
    });
    $('kw').value = 'diffusion, gaussian splatting, multimodal llm';
    renderMethods();
    renderAll();
  }
  init();
})();
