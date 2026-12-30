#!/usr/bin/env python3
"""Builds the RE Workbench showcase dataset (synthetic) by driving the workbench pages against an EMPTY GraphDB
(or the test mock), so every record is written by the same code the pages use, then exports each repository to TriG.

  python3 build_showcase.py http://localhost:3000 ../          # server root, output folder (data/showcase)

Needs Playwright (pip install playwright; playwright install chromium) and rdflib. Never run it against a GraphDB
that holds real data: it creates repositories and writes into them. The story is in ../README.md.
"""
import asyncio, json, sys, os, urllib.request, urllib.parse
from playwright.async_api import async_playwright
import rdflib

H = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://localhost:3000'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..')
B = H + '/KE%20Requirements/RE%20Workbench/tools/'
KE = 'https://www.insperity.com/'
OB = KE + 'resource/outcome-benchmark/'
G360 = KE + 'graph/customer-360/'

def sparql(repo, q):
    req = urllib.request.Request(f'{H}/graphdb/repositories/{repo}', data=urllib.parse.urlencode({'query': q}).encode(), headers={'Accept': 'application/sparql-results+json'})
    return json.loads(urllib.request.urlopen(req).read())['results']['bindings']

def put(repo, g, ttl):
    req = urllib.request.Request(f'{H}/graphdb/repositories/{repo}/statements?context=' + urllib.parse.quote('<' + g + '>'), data=ttl.encode(), method='PUT', headers={'Content-Type': 'text/turtle'})
    urllib.request.urlopen(req)

