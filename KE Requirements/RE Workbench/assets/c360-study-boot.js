/* RE Workbench 2.6 — Job Study results for pages whose scripts run synchronously (Job Study, Outcome Playbook).
   Reads the newest result set from the job-study graphs of instances-customer-360 before the page's own script
   runs, and sets window.C360_STUDY = { kind:'graph', name, at, R:{PEO:{O001:[imp,sat,n]}, NONPEO:{…}} } or null.
   No example data is used unless the person chooses to preview it (sessionStorage 'c360-study-preview' = '1'),
   and a preview is never written anywhere. Writes go through C360.saveStudyResults (assets/c360-data.js). */
(function () {
  var BASE = 'https://www.insperity.com/', G = BASE + 'graph/customer-360/job-study/', J = BASE + 'ontology/reg/job#', DC = 'http://purl.org/dc/terms/';
  function repo() { try { return localStorage.getItem('c360-instance-repo') || 'instances-customer-360'; } catch (e) { return 'instances-customer-360'; } }
  function q(sparql) {
    var x = new XMLHttpRequest();
    x.open('POST', '/graphdb/repositories/' + encodeURIComponent(repo()), false);
    x.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded'); x.setRequestHeader('Accept', 'application/sparql-results+json');
    x.send('query=' + encodeURIComponent(sparql));
    if (x.status !== 200) throw new Error('HTTP ' + x.status);
    return JSON.parse(x.responseText).results.bindings;
  }
  window.C360_STUDY = null; window.C360_STUDY_STATE = 'offline';
  try {
    if (location.protocol === 'file:') throw new Error('file');
    var studies = q('SELECT ?s ?name ?at WHERE { GRAPH ?g { ?s <' + DC + 'title> ?name ; <' + DC + 'created> ?at } FILTER(STRSTARTS(STR(?g), "' + G + '")) } ORDER BY DESC(?at) LIMIT 1');
    window.C360_STUDY_STATE = 'connected';
    if (studies.length) {
      var s = studies[0].s.value, R = { PEO: {}, NONPEO: {} };
      q('SELECT ?id ?seg ?i ?sat ?n WHERE { GRAPH ?g { ?x <' + DC + 'isPartOf> <' + s + '> ; <' + DC + 'identifier> ?id ; <' + J + 'segment> ?seg ; <' + J + 'importance> ?i ; <' + J + 'satisfaction> ?sat . OPTIONAL { ?x <' + J + 'sampleSize> ?n } } }')
        .forEach(function (b) { if (R[b.seg.value]) R[b.seg.value][b.id.value] = [+b.i.value, +b.sat.value, b.n ? +b.n.value : 0]; });
      window.C360_STUDY = { kind: 'graph', name: studies[0].name.value, at: Date.parse(studies[0].at.value) || 0, R: R, iri: s };
    }
  } catch (e) { window.C360_STUDY_STATE = 'offline'; }
  var preview = false; try { preview = sessionStorage.getItem('c360-study-preview') === '1'; } catch (e) {}
  window.C360_STUDY_PREVIEW = preview;
})();
