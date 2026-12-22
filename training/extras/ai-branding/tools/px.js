// px16: draw each svg at 16px and 32px exactly as a browser does
const { chromium } = require('playwright');const fs=require('fs');
(async()=>{const A=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:64,height:64}});
for(const n of ['v1-lockup','v1-icon','v4-icon','v5-icon','v10-icon','v11-icon','v10-symbol'])for(const s of [16,32]){
await p.setContent(`<body style="margin:0;background:#fff"><img style="width:${s}px;height:${s}px;display:block" src="data:image/svg+xml;base64,${fs.readFileSync(A+'/'+n+'.svg').toString('base64')}">`);await p.waitForTimeout(80);
await p.screenshot({path:`${A}/px${s}-${n}.png`,clip:{x:0,y:0,width:s,height:s}})}await b.close()})()