# ---------------------------------------------------------------- the story (synthetic: no real person or company)
INTERVIEWS = [
  dict(id='VOC-0001', persona=OB + 'FinanceLeader', date='2026-12-03', interviewer='Customer research team', profile='Controller who also runs payroll', size='50-99', industry='Manufacturing',
       topic='A payroll close that went perfectly', doc='https://docs.example.invalid/voc/VOC-0001-transcript.txt', checksum='sha256:5f1c0a…showcase',
       notes={'discover': 'Best close this year: every raise and termination was in two days early, the bank file went out on time and nobody called me.',
              'dream': 'Changes would simply stop arriving after the cutoff, and I would know a day ahead if funding was short.',
              'design': 'A single intake for pay changes that says no after the cutoff unless I approve, and an alert the day before funding is due.',
              'destiny': 'We pilot the intake for one pay group next quarter and measure late changes per period.'},
       codes=[dict(n=1, mode='new', type='functional', kind='core', statement='Close each payroll without last-minute pay changes', excerpt='Every period somebody sends a raise the morning we run payroll.', phase='discover'),
              dict(n=2, mode='new', type='step', job='code:1', step=OB + 'PrepareStep', statement='Lock pay changes at the cutoff', order=1, excerpt='If changes stopped at the cutoff I would sleep the night before payday.', phase='dream'),
              dict(n=3, mode='new', type='outcome', job='code:1', mapStep='code:2', step=OB + 'PrepareStep', metric='number', direction='Minimize', object='pay changes received after the cutoff', excerpt='Last month we had eleven changes after the cutoff.', phase='discover'),
              dict(n=4, mode='existing', target=OB + 'Outcome-O003', excerpt='A termination slipped through and we paid two extra weeks.', phase='discover'),
              dict(n=5, mode='existing', target=OB + 'Outcome-O006', excerpt='Funding missed the bank cutoff once and 40 people were paid a day late.', phase='discover')],
       profile_attrs=dict(name='Participant 0001', organization='Lakeside Fabrication (synthetic)', industry='Manufacturing', companySize='50-99 employees', customerKind='External',
                          partyName='Lakeside Fabrication (synthetic)', role='Controller', prefCommunication='Email summary each Monday', segment='Small business · manufacturing',
                          priorHistory='Client since 2023; payroll and benefits', interviewDate='2026-12-03', interviewer='Customer research team', channel='Video call', interviewRef='VOC-0001'),
       jobs=['Job-J01']),
  dict(id='VOC-0002', persona=OB + 'HumanResourcesLeader', date='2026-12-05', interviewer='Customer research team', profile='HR manager, team of one', size='100-249', industry='Healthcare',
       topic='An open enrollment that went smoothly', doc='https://docs.example.invalid/voc/VOC-0002-transcript.txt', checksum='sha256:91ab2e…showcase',
       notes={'discover': 'The year everybody enrolled on time, because managers reminded their teams a week before the window closed.',
              'dream': 'Deductions would match what people chose from the first paycheck, without me checking line by line.',
              'design': 'Reminders that go to each eligible employee a week ahead, and a check that flags any deduction that does not match the election.',
              'destiny': 'Try the reminders at the spring life-event window and the deduction check on one clinic.'},
       codes=[dict(n=1, mode='existing', target=OB + 'Outcome-O048', excerpt='Three nurses missed the window and had no coverage until next year.', phase='discover'),
              dict(n=2, mode='existing', target=OB + 'Outcome-O047', excerpt='I found a deduction that had been wrong for five months.', phase='dream'),
              dict(n=3, mode='new', type='outcome', job=OB + 'Job-J06', mapStep=OB + 'JobStep-J06-S03', step=OB + 'ConfirmStep', metric='time', direction='Minimize', object='find a deduction that does not match the election', excerpt='It takes me two days a month to compare deductions to elections.', phase='design')],
       profile_attrs=dict(name='Participant 0002', organization='Northwind Clinics (synthetic)', industry='Healthcare', companySize='100-249 employees', customerKind='External',
                          partyName='Northwind Clinics (synthetic)', role='HR Manager', prefCommunication='Short video walkthroughs', segment='Mid-market · healthcare',
                          interviewDate='2026-12-05', interviewer='Customer research team', channel='On site', interviewRef='VOC-0002'),
       jobs=['Job-J06']),
  dict(id='VOC-0003', persona=OB + 'FinanceLeader', date='2026-12-08', interviewer='Customer research team', profile='Finance manager at a growing logistics firm', size='100-249', industry='Transportation and logistics',
       topic='Opening in a new state without surprises', doc='https://docs.example.invalid/voc/VOC-0003-transcript.txt', checksum='sha256:c0de77…showcase',
       notes={'discover': 'When we opened in Ohio the provider told us every registration up front and the first payroll was clean.',
              'dream': 'Every new state would come with a checklist and the deposits would just be scheduled.',
              'design': 'A checklist by jurisdiction before the first payroll, and deposits scheduled two days ahead of each due date.',
              'destiny': 'Use the checklist for the two states we open next year.'},
       codes=[dict(n=1, mode='existing', target=OB + 'Outcome-O012', excerpt='We got a notice nine months later for a local tax account nobody opened.', phase='discover'),
              dict(n=2, mode='existing', target=OB + 'Outcome-O013', excerpt='One deposit went in a day late and the penalty was more than the tax.', phase='discover')],
       profile_attrs=dict(name='Participant 0003', organization='Harbor Logistics (synthetic)', industry='Transportation and logistics', companySize='100-249 employees', customerKind='External',
                          partyName='Harbor Logistics (synthetic)', role='Finance Manager', prefCommunication='Phone call for anything urgent', segment='Mid-market · logistics',
                          interviewDate='2026-12-08', interviewer='Customer research team', channel='Video call', interviewRef='VOC-0003'),
       jobs=['Job-J02'])]

def simple_iv(i, persona, date, profile, size, industry, topic, notes, ev, org, title, job):
    return dict(id=f'VOC-{i:04d}', persona=OB + persona, date=date, interviewer='Customer research team', profile=profile, size=size, industry=industry, topic=topic,
                doc=f'https://docs.example.invalid/voc/VOC-{i:04d}-transcript.txt', checksum=f'sha256:{i:04d}…showcase',
                notes=dict(zip(['discover', 'dream', 'design', 'destiny'], notes)),
                codes=[dict(n=k + 1, mode='existing', target=OB + 'Outcome-' + o, excerpt=x, phase='discover' if k == 0 else 'dream') for k, (o, x) in enumerate(ev)],
                profile_attrs=dict(name=f'Participant {i:04d}', organization=org, industry=industry, companySize=size + ' employees', customerKind='External', partyName=org, role=title,
                                   segment=('Small business' if size.startswith(('1', '2', '5')) and not size.startswith('100') else 'Mid-market') + ' · ' + industry.lower(),
                                   interviewDate=date, interviewer='Customer research team', channel='Video call', interviewRef=f'VOC-{i:04d}'),
                jobs=[job])
