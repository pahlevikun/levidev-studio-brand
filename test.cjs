const {chromium}=require('/Users/farhan.pahlevi/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert=require('assert'),url=require('url');
(async()=>{
const b=await chromium.launch({headless:true,channel:'chrome'});
try{
const page=await b.newPage();
await page.goto(url.pathToFileURL(process.cwd()+'/index.html').href);
const urls=await page.locator('article a:first-child').evaluateAll(a=>[...new Set(a.map(x=>x.href))]);
assert.equal(urls.length,25);
for(const target of [page.url(),...urls]){
 await page.goto(target);
 await page.evaluate(()=>document.fonts.ready);
 assert(await page.evaluate(()=>document.fonts.check('700 24px Lekuk')&&[...document.images].every(i=>i.naturalWidth>0)),target);
 for(let width of [1280,375]){
 await page.setViewportSize({width,height:800});
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),target);
 }
 await page.locator('button').click();
 assert(await page.evaluate(()=>[...document.images].every(i=>!i.src.includes('animated'))));
 await page.locator('button').click();
}
console.log('26 pages OK')
} finally {await b.close()}
})()
