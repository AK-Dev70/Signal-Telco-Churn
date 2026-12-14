// Smoke-test the embedded script without a browser or third-party packages.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../Dashboard.html','utf8');
const data=html.match(/type="application\/json">([\s\S]*?)<\/script>/)[1];
const state=JSON.parse(data),dom={};
function item(id){
 if(!dom[id])dom[id]={innerHTML:'',value:'',options:[],checkValidity(){return true}};
 return dom[id];
}
item('data').textContent=data;
item('nav').children=Array.from({length:5},()=>({setAttribute(){}}));
Object.entries({capacity:10,prevent:10,cost:3,breakdown:'Contract',grouping:'Contract',set:'results'}).forEach(([k,v])=>item(k).value=v);
for(const [k,c] of Object.entries(state.lr.cat))item('f'+k).options=Object.keys(c).map(value=>({value}));
const ctx=vm.createContext({document:{getElementById:item},window:{scrollTo(){}}});
const run=s=>vm.runInContext(s,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
for(let i=0;i<5;i++){run('show('+i+')');assert.equal(item('p'+i).hidden,false)}
assert.match(item('score').innerHTML,/73.8%/);
assert.match(item('planText').innerHTML,/104 of 374/);
assert.match(item('heat').innerHTML,/55.2%/);
assert.match(item('summary').innerHTML,/7,043/);
item('capacity').value=100;run('plan()');assert.match(item('planText').innerHTML,/374 of 374/);
item('set').value='validation';run('comparison()');assert.match(item('conf').innerHTML,/267/);
for(const key of new Set(state.groups.map(g=>g.field))){
 item('grouping').value=key;run('detail()');assert.match(item('detail').innerHTML,/<td>/);
}
item('fInternetService').value='No';run('predict()');assert.equal(item('fTechSupport').value,'No internet service');
item('fInternetService').value='DSL';run('predict()');assert.equal(item('fTechSupport').value,'No');
const [head,...rows]=fs.readFileSync(__dirname+'/../examples/profiles.csv','utf8').trim().split(/\r?\n/);
const expected=[.73757824,.01155573,.13972773];
rows.forEach((row,i)=>{
 const vals=row.split(',');
 ctx.sample=Object.fromEntries(head.split(',').map((k,j)=>[k,vals[j]]));
 assert.ok(Math.abs(run('probability(sample)')-expected[i])<1e-6);
});
console.log('Dashboard logic passed. Three sample probabilities match the Python reference.');