INTERVIEWS += [
  simple_iv(4, 'BusinessOwner', '2026-12-09', 'Owner of a dental group', '20-49', 'Dental care', 'Hiring a hygienist away from a hospital',
            ['We hired the hygienist we wanted because our benefits finally matched the hospital\'s.', 'Every candidate would see a benefits package like a big employer\'s.', 'A plan line-up priced for us, with the choice a large employer offers.', 'Compare next year\'s renewal against two large-employer plans.'],
            [('O039', 'Candidates ask about the health plan before the salary.'), ('O040', 'Our premium per employee went up 14% at renewal.')], 'Cedar Dental Group (synthetic)', 'Owner', 'Job-J05'),
  simple_iv(5, 'OperationsAndSafetyLeader', '2026-12-10', 'Safety manager for field crews', '100-249', 'Construction', 'A year with no lost-time injury',
            ['The year nobody lost a day: hazards were reported the same shift and fixed the same week.', 'Every hazard reported from the phone, every injury handled without paperwork chasing.', 'Hazard reporting in the field and claims started the day of the injury.', 'Pilot hazard reporting on two job sites.'],
            [('O090', 'Hazards get reported at the Friday meeting, days later.'), ('O093', 'One claim took three weeks to start.')], 'Ridgeway Builders (synthetic)', 'Safety Manager', 'Job-J11'),
  simple_iv(6, 'PeopleManager', '2026-12-11', 'Bakery shift supervisor', '50-99', 'Food production', 'A performance conversation that went well',
            ['My best review was a short check-in every two weeks, not a form once a year.', 'Everyone would know where they stand without waiting for the annual review.', 'A short check-in template and a reminder every two weeks.', 'Try check-ins with my shift for a quarter.'],
            [('O125', 'I only find out someone is struggling when a customer complains.'), ('O128', 'The annual form takes me a whole day per person.')], 'Bluebird Bakery Co. (synthetic)', 'Shift Supervisor', 'Job-J15'),
  simple_iv(7, 'WorksiteEmployee', '2026-12-14', 'Registered nurse, worksite employee', '100-249', 'Healthcare', 'Picking the right plan for my family',
            ['The year I understood the plans, I chose the cheaper one and it covered everything we needed.', 'Seeing what each plan would cost my family before I choose.', 'A plan comparison with my own doctors and prescriptions.', 'Use the comparison at the next open enrollment.'],
            [('O063', 'I could not tell what the plans would cost us.'), ('O066', 'Adding my newborn took four phone calls.')], 'Northwind Clinics (synthetic)', 'Registered Nurse', 'Job-J08'),
  simple_iv(8, 'SystemsAdministrator', '2026-12-15', 'IT manager, outsourced help desk', '100-249', 'Transportation and logistics', 'An integration that just worked',
            ['The best integration: new hires appeared in our systems on day one with the right access.', 'Employee data would flow to accounting and identity without spreadsheets.', 'A connector with single sign-on and a sync log I can check.', 'Connect the identity system first, then accounting.'],
            [('O178', 'I re-key new hires into three systems.'), ('O181', 'A terminated driver kept access for a week.')], 'Harbor Logistics (synthetic)', 'IT Manager', 'Job-J21')]

