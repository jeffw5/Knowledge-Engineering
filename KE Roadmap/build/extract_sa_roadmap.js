const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
const s=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]).find(x=>x.includes('let TRACKS='));
const a=s.indexOf('let TRACKS='), b=s.indexOf('let PLAN_WEEKS=');
const cfg=(s.match(/start:\(S\.cfg&&S\.cfg\.start\)\|\|'([0-9-]+)'/)||[])[1];
const m={};new Function('m',s.slice(a,b).replace(/\blet /g,'var ')+';m.TRACKS=TRACKS;m.PROJECTS=PROJECTS;m.GATES=GATES;')(m);
fs.writeFileSync(process.argv[3],JSON.stringify({defaultStart:cfg,tracks:m.TRACKS,packages:m.PROJECTS,gates:m.GATES},null,1));
console.log(m.TRACKS.length,'tracks',Object.keys(m.PROJECTS).length,'packages',m.GATES.length,'gates; default start',cfg);
