const { chromium } = require("playwright");
const fs=require("fs"),path=require("path");
(async()=>{const b=await chromium.launch();const pages=[];
(function w(d){for(const f of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,f.name);if(f.isDirectory()){if(!/^(decks|img|_next)$/.test(f.name))w(p)}else if(f.name==="index.html"&&/\/(22[89]|23[01])-[^/]*$/.test(d))pages.push("/"+path.relative("out",d)+"/")}})("out");
console.log(pages.join("\n"));
await Promise.all(pages.map(async u=>{const n=u.match(/(\d{3})-/)[1];
 for(const [w,t] of [[1440,"light"],[390,"light"],[1440,"dark"]]){
  const c=await b.newContext({viewport:{width:w,height:900},deviceScaleFactor:1});
  await c.addInitScript(t=>{try{localStorage.setItem("theme",t)}catch{}},t);
  const p=await c.newPage();await p.goto("http://localhost:8766"+u,{waitUntil:"networkidle"});
  await p.waitForFunction(()=>[...document.querySelectorAll("figure.ax-mermaid")].every(e=>e.dataset.rendered),null,{timeout:15000}).catch(()=>console.log("no render",u));
  const f=p.locator("figure.ax-mermaid");for(let i=0;i<await f.count();i++)await f.nth(i).screenshot({path:`/tmp/o/shots/${n}-${w}-${t}-flow${i}.png`});
  if(t==="light"){await p.screenshot({path:`/tmp/o/shots/${n}-${w}-lesson.jpg`,type:"jpeg",quality:70,fullPage:true});
   if(w===1440){const tabs=p.locator('[role=tab]');for(let i=1;i<await tabs.count();i++){try{const id=await tabs.nth(i).getAttribute("id");await tabs.nth(i).click({timeout:5000});await p.waitForTimeout(2500);await p.screenshot({path:`/tmp/o/shots/${n}-${id}.jpg`,type:"jpeg",quality:70,fullPage:true})}catch(e){console.log(n,i,e.message.slice(0,200))}}}}
  await c.close()}}));
await b.close()})();
