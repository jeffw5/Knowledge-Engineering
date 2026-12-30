/* RE Workbench 2.6 — the Persona Registry as an assembly (Semantic Governance 2.5 §3.13, REA 2.1 §12.9 and §12.11).
   Persona instances live in the GraphDB repository instances-customer-360, one record graph per record in each class graph:
     …/graph/customer-360/persona/{id}          the persona instance, its profile attributes and its assembly run
     …/graph/customer-360/job/{id}, job-step/{id}, desired-outcome/{id}   its functional and emotional jobs, steps and outcomes
     …/graph/customer-360/person/{id}, organization/{org}, title/{title}, role/{role}   the parties it represents
   One persona instance per VOC interview; its id is the interview's (VOC-0001), or PI-nnn when it was created by hand.
   Terms: the Persona registry ontology 0.3.0 (pr:, ontology-domain-persona-registry), the SKL Core 0.2.0 jobs and party
   model (core:), with jobs-to-be-done types kept so the Customer 360 tools read the same records. Persona types and the
   job, step and outcome templates are the PEO Outcome Benchmark in value-kb, read through C360 (assets/c360-data.js).
   The 2.4 registry (repository persona-instances, graphs …/graph/persona-registry/…) is read only to migrate it. */
(function () {
  var B = 'https://www.insperity.com/', JT = B + 'ontology/jobs-to-be-done/', CORE = B + 'ontology/core/',
    PR = B + 'ontology/domain-persona-registry/', AI = B + 'ontology/appreciative-inquiry/', GB = B + 'graph/customer-360/', OB = B + 'resource/outcome-benchmark/',
    TP = B + 'taxonomy/core-persona/', TY = B + 'taxonomy/core-party/', ROLETAX = B + 'taxonomy/core-role/', TITLETAX = B + 'taxonomy/core-title/',
    LPR = B + 'ontology/persona-registry/', LGB = B + 'graph/persona-registry/',
    SKOS = 'http://www.w3.org/2004/02/skos/core#', RDFS = 'http://www.w3.org/2000/01/rdf-schema#', RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
    DC = 'http://purl.org/dc/terms/', OWL = 'http://www.w3.org/2002/07/owl#', XSD = 'http://www.w3.org/2001/XMLSchema#', PROV = 'http://www.w3.org/ns/prov#';
  var ONTO_GRAPH = PR, PARTS = ['persona', 'profile', 'job', 'job-step', 'desired-outcome', 'person', 'role'];

  // ── the profile, by facet, each field classified by an SKL taxonomy concept ──────────────────────
  var FACETS = [
    { key: 'identification', label: 'Identification', fields: [
      ['name', 'Name', TP + 'persona-name'], ['identifier', 'Identifier', TP + 'persona-user-identifier'], ['organization', 'Organization', TP + 'persona-organization'],
      ['email', 'Email', TP + 'persona-email'], ['phone', 'Phone', TP + 'persona-phone'], ['location', 'Location', TP + 'persona-location'], ['language', 'Language', TP + 'persona-language']] },
    { key: 'demographics', label: 'Demographics', fields: [
      ['demographics', 'Demographics (age band, education, tenure…)', TP + 'persona-demographics', 'area'], ['industry', 'Industry', TP + 'persona-industry'],
      ['companySize', 'Company size', TP + 'persona-demographics'], ['ethnographics', 'Values, beliefs and motivations', TP + 'persona-ethnographics', 'area']] },
    { key: 'party', label: 'Party', fields: [
      ['customerKind', 'Customer', TY + 'party', 'kind'], ['partyName', 'Party it represents (client company, business unit or team)', TY + 'organization'],
      ['role', 'Role or title', TY + 'person']] },
    { key: 'preferences', label: 'Preferences', fields: [
      ['prefCommunication', 'Preferred communication', TP + 'preferred-communication'], ['prefContent', 'Preferred content', TP + 'preferred-content'],
      ['prefTopics', 'Preferred topics', TP + 'preferred-topics'], ['prefAccessibility', 'Accessibility', TP + 'preference-accessibility'],
      ['prefNotification', 'Notifications', TP + 'preference-notification'], ['prefPrivacy', 'Privacy settings', TP + 'preference-privacy-settings']] },
    { key: 'type', label: 'Type', fields: [
      ['personaType', 'Persona type', TP + 'persona-type', 'type'], ['segment', 'Segment', TP + 'user-segment-data']] },
    { key: 'history', label: 'History', fields: [
      ['priorHistory', 'Relationship history', TP + 'prior-history-data', 'area'], ['selections', 'Products and services used', TP + 'selection-history', 'area'],
      ['feedback', 'Feedback and ratings', TP + 'feedback-and-rating', 'area'], ['journey', 'Journey', TP + 'user-journey-data', 'area']] },
    { key: 'event', label: 'Event', fields: [
      ['interviewDate', 'VOC interview date', TP + 'interaction-timestamp', 'date'], ['interviewer', 'Interviewer', TP + 'event-tracking'],
      ['channel', 'Channel', TP + 'event-tracking'], ['interviewRef', 'Interview reference', TP + 'event-tracking'], ['eventNotes', 'Other events that matter', TP + 'event-tracking', 'area']] }
  ];
  var FIELD = {}; FACETS.forEach(function (f) { f.fields.forEach(function (x) { FIELD[x[0]] = { facet: f.key, label: x[1], concept: x[2], input: x[3] || 'text' }; }); });
  var PERSONAL = { identification: true };   // identification-facet values are personal data (pr:isPersonalData true)

  // ── repositories ──────────────────────────────────────────────────────────
  function ls(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function repo() { return window.C360 ? C360.instRepo() : (ls('c360-instance-repo', 'instances-customer-360') || 'instances-customer-360'); }
  function legacyRepo() { return ls('re-persona-repo', 'persona-instances') || 'persona-instances'; }
  function EP(r) { return '/graphdb/repositories/' + encodeURIComponent(r || repo()); }
  var status = { mode: 'offline', reason: '', repo: repo(), triples: 0, msg: 'Not checked yet' }, listeners = [];
  function set(p) { Object.assign(status, p, { repo: repo() }); listeners.forEach(function (f) { try { f(status); } catch (e) {} }); }
  function select(q, r) {
    return fetch(EP(r), { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/sparql-results+json' }, body: 'query=' + encodeURIComponent(q) })
      .then(function (x) { if (!x.ok) return x.text().then(function (t) { throw new Error('SPARQL ' + x.status + ': ' + t.slice(0, 160)); }); return x.json(); })
      .then(function (j) { return j.results.bindings; });
  }
  function probe() {
    if (location.protocol === 'file:') { set({ mode: 'offline', reason: 'file', msg: 'Opened from disk' }); return Promise.resolve(false); }
    set({ mode: 'connecting' });
    return fetch('/graphdb/rest/repositories', { headers: { Accept: 'application/json' }, cache: 'no-store' })
      .then(function (r) { if (r.status >= 502) throw { reason: 'nographdb' }; if (!r.ok) throw { reason: 'noserver' }; return r.json().catch(function () { throw { reason: 'noserver' }; }); })
      .then(function (list) {
        var ids = (list || []).map(function (x) { return x.id; }), model = window.C360 ? C360.repo() : 'value-kb';
        var legacy = ids.indexOf(legacyRepo()) >= 0;
        if (ids.indexOf(repo()) < 0) { set({ mode: 'error', reason: 'norepo', repos: ids, hasModel: ids.indexOf(model) >= 0, hasLegacy: legacy, msg: 'GraphDB has no repository "' + repo() + '"' }); return false; }
        return select('SELECT (COUNT(*) AS ?n) WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + GB + '")) }').then(function (b) {
          var n = b.length ? +b[0].n.value : 0;
          set({ mode: 'graphdb', reason: '', empty: n === 0, hasModel: ids.indexOf(model) >= 0, hasLegacy: legacy, triples: n, msg: 'Connected to ' + repo() }); return true; });
      })
      .catch(function (e) { var why = (e && e.reason) || 'noserver'; set({ mode: 'offline', reason: why, msg: why === 'nographdb' ? 'GraphDB is not answering' : 'Not opened through the repository server' }); return false; });
  }
  // Everything the page needs: the Customer 360 model (persona types and templates, from value-kb) and the persona instances
  function read() {
    return C360.load().then(function (res) {
      var iq = res.quads.filter(function (q) { return q.inst; });
      set({ triples: iq.length, hasOntology: !!(res.model && res.model.personas.length), lastRead: new Date().toISOString() });
      return { quads: res.quads, templates: res.model, instances: parseInstances(iq), res: res };
    });
  }
  function quads() { return read().then(function (d) { return d.quads; }); }
  function isTemplateGraph(g) { return !String(g).startsWith(GB) && !String(g).startsWith(LGB); }
  function isInstanceGraph(g) { return String(g).indexOf(GB) === 0; }
  // Persona types and templates are the Customer 360 model in value-kb: load it (and the CHG-004 ontologies) from data/c360
  function loadTemplates() { return C360.loadBundledIntoGraphDB().then(probe); }
  function createRepo() { return window.REG.createRepo(repo(), 'Customer 360 instances (VOC interviews, persona instances, parties, jobs, reviews, studies, demand)', B).then(probe); }

  // ── ids and IRIs ──────────────────────────────────────────────────────────
  function slug(s) { return String(s).trim().replace(/[^A-Za-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '') || 'x'; }
  function norm(s) { return String(s || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60); }
  function hash(s) { var h = 2166136261; s = String(s); for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return ('0000000' + (h >>> 0).toString(16)).slice(-8); }
  function rec(cls, id) { return B + 'resource/customer-360/' + cls + '/' + slug(id); }
  function graph(cls, id) { return GB + cls + '/' + slug(id); }
  function iriOf(id) { return rec('persona', id); }
  function graphOf(id) { return graph('persona', id); }
  // Opaque party ids (no names in IRIs, Semantic Governance 2.5 IG-04): the person is the interviewee of this instance;
  // the organization and the title are shared by every instance that names them.
  function personId(inst) { return 'p-' + hash('person|' + inst.id).slice(0, 6); }
  function orgId(name) { return 'o-' + hash('org|' + norm(name)).slice(0, 6); }
  function titleId(t) { return norm(t) || 'untitled'; }

  // ── instances: graphs ↔ objects ──────────────────────────────────────────
  // inst: { id, iri, status, profile: {key: value}, interview: IRI of the persona interview it was assembled from,
  //         jobs: [{ id, iri, kind: 'Functional'|'Emotional', stmt, from, steps: [{ id, iri, order, stage, stmt, from, outcomes: [{ id, iri, stmt, direction, metric, from }] }] }] }
  function index(q) { var S = {}; q.forEach(function (x) { var e = S[x.s.v] || (S[x.s.v] = { p: {}, g: x.g }); (e.p[x.p.v] = e.p[x.p.v] || []).push(x.o); }); return S; }
  function v(e, p) { var a = e && e.p[p]; return a && a.length ? a[0].v : ''; }
  function vs(e, p) { return ((e && e.p[p]) || []).map(function (o) { return o.v; }); }
  function typed(e, t) { return vs(e, RDF + 'type').indexOf(t) >= 0; }
  function idx(id) { var m = /(\d+)$/.exec(id || ''); return m ? +m[1] : 0; }
  function parseInstances(q) {
    var S = index(q);
    return Object.keys(S).filter(function (k) { return typed(S[k], PR + 'persona-instance'); }).map(function (k) {
      var e = S[k], inst = { iri: k, graph: e.g, id: v(e, DC + 'identifier') || k.split('/').pop(), status: v(e, PR + 'hasRegistryStatus') || 'Draft',
        interview: v(e, PROV + 'wasDerivedFrom'), doc: v(e, PR + 'isAssembledFrom'), created: v(e, DC + 'created'), modified: v(e, DC + 'modified'), profile: {}, jobs: [] };
      // the profile is its own record (Persona registry ontology 0.3.0): persona → pr:hasProfile → profile → attributes;
      // attributes linked straight from the instance are read too, as written before 0.3.0
      var profs = vs(e, PR + 'hasProfile'), attrIris = vs(e, PR + 'hasProfileAttribute');
      profs.forEach(function (pf) { attrIris = attrIris.concat(vs(S[pf], PR + 'hasProfileAttribute')); });
      attrIris.forEach(function (a) { var ae = S[a]; if (!ae) return; var key = v(ae, PR + 'hasAttributeKey'); if (key) inst.profile[key] = v(ae, PR + 'hasAttributeValue'); });
      var t = v(e, PR + 'hasPersonaType'); if (t) inst.profile.personaType = t;
      vs(e, CORE + 'performsJob').forEach(function (j) {
        var je = S[j]; if (!je) return;
        var job = { iri: j, id: v(je, JT + 'hasIdentifier').replace(inst.id + '-', '') || j.split('/').pop(), kind: typed(je, JT + 'emotional-job') ? 'Emotional' : 'Functional',
          stmt: v(je, JT + 'hasJobStatement') || v(je, SKOS + 'prefLabel'), from: v(je, PROV + 'wasDerivedFrom'), steps: [] };
        vs(je, CORE + 'hasStep').forEach(function (s) {
          var se = S[s]; if (!se) return;
          var st = { iri: s, id: v(se, JT + 'hasIdentifier').replace(inst.id + '-', '') || s.split('/').pop(), order: +v(se, JT + 'hasStepOrder') || 0, stage: v(se, JT + 'isPlacedAtJobStep'),
            stmt: v(se, JT + 'hasStepStatement') || v(se, SKOS + 'prefLabel'), from: v(se, PROV + 'wasDerivedFrom'), outcomes: [] };
          vs(se, CORE + 'hasOutcome').forEach(function (o) {
            var oe = S[o]; if (!oe) return;
            st.outcomes.push({ iri: o, id: v(oe, JT + 'hasIdentifier').replace(inst.id + '-', '') || o.split('/').pop(), stmt: v(oe, JT + 'hasOutcomeStatement') || v(oe, SKOS + 'prefLabel'),
              direction: v(oe, PR + 'hasOutcomeDirection'), metric: v(oe, JT + 'hasOutcomeMetricType'), from: v(oe, PROV + 'wasDerivedFrom') });
          });
          st.outcomes.sort(function (a, b) { return idx(a.id) - idx(b.id); });
          job.steps.push(st);
        });
        job.steps.sort(function (a, b) { return a.order - b.order; });
        inst.jobs.push(job);
      });
      inst.jobs.sort(function (a, b) { return idx(a.id) - idx(b.id); });
      return inst;
    }).sort(function (a, b) { return a.id.localeCompare(b.id, undefined, { numeric: true }); });
  }
  function parseLegacy(q) {
    var S = {};
    q.forEach(function (x) { var e = S[x.s.v] || (S[x.s.v] = { p: {}, g: x.g }); (e.p[x.p.v] = e.p[x.p.v] || []).push(x.o); });
    function v(e, p) { var a = e && e.p[p]; return a && a.length ? a[0].v : ''; }
    function vs(e, p) { return ((e && e.p[p]) || []).map(function (o) { return o.v; }); }
    function typed(e, t) { return vs(e, RDF + 'type').indexOf(t) >= 0; }
    return Object.keys(S).filter(function (k) { return typed(S[k], LPR + 'PersonaInstance'); }).map(function (k) {
      var e = S[k], inst = { iri: k, graph: e.g, id: v(e, JT + 'hasIdentifier') || k.split('/').pop(), status: v(e, LPR + 'status') || 'Draft', type: v(e, LPR + 'hasPersonaType'),
        kind: v(e, LPR + 'customerKind'), interview: v(e, PROV + 'wasDerivedFrom'), created: v(e, DC + 'created'), modified: v(e, DC + 'modified'), profile: {}, jobs: [] };
      vs(e, LPR + 'hasAttribute').forEach(function (a) { var ae = S[a]; if (!ae) return; var key = v(ae, LPR + 'attributeKey'); if (key) inst.profile[key] = v(ae, RDF + 'value'); });
      if (inst.kind && !inst.profile.customerKind) inst.profile.customerKind = inst.kind;
      if (inst.type) inst.profile.personaType = inst.type;
      vs(e, CORE + 'performsJob').forEach(function (j) {
        var je = S[j]; if (!je) return;
        var job = { iri: j, id: v(je, JT + 'hasIdentifier') || j.split('/').pop(), kind: typed(je, JT + 'emotional-job') ? 'Emotional' : 'Functional', stmt: v(je, JT + 'hasJobStatement') || v(je, SKOS + 'prefLabel'),
          from: v(je, PROV + 'wasDerivedFrom'), order: +v(je, LPR + 'order') || 0, steps: [] };
        vs(je, CORE + 'hasStep').forEach(function (s) {
          var se = S[s]; if (!se) return;
          var st = { iri: s, id: v(se, JT + 'hasIdentifier') || s.split('/').pop(), order: +v(se, JT + 'hasStepOrder') || 0, stage: v(se, JT + 'isPlacedAtJobStep'), stmt: v(se, JT + 'hasStepStatement') || v(se, SKOS + 'prefLabel'), from: v(se, PROV + 'wasDerivedFrom'), outcomes: [] };
          Object.keys(S).forEach(function (o) {
            var oe = S[o]; if (vs(oe, CORE + 'outcomeOf').indexOf(s) < 0) return;
            st.outcomes.push({ iri: o, id: v(oe, JT + 'hasIdentifier') || o.split('/').pop(), stmt: v(oe, JT + 'hasOutcomeStatement') || v(oe, SKOS + 'prefLabel'), direction: v(oe, LPR + 'direction'),
              metric: v(oe, JT + 'hasOutcomeMetricType'), from: v(oe, PROV + 'wasDerivedFrom'), order: +v(oe, LPR + 'order') || 0 });
          });
          st.outcomes.sort(function (a, b) { return a.order - b.order; });
          job.steps.push(st);
        });
        job.steps.sort(function (a, b) { return a.order - b.order; });
        inst.jobs.push(job);
      });
      inst.jobs.sort(function (a, b) { return a.order - b.order; });
      return inst;
    }).sort(function (a, b) { return a.id.localeCompare(b.id, undefined, { numeric: true }); });
  }
  function L(s, lang) { return '"' + String(s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/\n/g, '\\n').replace(/\r/g, '') + '"' + (lang ? '@' + lang : ''); }
  function I(x) { return '<' + x + '>'; }
  function block(s, types, props) { return I(s) + ' a ' + types.map(I).join(', ') + ' ;\n    ' + props.filter(Boolean).join(' ;\n    ') + ' .\n'; }
  function P(p, o) { return I(p) + ' ' + o; }
  // One Turtle text per record graph: { 'persona': ttl, 'job': ttl, … }. Records are linked by IRI, never copied.
  function toParts(inst, by) {
    var me = iriOf(inst.id), today = new Date().toISOString().slice(0, 10), now = new Date().toISOString(), out = {}, Pf = inst.profile || {};
    function add(cls, txt) { (out[cls] = out[cls] || []).push(txt); }
    var doc = inst.doc || (inst.interview && inst.interview.indexOf('/persona-interview/') > 0 ? inst.interview.replace('/persona-interview/', '/voice-of-the-customer-interview/') : '');
    var used = [], pId = personId(inst), person = rec('person', pId);
    // parties: the person interviewed, the organization they spoke for, their title and their customer role
    var org = Pf.partyName ? rec('organization', orgId(Pf.partyName)) : '', ttl = Pf.role ? rec('title', titleId(Pf.role)) : '';
    var kind = Pf.customerKind === 'Internal' ? 'internal-customer' : 'external-customer', role = rec('role', pId + '-' + kind);
    add('person', block(person, [OWL + 'NamedIndividual', CORE + 'person'], [P(CORE + 'hasRole', I(role)), ttl ? P(CORE + 'hasTitle', I(ttl)) : '', org ? P(CORE + 'memberOf', I(org)) : '',
      inst.interview ? P(PROV + 'wasDerivedFrom', I(inst.interview)) : '']));
    if (inst.interview) add('person', I(inst.interview) + ' ' + I(AI + 'hasInterviewee') + ' ' + I(person) + (org ? ' ;\n    ' + I(AI + 'speaksFor') + ' ' + I(org) : '') + ' .\n');
    add('role', block(role, [OWL + 'NamedIndividual', CORE + 'role'], [P(CORE + 'roleOf', I(person)), P(DC + 'subject', I(ROLETAX + kind)), P(RDFS + 'label', L((Pf.customerKind || 'External') + ' customer role of ' + pId, 'en'))]));
    var extra = {};
    // an external customer's organization bears the client role (D59); the role record sits in the organization's graph
    var orgRole = org && Pf.customerKind !== 'Internal' ? rec('role', orgId(Pf.partyName) + '-client') : '';
    if (org) extra.organization = [orgId(Pf.partyName), block(org, [OWL + 'NamedIndividual', CORE + 'organization'], [P(SKOS + 'prefLabel', L(Pf.partyName, 'en')), P(CORE + 'hasMember', I(person)), orgRole ? P(CORE + 'hasRole', I(orgRole)) : ''])
      + (orgRole ? block(orgRole, [OWL + 'NamedIndividual', CORE + 'role'], [P(CORE + 'roleOf', I(org)), P(DC + 'subject', I(ROLETAX + 'client')), P(RDFS + 'label', L('Client role of ' + orgId(Pf.partyName), 'en'))]) : '')];
    if (ttl) extra.title = [titleId(Pf.role), block(ttl, [OWL + 'NamedIndividual', CORE + 'title'], [P(SKOS + 'prefLabel', L(Pf.role, 'en')), P(DC + 'subject', I(TITLETAX + 'title'))])];
    used.push(person, role); if (org) used.push(org); if (ttl) used.push(ttl); if (doc) used.push(doc); if (inst.interview) used.push(inst.interview);
    // jobs, steps, outcomes the registry adds (from templates or typed in): ids VOC-0001-pj1, -pj1-s1, -pj1-s1-o1 in the record graphs
    // job/VOC-0001-persona …, so they never collide with the jobs Appreciative Inquiry coded from the same interview (VOC-0001-j1 in job/VOC-0001)
    var jobIris = [];
    (inst.jobs || []).forEach(function (j, ji) {
      var jid = inst.id + '-p' + String(j.id || ('j' + (ji + 1))).toLowerCase().replace(/^p/, ''), J = rec('job', jid); jobIris.push(J); used.push(J);
      var steps = j.kind === 'Emotional' ? [] : (j.steps || []);
      add('job', block(J, [OWL + 'NamedIndividual', CORE + 'job', JT + (j.kind === 'Emotional' ? 'emotional-job' : 'core-functional-job')], [P(JT + 'hasIdentifier', L(jid)), P(SKOS + 'prefLabel', L(j.stmt || jid, 'en')),
        P(JT + 'hasJobStatement', L(j.stmt || '', 'en')), P(JT + 'hasJobExecutor', I(me)), steps.length ? P(CORE + 'hasStep', steps.map(function (s, si) { return I(rec('job-step', jid + '-' + (s.id ? s.id.replace(/^.*?-([sS]\d+)$/, '$1').toLowerCase() : 's' + (si + 1)))); }).join(', ')) : '',
        j.from ? P(PROV + 'wasDerivedFrom', I(j.from)) : (doc ? P(PROV + 'wasDerivedFrom', I(doc)) : '')]));
      steps.forEach(function (s, si) {
        var sid = jid + '-' + (s.id ? s.id.replace(/^.*?-([sS]\d+)$/, '$1').toLowerCase() : 's' + (si + 1)), S_ = rec('job-step', sid); used.push(S_);
        var outs = s.outcomes || [];
        add('job-step', block(S_, [OWL + 'NamedIndividual', CORE + 'job-step', JT + 'job-map-step'], [P(JT + 'hasIdentifier', L(sid)), P(SKOS + 'prefLabel', L(s.stmt || sid, 'en')), P(JT + 'hasStepStatement', L(s.stmt || '', 'en')),
          P(CORE + 'isStepOf', I(J)), P(JT + 'isStepOfJob', I(J)), P(JT + 'hasStepOrder', '"' + (si + 1) + '"^^' + I(XSD + 'positiveInteger')), s.stage ? P(JT + 'isPlacedAtJobStep', I(s.stage)) : '',
          outs.length ? P(CORE + 'hasOutcome', outs.map(function (o, oi) { return I(rec('desired-outcome', sid + '-' + (o.id ? o.id.replace(/^.*?-([oO]\d+)$/, '$1').toLowerCase() : 'o' + (oi + 1)))); }).join(', ')) : '',
          s.from ? P(PROV + 'wasDerivedFrom', I(s.from)) : '']));
        outs.forEach(function (o, oi) {
          var oid = sid + '-' + (o.id ? o.id.replace(/^.*?-([oO]\d+)$/, '$1').toLowerCase() : 'o' + (oi + 1)), O = rec('desired-outcome', oid); used.push(O);
          add('desired-outcome', block(O, [OWL + 'NamedIndividual', CORE + 'desired-outcome', JT + 'desired-outcome'], [P(JT + 'hasIdentifier', L(oid)), P(SKOS + 'prefLabel', L(o.stmt || oid, 'en')),
            P(JT + 'hasOutcomeStatement', L(o.stmt || '', 'en')), P(CORE + 'outcomeOf', I(S_)), P(JT + 'relatesToJobMapStep', I(S_)), P(JT + 'isOutcomeOfJob', I(J)),
            P(PR + 'hasOutcomeDirection', L(o.direction || 'Minimize')), o.metric ? P(JT + 'hasOutcomeMetricType', I(o.metric)) : '', o.from ? P(PROV + 'wasDerivedFrom', I(o.from)) : '']));
        });
      });
    });
    // the persona instance and the assembly run; its profile and attributes are the profile record (profile/{id})
    var asm = me + '/assembly', prof = rec('profile', inst.id);
    add('persona', block(me, [OWL + 'NamedIndividual', PR + 'persona-instance', CORE + 'persona'], [P(DC + 'identifier', L(inst.id)), P(SKOS + 'prefLabel', L(Pf.name || ('Persona instance ' + inst.id), 'en')),
      P(PR + 'hasRegistryStatus', L(inst.status || 'Draft')), doc ? P(PR + 'isAssembledFrom', I(doc)) : '', inst.interview ? P(PROV + 'wasDerivedFrom', I(inst.interview)) : '',
      P(PR + 'representsPerson', I(person)), org ? P(PR + 'representsOrganization', I(org)) : '', ttl ? P(PR + 'includesTitle', I(ttl)) : '', P(PR + 'includesRole', I(role)),
      Pf.personaType ? P(PR + 'hasPersonaType', I(Pf.personaType)) : '', P(PR + 'hasProfile', I(prof)), jobIris.length ? P(CORE + 'performsJob', jobIris.map(I).join(', ')) + ' ;\n    ' + P(JT + 'executesJob', jobIris.map(I).join(', ')) : '',
      P(PR + 'wasAssembledBy', I(asm)), P(DC + 'created', '"' + (inst.created || today) + '"^^' + I(XSD + 'date')), P(DC + 'modified', '"' + today + '"^^' + I(XSD + 'date')), P(DC + 'contributor', L(by || 'Jeffrey Wallk'))]));
    var attrs = [];
    Object.keys(FIELD).forEach(function (k) {
      var val = Pf[k]; if (val == null || val === '') return; var f = FIELD[k], a = prof + '/attribute/' + k; attrs.push(I(a));
      add('profile', block(a, [PR + 'profile-attribute'], [P(PR + 'hasAttributeKey', L(k)), P(PR + 'hasAttributeValue', L(val)), P(PR + 'isInFacet', I(PR + f.facet + '-facet')), P(DC + 'subject', I(f.concept)),
        P(RDFS + 'label', L(f.label, 'en')), P(PR + 'isPersonalData', '"' + (PERSONAL[f.facet] ? 'true' : 'false') + '"^^' + I(XSD + 'boolean'))]));
    });
    add('profile', block(prof, [OWL + 'NamedIndividual', PR + 'persona-profile'], [P(PR + 'isProfileOf', I(me)), P(DC + 'identifier', L(inst.id)), attrs.length ? P(PR + 'hasProfileAttribute', attrs.join(', ')) : '']));
    used.push(prof);
    add('persona', block(asm, [PR + 'persona-assembly'], [P(PR + 'hasAssemblyTime', '"' + now + '"^^' + I(XSD + 'dateTime')), used.length ? P(PR + 'usedPart', used.map(I).join(', ')) : '']));
    var res = {}; Object.keys(out).forEach(function (k) { res[k] = out[k].join('\n'); });
    return { parts: res, extra: extra };
  }
  function toTurtle(inst, by) {
    var x = toParts(inst, by), t = [];
    Object.keys(x.parts).forEach(function (k) { t.push('# graph ' + graph(k, k === 'person' || k === 'role' ? personId(inst) + (k === 'role' ? '-roles' : '') : /^(job|job-step|desired-outcome)$/.test(k) ? inst.id + '-persona' : inst.id) + '\n' + x.parts[k]); });
    Object.keys(x.extra).forEach(function (k) { t.push('# graph ' + graph(k, x.extra[k][0]) + '\n' + x.extra[k][1]); });
    return t.join('\n');
  }
  // Ids inside one instance are made stable here: J1, J1-S1, J1-S1-O1, in the order they are shown.
  function renumber(inst) {
    (inst.jobs || []).forEach(function (j, ji) { j.id = 'j' + (ji + 1); (j.steps || []).forEach(function (s, si) { s.id = j.id + '-s' + (si + 1); (s.outcomes || []).forEach(function (o, oi) { o.id = s.id + '-o' + (oi + 1); }); }); });
    return inst;
  }
  // Writes every record graph of the instance; an empty part removes its graph, so nothing stale is left.
  function saveInstance(inst, by) {
    renumber(inst);
    var x = toParts(inst, by), pId = personId(inst), writes = [];
    var gid = { persona: inst.id, profile: inst.id, job: inst.id + '-persona', 'job-step': inst.id + '-persona', 'desired-outcome': inst.id + '-persona', person: pId, role: pId + '-roles' };
    PARTS.forEach(function (cls) { var g = graph(cls, gid[cls]); writes.push(x.parts[cls] ? C360.putGraph(g, x.parts[cls]) : (inst.isNew ? Promise.resolve() : C360.deleteGraph(g).catch(function () {}))); });
    Object.keys(x.extra).forEach(function (k) { writes.push(C360.putGraph(graph(k, x.extra[k][0]), x.extra[k][1])); });
    return Promise.all(writes).then(function () { return graphOf(inst.id); });
  }
  function nextId(insts) { var n = 0; (insts || []).forEach(function (x) { var k = /^PI-(\d+)$/.exec(x.id); if (k) n = Math.max(n, +k[1]); }); return 'PI-' + String(n + 1).padStart(3, '0'); }

  // ── migration from the 2.4 registry (repository persona-instances) ───────
  function legacyRead() {
    return select('SELECT ?s ?p ?o ?g WHERE { GRAPH ?g { ?s ?p ?o } FILTER(STRSTARTS(STR(?g), "' + LGB + '") && !STRSTARTS(STR(?g), "' + LGB + 'templates") && ?g != <' + LGB + 'ontology>) }', legacyRepo())
      .then(function (rows) { return parseLegacy(rows.map(function (b) { return { s: term(b.s), p: term(b.p), o: term(b.o), g: b.g.value }; })); });
  }
  function term(b) { if (!b) return null; if (b.type === 'uri') return { t: 'iri', v: b.value }; if (b.type === 'bnode') return { t: 'bnode', v: b.value }; var o = { t: 'lit', v: b.value }; if (b['xml:lang']) o.lang = b['xml:lang']; if (b.datatype) o.dt = b.datatype; return o; }
  // Copies every 2.4 persona instance into instances-customer-360 with the 0.3.0 terms. The old repository is left as it is.
  function migrateLegacy(by) {
    return legacyRead().then(function (list) {
      return list.reduce(function (p, inst) { return p.then(function (n) { delete inst.iri; delete inst.graph; return saveInstance(inst, by).then(function () { return n + 1; }); }); }, Promise.resolve(0));
    });
  }

  // ── template: copy a benchmark job (with its steps, and optionally its outcomes) into an instance ─────
  function fromTemplate(T, jobIri, withOutcomes) {
    var j = T.jobs[jobIri]; if (!j) return null;
    var job = { kind: j.kind === 'emotional' ? 'Emotional' : 'Functional', stmt: j.stmt, from: jobIri, steps: [] };
    if (job.kind === 'Emotional') return job;
    var outs = j.outcomes.map(function (o) { return T.outcomes[o]; }).filter(Boolean);
    j.mapSteps.map(function (s) { return T.mapSteps[s]; }).filter(Boolean).sort(function (a, b) { return a.order - b.order; }).forEach(function (s) {
      job.steps.push({ stmt: s.stmt, stage: s.step, from: s.iri, outcomes: withOutcomes ? outs.filter(function (o) { return o.mapStep === s.iri; }).map(function (o) {
        var first = String(o.stmt).trim().split(/\s+/)[0]; return { stmt: o.stmt, direction: /^(Minimize|Maximize|Increase|Decrease|Reduce)$/i.test(first) ? first.charAt(0).toUpperCase() + first.slice(1).toLowerCase() : '', metric: o.metric, from: o.iri }; }) : [] });
    });
    return job;
  }

  // ── REG: what the registry adds to a Customer 360 pin plan ────────────────────────────────────────
  // Persona instances become REG persona instances of their type. A job, step or outcome copied from a template
  // adds this instance as evidence to the template's REG record; one written for this instance becomes a REG record
  // of its own (ids prefixed with the instance id), so nothing is pinned twice.
  function addToPlan(P, insts, T) {
    var typeId = {}; P.personas.forEach(function (p) { if (p.src) typeId[p.src] = p.id; });
    var jobId = {}, stepId = {}, outId = {}; P.jobs.forEach(function (x) { if (x.src) jobId[x.src] = x.id; }); P.jobSteps.forEach(function (x) { if (x.src) stepId[x.src] = x.id; }); P.outcomes.forEach(function (x) { if (x.src) outId[x.src] = x.id; });
    var byOut = {}; P.outcomes.forEach(function (o) { byOut[o.id] = o; });
    var n = { instances: 0, jobs: 0, steps: 0, outcomes: 0, evidence: 0 };
    insts.forEach(function (inst) {
      if (inst.status === 'Retired') return;
      var P0 = inst.profile, tp = typeId[P0.personaType] || '';
      if (P0.personaType && !tp && T && T.S[P0.personaType]) { tp = (T.v1(T.S[P0.personaType], JT + 'hasIdentifier')) || P0.personaType.split('/').pop(); if (!P.personas.some(function (p) { return p.id === tp; })) P.personas.push({ id: tp, name: T.lbl(P0.personaType), src: P0.personaType }); typeId[P0.personaType] = tp; }
      P.personaInstances = P.personaInstances.filter(function (x) { return x.id !== inst.id; });
      P.personaInstances.push(clean({ id: inst.id, name: P0.name || inst.id, persona: tp, kind: P0.customerKind, organization: P0.partyName || P0.organization, role: P0.role, segment: [P0.segment, P0.companySize, P0.industry].filter(Boolean).join(' · '),
        source: 'VOC interview' + (P0.interviewDate ? ' ' + P0.interviewDate : '') + (P0.interviewer ? ' by ' + P0.interviewer : '') + ' (Persona Registry)', status: inst.status === 'Active' ? 'Active' : 'Draft', src: inst.iri }));
      n.instances++;
      function evid(id) { var o = byOut[id]; if (o) { o.evidence = o.evidence || []; if (o.evidence.indexOf(inst.id) < 0) { o.evidence.push(inst.id); n.evidence++; } } }
      inst.jobs.forEach(function (j) {
        var jid = jobId[j.from];
        if (!jid) { jid = inst.id + '-' + j.id; P.jobs.push(clean({ id: jid, name: j.stmt, persona: tp, kind: j.kind, src: j.iri })); n.jobs++; }
        j.steps.forEach(function (s) {
          var sid = stepId[s.from];
          if (!sid || !jobId[j.from]) { sid = inst.id + '-' + s.id; P.jobSteps.push(clean({ id: sid, name: s.stmt, job: jid, order: s.order, stage: s.stage && T && T.stepByIri[s.stage] ? T.stepByIri[s.stage].label : '', src: s.iri })); n.steps++; }
          s.outcomes.forEach(function (o) {
            var oid = outId[o.from];
            if (oid && stepId[s.from] && jobId[j.from]) { evid(oid); return; }
            oid = inst.id + '-' + o.id; var rec = clean({ id: oid, text: o.stmt, step: sid, direction: o.direction, metric: o.metric ? o.metric.split('/').pop().replace(/-/g, ' ') : '', kind: 'Functional', evidence: [inst.id], src: o.iri });
            P.outcomes.push(rec); byOut[oid] = rec; n.outcomes++;
          });
        });
      });
    });
    return n;
  }
  function clean(o) { Object.keys(o).forEach(function (k) { if (o[k] === undefined || o[k] === null || o[k] === '') delete o[k]; }); return o; }

  window.PIR = { repo: repo, legacyRepo: legacyRepo, status: function () { return status; }, onStatus: function (f) { listeners.push(f); }, probe: probe, read: read, quads: quads,
    loadTemplates: loadTemplates, createRepo: createRepo, saveInstance: saveInstance, toTurtle: toTurtle, toParts: toParts, renumber: renumber, nextId: nextId, fromTemplate: fromTemplate, addToPlan: addToPlan,
    legacyRead: legacyRead, migrateLegacy: migrateLegacy, parseInstances: parseInstances,
    FACETS: FACETS, FIELD: FIELD, isTemplateGraph: isTemplateGraph, isInstanceGraph: isInstanceGraph, iriOf: iriOf, graphOf: graphOf, ONTO_GRAPH: ONTO_GRAPH,
    NS: { JT: JT, CORE: CORE, PR: PR, GB: GB, OB: OB } };
})();