REVIEWS = {  # SME outcome review: reviewer id → (role, name, decider, {outcome: (verdict, flags, uses)})
  'showcase-business': ('business', 'Payroll product owner (showcase)', True, dict({'O003': ('approve', [], ['survey', 'sales']), 'O006': ('approve', [], ['survey']), 'O012': ('approve', [], ['survey']),
                         'O013': ('approve', [], ['survey']), 'O047': ('approve', [], ['survey']), 'O048': ('approve', [], ['survey', 'sales']), 'O004': ('discuss', ['substantiate'], [])},
                         **{o: ('approve', [], ['survey']) for o in ['O039', 'O040', 'O090', 'O093', 'O125', 'O128', 'O063', 'O066', 'O178', 'O181']})),
  'showcase-compliance': ('compliance', 'Compliance reviewer (showcase)', False, {'O012': ('edits', ['tax'], ['survey']), 'O013': ('approve', ['tax'], ['survey'])})}
DECISIONS = {o: 'accepted' for o in ['O003', 'O006', 'O012', 'O013', 'O047', 'O048', 'O039', 'O040', 'O090', 'O093', 'O125', 'O128', 'O063', 'O066', 'O178', 'O181']}
DEMAND = [  # (outcomes, type, title, effort, wave)
  (['O003', 'O006'], 'fix', 'Fix · Payroll: stop late pay changes and late funding', 'M', '2027 spring Job Study wave'),
  (['O012', 'O013'], 'fix', 'Fix · Payroll: multi-state tax set-up and deposits', 'L', '2027 spring Job Study wave'),
  (['O047', 'O048'], 'simplify', 'Simplify · Benefits: enrollment on time, deductions that match', 'S', ''),
  (['O090', 'O093'], 'fix', 'Fix · Safety: hazards reported the same shift, claims started the same day', 'M', '2027 spring Job Study wave'),
  (['O178', 'O181'], 'protect', 'Protect · HR technology: day-one access and same-day removal', 'L', '2027 fall Job Study wave')]

