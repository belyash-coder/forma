const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require('node:path').join(__dirname, '../index.html'), 'utf8');
const detection = html.match(/const serverMode=[^;]+;/)[0];
for (const [protocol, marker, expected] of [['https:', 'server', true], ['https:', 'demo', false], ['http:', 'server', false]]) {
  const result = vm.runInNewContext(detection+'serverMode', {
    location:{protocol,hostname:'test.example'},document:{querySelector:()=>({content:marker})}
  });
  assert.equal(result,expected);
}
const cost = html.slice(html.indexOf('function usageCost('), html.indexOf('async function loadAiUsage('));
const cards = html.slice(html.indexOf('function aiBalanceCard()'), html.indexOf('function aiSettings()'));
const ctx = {
  serverProvider:'proxyapi', aiProviderName:x=>x==='proxyapi'?'ProxyAPI':'OpenRouter',
  aiBalanceLoading:false,
  aiBalanceResult:{status:'ok',provider:'proxyapi',currency:'RUB',scope:'account',remaining:123.45},
  usageResult:{start:'2026-12-01',end:'2026-12-25',rows:[
    {task:'chat',provider:'openrouter',currency:'USD',model:'test/model',requests:1,priced:1,cost:.02,input_tokens:100,output_tokens:25},
    {task:'chat',provider:'proxyapi',currency:'RUB',model:'test/model',requests:1,priced:1,cost:.142,input_tokens:737,output_tokens:189}
  ]},
  usagePending:false, usageError:'', usagePeriod:'month',
  aiUsagePeriods:[['month','Месяц']],aiUsageTasks:{chat:'Чат'},
  dateLabel:x=>x,calendarDate:x=>x,esc:x=>String(x),nf:x=>String(x)
};
vm.createContext(ctx);
vm.runInContext(cost+'\n'+cards,ctx);
const render=vm.runInContext('aiUsage()',ctx);
assert.match(render,/0,142\s*₽/);
assert.match(render,/0,02\s*\$/);
assert.doesNotMatch(render,/0,162/);
assert.match(render,/OpenRouter · test\/model/);
assert.match(render,/ProxyAPI · test\/model/);
assert.match(vm.runInContext('aiBalanceCard()',ctx),/123,45\s*₽/);
ctx.aiBalanceResult.scope='key_budget';
assert.match(vm.runInContext('aiBalanceCard()',ctx),/не общий баланс/);
ctx.aiBalanceResult={provider:'openrouter',currency:'USD',status:'ok',remaining:10.53,scope:'account'};
assert.match(vm.runInContext('aiBalanceCard()',ctx),/10,53\s*\$/);
ctx.aiBalanceResult={provider:'proxyapi',currency:'RUB',status:'key_denied'};
assert.match(vm.runInContext('aiBalanceCard()',ctx),/Разреши запрос баланса/);
console.log('Mixed-currency and provider UI rendering: passed');
