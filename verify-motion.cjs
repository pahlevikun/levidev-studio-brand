const {chromium}=require('/Users/farhan.pahlevi/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url');
(async()=>{
const base=__dirname;
const browser=await chromium.launch({headless:true,channel:'chrome'});
try{
const page=await browser.newPage({viewport:{width:512,height:512},reducedMotion:'no-preference'});
const products=fs.readdirSync(base).filter(n=>fs.existsSync(path.join(base,n,'assets/brand.json')));
assert.equal(products.length,25);
let checked=0;
for(const name of [...products,'levidev']){
for(const theme of ['','themes/light/','themes/dark/']){
for(const file of ['icon-animated.svg','logo-animated.svg','mark-animated.svg','kit/lockup-animated.svg']){
const target=path.join(base,name,'assets',theme,file);
await page.emulateMedia({reducedMotion:'no-preference'});
await page.goto(pathToFileURL(target).href);
const result=await page.evaluate(()=>{
 const animations=document.getAnimations();
 const sample=t=>{animations.forEach(a=>{a.pause();a.currentTime=t});return animations.map(a=>{let c=getComputedStyle(a.effect.target);return [c.transform,c.opacity,c.strokeDashoffset,c.fill].join('|')}).join('~')};
 const initial=sample(0);
 return {count:animations.length,moves:[400,800,1200,1600,2200].some(t=>sample(t)!==initial)};
});
assert(result.count>0&&result.moves,'No visible animation in '+target);
await page.emulateMedia({reducedMotion:'reduce'});
assert.equal(await page.evaluate(()=>document.getAnimations().length),0,'Reduced motion ignored in '+target);
checked++;
}
}
}
console.log(checked+' animated SVGs move and respect reduced motion');
// Exercise the gallery's actual image switching, not just the SVG documents.
const catalog=pathToFileURL(path.join(base,'index.html')).href;
const views=[catalog,pathToFileURL(path.join(base,'icon-themes.html')).href,pathToFileURL(path.join(base,'levidev/assets/kit/presentation-board.html')).href,...products.map(n=>pathToFileURL(path.join(base,n,'assets/kit/presentation-board.html')).href)];
const loaded=async()=>{
 await page.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>{}))));
 assert(await page.evaluate(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0)),page.url());
};
for(const target of views){
 await page.goto(target);await loaded();
 for(const width of [1280,375]){
  await page.setViewportSize({width,height:900});
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow '+target);
 }
 if(await page.locator('[data-theme-toggle]').count()){
  await page.locator('[data-theme-toggle]').click();await loaded();
  assert(await page.evaluate(()=>[...document.images].every(i=>i.src.includes('/assets/themes/'))));
 }
 await page.locator('button[aria-pressed]').click();await loaded();
 assert(await page.evaluate(()=>[...document.querySelectorAll('[data-motion]')].every(i=>!i.src.includes('-animated'))),'Pause failed '+target);
 await page.locator('button[aria-pressed]').click();await loaded();
 assert(await page.evaluate(()=>[...document.querySelectorAll('[data-motion]')].every(i=>i.src.includes('-animated'))),'Resume failed '+target);
}
console.log(views.length+' pages passed image, theme, playback and responsive checks');
await page.goto(catalog);await page.emulateMedia({reducedMotion:'reduce'});await page.setViewportSize({width:1440,height:1050});await loaded();
if(await page.evaluate(()=>document.documentElement.dataset.theme!=='dark'))await page.locator('[data-theme-toggle]').click();await loaded();
await page.screenshot({path:path.join(base,'catalog-dark-review.png')});
fs.writeFileSync(path.join(base,'motion-verification.json'),JSON.stringify({products:25,studio:true,animatedSVGs:checked,pages:views.length,checks:['browser animation sampling','reduced motion','decoded image loading','theme switching','pause and resume','375px and 1280px overflow']},null,2));
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