def review_ttl():
    P = '\n'.join(f'@prefix {k}: <{v}> .' for k, v in [('rdf', 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'), ('rdfs', 'http://www.w3.org/2000/01/rdf-schema#'), ('owl', 'http://www.w3.org/2002/07/owl#'),
        ('xsd', 'http://www.w3.org/2001/XMLSchema#'), ('orv', KE + 'ontology/outcome-review/'), ('orvv', KE + 'vocabulary/outcome-review/'), ('orvr', KE + 'resource/outcome-review/'), ('ob', OB)]) + '\n\n'
    V = {'approve': 'approve', 'edits': 'approve-with-edits', 'discuss': 'needs-discussion', 'reject': 'reject'}
    F = {'tax': 'tax-advice', 'substantiate': 'needs-substantiation', 'regulated': 'regulated-topic'}
    U = {'survey': 'survey-instrument', 'sales': 'internal-sales-guidance'}
    R = {'business': 'business-reviewer', 'compliance': 'compliance-reviewer'}
    out = {}
    for uid, (role, name, decider, items) in REVIEWS.items():
        t = [P, f'orvr:reviewer-{uid} a owl:NamedIndividual, orv:reviewer ;\n    rdfs:label "Reviewer {uid}"@en ;\n    orv:hasReviewerIdentifier "{uid}" ;\n    orv:hasReviewerName "{name}" ;\n'
                f'    orv:isDecisionMaker "{str(decider).lower()}"^^xsd:boolean ;\n    orv:hasRecordedTime "2026-12-15T16:00:00Z"^^xsd:dateTime ;\n    orv:hasReviewRole orvv:{R[role]} .\n']
        for oid, (v, flags, uses) in sorted(items.items()):
            L = [f'rdfs:label "Review of {oid}"@en', f'orv:hasItemIdentifier "{oid}"', f'orv:isReviewedBy orvr:reviewer-{uid}', 'orv:hasRecordedTime "2026-12-15T16:00:00Z"^^xsd:dateTime',
                 f'orv:concernsItem ob:Outcome-{oid}', f'orv:hasReviewRole orvv:{R[role]}', f'orv:hasVerdict orvv:{V[v]}', 'orv:hasStudyDisposition orvv:keep-in-study']
            if v == 'edits': L.append('orv:hasSuggestedWording "Minimize the likelihood of opening a state or local tax account incorrectly or late"@en')
            if v == 'discuss': L.append('orv:hasReviewComment "We need data on how long confirmation takes today before we survey it."@en')
            L += [f'orv:hasRiskFlag orvv:{F[f]}' for f in flags] + [f'orv:hasApprovedUse orvv:{U[u]}' for u in uses]
            t.append(f'orvr:review-{uid}-{oid} a owl:NamedIndividual, orv:item-review ;\n    ' + ' ;\n    '.join(L) + ' .\n')
        out[G360 + 'outcome-review/reviewer/' + uid] = '\n'.join(t)
    for oid, st in DECISIONS.items():
        out[G360 + 'outcome-review/decision/' + oid] = P + (f'orvr:decision-{oid} a owl:NamedIndividual, orv:review-decision ;\n    rdfs:label "Final decision on {oid}"@en ;\n    orv:hasItemIdentifier "{oid}" ;\n'
            f'    orv:hasRecordedTime "2026-12-16T10:00:00Z"^^xsd:dateTime ;\n    orv:concernsItem ob:Outcome-{oid} ;\n    orv:hasDecisionStatus orvv:{st} ;\n    orv:isDecidedBy orvr:reviewer-showcase-business ;\n'
            '    orv:hasApprovedUse orvv:survey-instrument .\n')
    return out

async def wait_for(pg, js, ms=60000):
    await pg.wait_for_function(js, timeout=ms)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await (await b.new_context(viewport={'width': 1440, 'height': 1000})).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(pg.url.split('/')[-1] + ': ' + str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        RESUME = '--resume-after-baseline' in sys.argv   # the GraphDB already holds everything up to baseline 1.0.0
        if not RESUME:
          await build_to_baseline(pg, errs)
        await after_baseline(pg, errs)
        await b.close()
    export()

async def build_to_baseline(pg, errs):
    if True:
        # 1. repositories and the Customer 360 model (model data, not showcase)
        await pg.goto(B + 'graph-catalog.html'); await pg.wait_for_timeout(3000)
        await pg.evaluate("""async () => { const ids = await RECAT.repoList();
          for (const r of RECAT.catalog()) if (!r.optional && !ids.includes(r.id)) await REG.createRepo(r.id, r.title, 'https://www.insperity.com/'); }""")
        await pg.goto(B + 'graph-catalog.html'); await pg.wait_for_timeout(3000)
        if 'Not loaded' in await pg.inner_text('#kpis'):
            await pg.click('[data-loadmodel]'); await wait_for(pg, "!document.querySelector('[data-loadmodel]') || !document.querySelector('[data-loadmodel]').disabled", 300000)
        print('1 repositories and model ready')
        # 2. VOC interviews through Appreciative Inquiry's own writer
        await pg.goto(B + 'appreciative-inquiry.html'); await wait_for(pg, "window.AI_API && AI_API.model()", 120000)
        for iv in INTERVIEWS:
            o = {k: iv[k] for k in ('id', 'persona', 'date', 'interviewer', 'profile', 'size', 'industry', 'topic', 'notes', 'codes')}
            o.update(createdAt=iv['date'], consent=True, docLocation=iv['doc'], mediaType='text/plain', checksum=iv['checksum'], screened=True, newPersona=None, focusJob='')
            probs = await pg.evaluate("iv => AI_API.problems(iv)", o)
            if probs: raise SystemExit(f"{iv['id']}: {probs}")
            await pg.evaluate("async iv => { await AI_API.writeInterview(iv); }", o)
        print('2 interviews', [x['g']['value'][len(G360):] for x in sparql('instances-customer-360', f'SELECT DISTINCT ?g WHERE {{ GRAPH ?g {{?s ?p ?o}} FILTER(STRSTARTS(STR(?g),"{G360}")) }}')])
        # 3. SME outcome review and final decisions
        for g, ttl in review_ttl().items(): put('instances-customer-360', g, ttl)
        print('3 reviews', len(review_ttl()))
        # 4. Job Study results (the benchmark example set, saved as the showcase study) and 5. demand requests
        await pg.goto(B + 'demand-gateway.html'); await wait_for(pg, "window.DG_API && DG_API.ready()", 120000)
        await pg.evaluate("async () => { await C360.saveStudyResults('Showcase Job Study (synthetic, from the benchmark example)', window.PEO.example); }")
        await pg.evaluate("async () => { await DG_API.reload(); }"); await pg.wait_for_timeout(1500)
        for outs, typ, title, effort, wave in DEMAND:
            r = await pg.evaluate("""async ([outs, typ, title, effort, wave]) => {
              const M = DG_API.model(), iris = outs.map(o => M.outcomeById[o].iri), r = DG_API.draftFrom(iris);
              Object.assign(r, { type: typ, title, effort, wave, id: 'DR-' + outs.join('-') });
              r.statement = DG_API.autoStatement(r); r.criteria = wave ? DG_API.autoCriteria(r) : '';
              const g = DG_API.gateway(r), status = g.passed ? 'admitted' : 'held';
              await C360.putGraph(DG_API.graphOf(r), DG_API.requestTTL(r, status));
              return { id: r.id, status, failed: Object.keys(g.checks).filter(k => !g.checks[k][0]) }; }""", [outs, typ, title, effort, wave])
            print('5 demand', r)
        # 6. persona instances assembled in the Persona Registry (one per VOC interview)
        await pg.goto(B + 'persona-registry.html'); await wait_for(pg, "window.PIR && window.C360", 60000); await pg.wait_for_timeout(4000)
        for iv in INTERVIEWS:
            r = await pg.evaluate("""async iv => { const res = await C360.load(), T = res.model;
              const jobs = iv.jobs.map(j => PIR.fromTemplate(T, 'https://www.insperity.com/resource/outcome-benchmark/' + j, true)).filter(Boolean);
              const inst = { id: iv.id, isNew: true, status: 'Active', interview: C360.recordIri('persona-interview', iv.id), doc: C360.recordIri('voice-of-the-customer-interview', iv.id),
                profile: Object.assign({ personaType: iv.persona }, iv.profile_attrs), jobs };
              await PIR.saveInstance(inst, 'Showcase builder'); return jobs.length; }""", iv)
            print('6 persona', iv['id'], 'jobs', r)
        # 7. REG: initialize, pin the Business Architecture and the customer evidence, then add the requirement and specification levels
        await pg.goto(B + 'reg-explorer.html'); await pg.wait_for_timeout(4000)
        await pg.click('#initEmpty'); await pg.wait_for_timeout(300); await pg.click('#initEmpty'); await wait_for(pg, "REG.status().empty === false", 120000)
        await pg.goto(B + 'strategy-policy.html'); await pg.wait_for_timeout(5000)
        await pg.click('#pinBA'); await pg.wait_for_timeout(500)
        if await pg.is_enabled('#pinBA'): await pg.click('#pinBA')
        await wait_for(pg, "!REM.busy()", 120000); await pg.wait_for_timeout(2000)
        await pg.goto(B + 'c360-pin.html'); await wait_for(pg, "!document.querySelector('#pin').disabled", 180000)
        await pg.click('#pin'); await pg.wait_for_timeout(500)
        if await pg.is_enabled('#pin') and 'again' not in (await pg.inner_text('#pin')).lower(): await pg.click('#pin')
        await wait_for(pg, "!REM.busy()", 1500000); await pg.wait_for_timeout(3000)
        await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__), 'showcase-reg.js'))
        await pg.evaluate("() => { const m = REM.load(); SHOWCASE_REG(m); REM.save(m); }")
        await wait_for(pg, "!REM.busy()", 1500000); await pg.wait_for_timeout(3000)
        # 8a. baseline 1.0.0 on the clean model: accept the open advisory findings (benchmark outcomes that no interview has
        #     evidenced yet), then freeze through Baseline & Generation, which stores its generated outputs and lineage/1.0.0
        await pg.goto(B + 'baseline.html'); await pg.wait_for_timeout(8000)
        n = await pg.evaluate("""() => { const m = REM.load(); m.dispositions = m.dispositions || {}; let n = 0;
          RECHK.run(m).filter(f => f.sev === 'advisory' && !f.disp).forEach(f => { m.dispositions[f.key] = 'Accepted by Payroll product owner: carried to the next Job Study wave'; n++; });
          RLIN.gate(m).open.forEach(v => { m.dispositions['lin|' + v.key] = 'Accepted by Payroll product owner: benchmark outcome kept for the next Job Study wave'; n++; });
          REM.save(m); return n; }""")
        await wait_for(pg, "!REM.busy()", 1500000); await pg.goto(B + 'baseline.html'); await pg.wait_for_timeout(8000)
        why = await pg.inner_text('#gate'); print('8a accepted', n, 'advisories;', why[:160].replace('\n', ' '))
        if not await pg.is_enabled('#freeze'): raise SystemExit('baseline gate did not pass: ' + why[:400])
        await pg.click('#freeze'); await wait_for(pg, "!REM.busy()", 1500000); await pg.wait_for_timeout(3000)
        print('8a baselines', await pg.evaluate("REM.load().baselines.map(b => b.id)"))

