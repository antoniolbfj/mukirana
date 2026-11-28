// Oráculo independente com BigInt no Node: o Apps Script usa aritmética inteira limitada.
const assert=require('node:assert/strict'),vm=require('node:vm'),{ctx}=require('./lancamentos-v3-gateway.cjs'),H=vm.runInContext('LancamentosNovo_',ctx);let checks=0;
function exact(total,weights){const sum=weights.reduce((a,b)=>a+b,0n),parts=weights.map((w,i)=>({id:String(i),cents:total*w/sum,remainder:total*w%sum})),rank=[...parts].sort((a,b)=>a.remainder===b.remainder?Number(a.id)-Number(b.id):a.remainder>b.remainder?-1:1);let rest=total-parts.reduce((a,b)=>a+b.cents,0n);for(let i=0;rest>0n;i++,rest--)rank[i].cents++;return parts.map(p=>({id:p.id,cents:String(p.cents)}));}
const cases=[[1n,[0n,1n]],[1n,[1n,1n]],[3335n,[0n,10001n]],[3333n,[1n,6665n]],[33333333333335n,[0n,33333333333333n,66666666666666n]],[99999999999998n,[1n,99999999999998n]]];
let seed=1234567;for(let i=0;i<200;i++){seed=(seed*48271)%2147483647;const w=[BigInt(seed)*20000n,BigInt(seed%100003)*100000n, i%3===0?0n:BigInt(i+1)],sum=w.reduce((a,b)=>a+b,0n);cases.push([sum/BigInt(i%7+1),w]);}
for(const [total,weights] of cases){const got=H.portions(Number(total),weights.map((w,i)=>({id:String(i),cents:String(w)})));assert.deepEqual(JSON.parse(JSON.stringify(got)),exact(total,weights));checks++;}
assert.throws(()=>H.portions(1,[{id:'a',cents:'0'},{id:'b',cents:'0'}]));checks++;
console.log(JSON.stringify({checks,result:'PASS',coverage:'independent exact rational oracle; zero shares; fractions; tiny cents; deterministic ties; maximum supported monetary values; no unsafe product'}));
