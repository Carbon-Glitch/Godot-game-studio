// Browser input -> project state evidence. No gameplay implementation or global timer shim.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';

const EXIT = { passed: 0, failed: 1, skipped: 2, unavailable: 3 };
const sha = text => createHash('sha256').update(text).digest('hex');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, ''));
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const args = {};
for (let i = 2; i < process.argv.length; i++) {
  const key = process.argv[i];
  if (key === '--headed') args.headed = true;
  else if (['--url', '--project', '--scenario', '--report', '--channel'].includes(key) && process.argv[i + 1]) args[key.slice(2)] = process.argv[++i];
  else throw new Error(`Unknown or incomplete option: ${key}`);
}
if (!args.url || !args.scenario || !args.report) throw new Error('Required: --url --scenario --report; optional: --project --channel --headed');
const reportPath = path.resolve(args.report);
if (fs.existsSync(reportPath)) throw new Error(`Report already exists; use a new path: ${reportPath}`);
const report = {
  status: 'unavailable', timestamp: new Date().toISOString(), url: args.url,
  checks: [], samples: [], errors: [], screenshots: [],
  evidence: { input: 'Playwright keyboard/mouse via browser', functional: 'not_measured', visual: 'requires_review', sound: 'not_measured', performance: 'not_measured', fun: 'not_measured' },
};
let browser, page;
const heldKeys = new Set(), heldMouse = new Set();
class Stop extends Error { constructor(status, message) { super(message); this.status = status; } }
const need = (condition, message) => { if (!condition) throw new Stop('failed', message); };
const number = n => typeof n === 'number' && Number.isFinite(n);
const ops = ['eq', 'ne', 'gt', 'gte', 'lt', 'lte', 'approx', 'contains'];
function validate(s) {
  need(['manual', 'realtime'].includes(s.clock), 'scenario.clock must be manual or realtime');
  need(Array.isArray(s.steps), 'scenario.steps must be an array');
  for (const step of s.steps) {
    need(number(step.ms) && step.ms >= 0 && step.ms <= 60000, 'Every step needs ms in [0,60000]');
    need(Object.keys(step).every(k => ['ms','down','up','mouse','click','focus','viewport','assertions','capture'].includes(k)), 'Unknown step field');
    for (const k of ['down','up']) if (step[k]) need(Array.isArray(step[k]) && step[k].every(v=>typeof v==='string'), `${k} must be an array of Playwright key names`);
    if (step.mouse) {
      need(Object.keys(step.mouse).every(k=>['at','down','up'].includes(k)), 'Unknown mouse field');
      if (step.mouse.at) need(step.mouse.at.length===2 && step.mouse.at.every(v=>number(v)&&v>=0&&v<=1), 'mouse.at is normalized [0,1] inside target');
      for (const k of ['down','up']) if (step.mouse[k]) need(Array.isArray(step.mouse[k]) && step.mouse[k].every(v=>['left','right','middle'].includes(v)), 'Invalid mouse buttons');
    }
    if (step.assertions) need(Array.isArray(step.assertions), 'assertions must be an array');
    for (const a of step.assertions || []) {
      need(typeof a.path === 'string' && a.path.length > 0 && ops.includes(a.op) && Object.hasOwn(a,'value'), 'Assertion requires path, supported op, value');
      if (['gt','gte','lt','lte','approx'].includes(a.op)) need(number(a.value), 'Numeric comparison requires numeric value');
      if (a.op==='approx') need(number(a.tolerance) && a.tolerance>=0, 'approx requires nonnegative tolerance');
    }
  }
}
function check(state, a) {
  let actual = state, exists = true;
  for (const key of a.path.split('.')) {
    if (actual===null || typeof actual!=='object' || !Object.hasOwn(actual,key)) { exists=false; break; }
    actual=actual[key];
  }
  let ok=false;
  if (exists) {
    if (a.op==='eq') ok=isDeepStrictEqual(actual,a.value);
    if (a.op==='ne') ok=!isDeepStrictEqual(actual,a.value);
    if (a.op==='contains') ok=typeof actual==='string' && typeof a.value==='string' ? actual.includes(a.value) : Array.isArray(actual) && actual.some(v=>isDeepStrictEqual(v,a.value));
    if (number(actual) && number(a.value)) {
      if(a.op==='gt') ok=actual>a.value;
      if(a.op==='gte') ok=actual>=a.value;
      if(a.op==='lt') ok=actual<a.value;
      if(a.op==='lte') ok=actual<=a.value;
      if(a.op==='approx') ok=Math.abs(actual-a.value)<=a.tolerance;
    }
  }
  return { ...a, exists, actual: exists ? actual : null, passed: ok };
}
async function bounded(promise, ms=10000) {
  let timer;
  try { return await Promise.race([promise, new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('Project hook timed out')),ms);})]); }
  finally { clearTimeout(timer); }
}
async function snapshot() {
  return bounded(page.evaluate(async()=>{
    const raw = typeof window.__studio?.snapshot==='function' ? await window.__studio.snapshot() : await window.render_game_to_text();
    const state = typeof raw==='string' ? JSON.parse(raw) : raw;
    if (!state || typeof state!=='object' || Array.isArray(state)) throw new Error('Snapshot must return a JSON object');
    return JSON.parse(JSON.stringify(state));
  }));
}
async function capture(label) {
  const file=reportPath.replace(/\.json$/i,'')+`.${label}.png`;
  await page.screenshot({path:file,timeout:10000});
  report.screenshots.push(file);
}
try {
  const url=new URL(args.url);
  need(['http:','https:'].includes(url.protocol),'Serve the game over HTTP(S)');
  const raw=fs.readFileSync(args.scenario); const scenario=read(args.scenario);
  validate(scenario);
  report.scenario=scenario; report.scenario_sha256=sha(raw); report.clock=scenario.clock;
  if (!scenario.steps.some(s=>s.assertions?.length)) throw new Stop('skipped','Zero assertions; no functional pass claimed');
  const project=path.resolve(args.project||process.cwd());
  const require=createRequire(path.join(project,'package.json'));
  let playwright;
  try { playwright=require(process.env.PLAYWRIGHT_MODULE_PATH||'playwright'); }
  catch(e) { throw new Stop('unavailable',`Playwright unavailable; use project dependency or PLAYWRIGHT_MODULE_PATH. ${e.message}`); }
  const fingerprints={};
  for(const file of ['package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','index.html']) {
    const target=path.join(project,file); if(fs.existsSync(target)) fingerprints[file]=sha(fs.readFileSync(target));
  }
  report.project={path:project,fingerprints,note:'Entry/lock fingerprints only; preserve matching source/build separately'};
  try { browser=await playwright.chromium.launch({headless:!args.headed,...(args.channel?{channel:args.channel}:{})}); }
  catch(e) { throw new Stop('unavailable',`Browser could not launch: ${e.message}`); }
  report.browser={version:browser.version(),channel:args.channel||'chromium',headless:!args.headed};
  page=await browser.newPage({viewport:scenario.viewport||{width:960,height:640},deviceScaleFactor:scenario.deviceScaleFactor||1});
  page.setDefaultTimeout(10000);
  page.on('pageerror',error=>report.errors.push({type:'pageerror',message:error.message}));
  page.on('console',msg=>{if(msg.type()==='error')report.errors.push({type:'console',message:msg.text()});});
  page.on('requestfailed',req=>report.errors.push({type:'requestfailed',url:req.url(),message:req.failure()?.errorText}));
  page.on('response',res=>{if(res.status()>=400)report.errors.push({type:'http',status:res.status(),url:res.url()});});
  fs.mkdirSync(path.dirname(reportPath),{recursive:true});
  await page.goto(args.url,{waitUntil:'load'});
  try {
    await page.waitForFunction(()=>typeof window.__studio?.snapshot==='function'||typeof window.render_game_to_text==='function',null,{polling:50,timeout:5000});
  } catch { throw new Stop('skipped','No state adapter; ordinary browser playtest still possible'); }
  if (scenario.clock==='manual') {
    const ready=await page.evaluate(()=>window.__studio?.clock==='manual' && typeof window.__studio?.advance==='function');
    if(!ready) throw new Stop('skipped','Manual clock adapter missing; no fallback to a second loop');
  }
  const before=await snapshot();
  if(scenario.clock==='manual') {
    await sleep(100);
    need(isDeepStrictEqual(before,await snapshot()),'Snapshot changed while manual clock idle; stop automatic simulation or remove wall-clock/visual fields from functional snapshot');
  }
  report.samples.push({step:-1,state:before});
  if(scenario.target) await page.locator(scenario.target).focus();
  let elapsed=0;
  for(let i=0;i<scenario.steps.length;i++) {
    const step=scenario.steps[i];
    if(step.viewport) await page.setViewportSize(step.viewport);
    if(step.focus) await page.locator(step.focus).focus();
    if(step.click) await page.locator(step.click).click();
    for(const key of step.up||[]) { await page.keyboard.up(key); heldKeys.delete(key); }
    for(const key of step.down||[]) { await page.keyboard.down(key); heldKeys.add(key); }
    if(step.mouse?.at) {
      need(!!scenario.target,'mouse.at needs scenario.target');
      const box=await page.locator(scenario.target).boundingBox(); need(!!box,'Input target has no visible bounds');
      await page.mouse.move(box.x+box.width*step.mouse.at[0],box.y+box.height*step.mouse.at[1]);
    }
    for(const button of step.mouse?.up||[]) { await page.mouse.up({button});heldMouse.delete(button); }
    for(const button of step.mouse?.down||[]) { await page.mouse.down({button});heldMouse.add(button); }
    if(scenario.clock==='manual') await bounded(page.evaluate(ms=>window.__studio.advance(ms),step.ms));
    else await sleep(step.ms);
    elapsed+=step.ms;
    const state=await snapshot(); report.samples.push({step:i,requested_elapsed_ms:elapsed,state});
    for(const a of step.assertions||[]) report.checks.push({step:i,...check(state,a)});
    if(step.capture) await capture(`step-${i}`);
  }
  await capture('final');
  report.status=report.errors.length||report.checks.some(c=>!c.passed)?'failed':'passed';
  report.evidence.functional=report.status;
} catch(e) {
  report.status=e.status||'failed';report.reason=e.message;
  if(page) { try { await capture('stopped'); } catch {} }
} finally {
  if(page && !page.isClosed()) {
    for(const key of heldKeys) { try { await page.keyboard.up(key); } catch {} }
    for(const button of heldMouse) { try { await page.mouse.up({button}); } catch {} }
  }
  if(browser) await browser.close();
  if(report.errors.length) report.status='failed';
  fs.mkdirSync(path.dirname(reportPath),{recursive:true});
  fs.writeFileSync(reportPath,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,checks:report.checks.length,errors:report.errors.length,report:reportPath,reason:report.reason}));
  process.exitCode=EXIT[report.status];
}
