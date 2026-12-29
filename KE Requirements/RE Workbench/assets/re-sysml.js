/* RE Workbench — SysML v2 textual rendering of the REG model.
   One generator for both uses: the live preview in the Specification Layer (03) and the released
   output of Baseline & Generation (05), so what the preview shows is what a baseline releases.
   Measurable bounds follow REA v1.1 §6.5: the subject's attribute, typed by its SKL concept, on the
   part that realizes the requirement; the bound as a `require constraint` with ISQ/SI units; the
   requirement IRI as metadata. A bound that cannot be expressed exactly stays in prose and is flagged,
   never approximated. */
(function () {
  var sn = function (id) { return String(id).replace(/[^A-Za-z0-9]/g, '_'); };
  var low = function (id) { return sn(id).toLowerCase(); };
  var local = function (iri) { return String(iri || '').replace(/^[a-z]+:/i, ''); };
  var lc1 = function (s) { return s ? s.charAt(0).toLowerCase() + s.slice(1) : s; };
  var comment = function (s) { return String(s).replace(/\*\//g, '* /'); };
  // Units the ISQ/SI libraries carry, and counts (dimensionless). Anything else stays in prose.
  var UNITS = { ms: ['DurationValue', 'ms'], s: ['DurationValue', 's'], min: ['DurationValue', 'min'], h: ['DurationValue', 'h'], d: ['DurationValue', 'd'],
    kg: ['MassValue', 'kg'], m: ['LengthValue', 'm'], km: ['LengthValue', 'km'] };
  var COUNTS = { pages: 1, page: 1, items: 1, count: 1, findings: 1, records: 1, steps: 1 };
  var OPS = { '<=': '<=', '>=': '>=', '<': '<', '>': '>', '=': '==', '==': '==' };

  /* How one requirement's bound renders. Returns { kind: 'none' | 'expressed' | 'prose', ... }. */
  function bound(r) {
    var f = r.form || {}, b = f.bound;
    if (!b) return { kind: 'none' };
    var attr = lc1(f.p || 'value'), op = OPS[b.op], u = UNITS[b.unit], count = COUNTS[String(b.unit).toLowerCase()];
    var why = !op ? 'operator ' + b.op + ' has no SysML v2 equivalent'
      : !(u || count) ? 'unit "' + b.unit + '" is not in the ISQ/SI libraries'
      : f.cond ? 'its condition is prose ("' + f.cond + '"), so the guard cannot be written as condition implies bound'
      : (typeof b.val !== 'number' || !isFinite(b.val)) ? 'the bound value is not a number' : '';
    if (why) return { kind: 'prose', attr: attr, why: why, text: f.s + ' ' + f.p + ' ' + b.op + ' ' + b.val + ' ' + b.unit };
    return { kind: 'expressed', attr: attr, concept: f.s, type: u ? u[0] : 'Natural',
      expr: attr + ' ' + op + ' ' + b.val + (u ? ' [' + u[1] + ']' : ''), unitNote: count ? 'count of ' + b.unit : '' };
  }

  /* S: { title, reqs, des, dps, ifs, acs } (the scope), all: { des, ifs } (the whole model, for ports and satisfy),
     opt: { pkg, doc, node } (node(path, id) gives the REG IRI) */
  function generate(S, all, opt) {
    opt = opt || {}; all = all || S;
    // REG node IRIs (1.10.0): pass REG.node; the fallback follows the REG's default layout
    var node = opt.node || function (p, id) { return (opt.base || 'https://www.insperity.com/') + 'resource/reg/' + p + '/' + encodeURIComponent(id); };
    var L = ["package '" + opt.pkg + "' {", '    doc /* ' + comment(opt.doc) + ' */',
      '    private import ScalarValues::*;', '    private import ISQ::*;', '    private import SI::*;', '',
      '    metadata def REGRef { doc /* The REG or SKL IRI this element is generated from. */ attribute iri : String; }', ''];

    // SKL concepts that carry a bounded attribute, typed by the pinned concept (§6.5 row 1)
    var concepts = {};
    S.reqs.forEach(function (r) { var x = bound(r); if (x.kind === 'expressed') { var c = concepts[x.concept] = concepts[x.concept] || {}; c[x.attr] = x.type; } });
    var ckeys = Object.keys(concepts);
    if (ckeys.length) {
      L.push('    // SKL concepts, typed by their IRI in the pinned snapshot');
      ckeys.forEach(function (c) {
        L.push('    attribute def ' + sn(local(c)) + ' {', '        @REGRef { iri = "' + c + '"; }');
        Object.keys(concepts[c]).forEach(function (a) { L.push('        attribute ' + a + ' : ' + concepts[c][a] + ';'); });
        L.push('    }');
      });
      L.push('');
    }

    S.reqs.forEach(function (r) {
      var x = bound(r);
      L.push('    requirement def <\'' + r.id + '\'> ' + sn(r.id) + ' {', '        @REGRef { iri = "' + node('req', r.id) + '"; }',
        '        doc /* ' + comment(r.statement) + ' */', '        attribute priority : String = "' + r.priority + '";', '        attribute rightValue : String = "' + r.rv + '";');
      if (x.kind === 'expressed') {
        L.push('        attribute ' + x.attr + ' : ' + x.type + ';' + (x.unitNote ? '   // ' + x.unitNote : ''), '        require constraint { ' + x.expr + ' }');
      } else if (x.kind === 'prose') {
        L.push('        // FLAG: bound kept in prose, not approximated: ' + x.why, '        doc /* Bound: ' + comment(x.text) + ' */');
      }
      L.push('    }');
    });
    L.push('');

    (S.ifs || []).forEach(function (i) { L.push('    port def ' + sn(i.id) + '_' + sn(i.name) + ' { doc /* ' + comment(i.consumer) + '; concepts ' + i.concepts.join(', ') + ' */ }'); });
    S.des.forEach(function (e) {
      L.push('    part def <\'' + e.id + '\'> ' + sn(e.name) + ' {', '        doc /* ' + e.kind + '; realizes ' + e.dps.join(', ') + ' */');
      // the realizing part holds the subject's attribute (§6.5)
      var own = {};
      S.reqs.forEach(function (r) { var x = bound(r); if (x.kind === 'expressed' && r.dps.some(function (d) { return e.dps.indexOf(d) >= 0; })) own[x.concept] = 1; });
      Object.keys(own).forEach(function (c) { L.push('        attribute ' + lc1(sn(local(c))) + ' : ' + sn(local(c)) + ';'); });
      (all.ifs || []).filter(function (i) { return i.from === e.id || i.to === e.id; }).forEach(function (i) {
        L.push('        port ' + low(i.id) + ' : ' + (i.from === e.id ? '' : '~') + sn(i.id) + '_' + sn(i.name) + ';'); });
      L.push('    }');
    });
    L.push('');
    S.reqs.forEach(function (r) { L.push('    requirement ' + low(r.id) + ' : ' + sn(r.id) + ';'); });
    S.des.forEach(function (e) { L.push('    part ' + low(e.id) + ' : ' + sn(e.name) + ';'); });
    L.push('');
    S.reqs.forEach(function (r) {
      var x = bound(r);
      all.des.filter(function (e) { return e.dps.some(function (d) { return r.dps.indexOf(d) >= 0; }) && S.des.indexOf(e) >= 0; }).forEach(function (e) {
        if (x.kind === 'expressed') L.push('    satisfy ' + low(r.id) + ' by ' + low(e.id) + ' { :>> ' + x.attr + ' = ' + low(e.id) + '.' + lc1(sn(local(x.concept))) + '.' + x.attr + '; }');
        else L.push('    satisfy ' + low(r.id) + ' by ' + low(e.id) + ';');
      });
    });
    L.push('');
    (S.acs || []).forEach(function (a) {
      var rs = S.reqs.filter(function (r) { return r.criteria.indexOf(a.id) >= 0; });
      L.push('    verification def <\'' + a.id + '\'> ' + sn(a.id) + ' {', '        doc /* ' + a.method + ': ' + comment(a.text) + ' */',
        '        objective { ' + rs.map(function (r) { return 'verify ' + low(r.id) + ';'; }).join(' ') + ' }', '    }');
    });
    L.push('}');
    return L.join('\n');
  }

  window.RESYSML = { generate: generate, bound: bound };
})();
