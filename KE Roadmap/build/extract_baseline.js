const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
const s=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)][0][1];
const cut=s.indexOf("(function(){\nconst $ = id => document.getElementById(id);");
if(cut<0) throw new Error('cut not found');
const code=s.slice(0,cut)+"\n;module.exports={T,PPH,COMPS,OUTCOMES,PLAN0,START_MS,PAUSE,BUFTOTAL};";
const m={exports:{}};new Function('module',code)(m);
const o=m.exports;
const out={start:new Date(o.START_MS).toISOString().slice(0,10),pause:o.PAUSE,phases:o.PPH,
 workstreams:o.COMPS.map(c=>({id:c.id,name:c.name,short:c.short,what:c.what})),
 outcomes:o.OUTCOMES,
 tasks:o.T.map(t=>({...t,plan:o.PLAN0[t.id]}))};
fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1));
console.log(out.tasks.length,'tasks; keys',Object.keys(o.T[0]).join(','));
console.log(out.tasks.filter(t=>t.ws==='GATE'||t.ws==='BUF').map(t=>t.id+':'+t.ws+':'+(t.name||t.task||'')+' e='+t.plan.e.toFixed(1)).join('\n'));