async def after_baseline(pg, errs):
    if True:
        await pg.goto(B + 'baseline.html'); await wait_for(pg, "window.REM && REM.load().baselines.length > 0", 600000)
        # 8b. release 1.1 work since the baseline, carrying the deliberate defects
        await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__), 'showcase-reg.js'))
        await pg.evaluate("() => { const m = REM.load(); SHOWCASE_DEFECTS(m); REM.save(m); }")
        await wait_for(pg, "!REM.busy()", 1500000); await pg.wait_for_timeout(3000)
        # 8c. run the checks once, so their runs and findings are stored with the showcase
        for page in ['level-checks.html?level=outcome', 'level-checks.html?level=requirement', 'level-checks.html?level=specification', 'level-checks.html?level=release', 'consistency.html', 'lineage.html']:
            await pg.goto(B + page); await pg.wait_for_timeout(6000); await wait_for(pg, "!window.REM || !REM.busy()", 1500000)
        print('8 checks run; errors so far', errs)

def export():
    if True:
        pass
    # 9. export every graph of the three instance and REG repositories (the model in value-kb is not showcase data)
    man = {'title': 'RE Workbench showcase: payroll and benefits (synthetic)', 'built': __import__('datetime').date.today().isoformat(), 'workbench': '2.7.0', 'repositories': {}}
    for repo in ['instances-customer-360', 'instances-requirements', 'reg']:
        rows = sparql(repo, 'SELECT ?g ?s ?p ?o WHERE { GRAPH ?g { ?s ?p ?o } }')
        ds = rdflib.Dataset(); graphs = {}
        def term(x):
            if x['type'] == 'uri': return rdflib.URIRef(x['value'])
            if x['type'] == 'bnode': return rdflib.BNode(x['value'])
            return rdflib.Literal(x['value'], lang=x.get('xml:lang'), datatype=x.get('datatype'))
        for r in rows:
            g = r['g']['value']
            if repo == 'reg' and g.endswith('/graph/reg/ontology'): continue   # the ontology comes from Initialize empty REG
            ds.graph(rdflib.URIRef(g)).add((term(r['s']), term(r['p']), term(r['o']))); graphs[g] = graphs.get(g, 0) + 1
        f = f'showcase-{repo}.trig'
        ds.serialize(os.path.join(OUT, f), format='trig')
        man['repositories'][repo] = {'file': f, 'graphs': sorted(graphs), 'triples': sum(graphs.values())}
        print('9', repo, len(graphs), 'graphs', sum(graphs.values()), 'triples')
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)

if '--export-only' in sys.argv: export()   # GraphDB already holds the finished showcase
else: asyncio.run(main())
