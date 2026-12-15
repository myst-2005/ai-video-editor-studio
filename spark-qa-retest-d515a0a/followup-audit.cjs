const { chromium } = require('C:/Users/muham/.claude/skills/launch-video/engine/node_modules/playwright-core');
const url = `http://127.0.0.1:${process.env.PORT}`;
const log = (step,data) => console.log(JSON.stringify({step,data}));
async function run() {
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-proxy-server']});
  try {
    const [tc,ac,bc]=await Promise.all([[1440,900],[1280,800],[320,720]].map(([width,height])=>browser.newContext({viewport:{width,height}})));
    for(const context of [tc,ac,bc]) await context.route('https://**/*',r=>r.abort());
    const [t,a,b]=await Promise.all([tc.newPage(),ac.newPage(),bc.newPage()]);
    for(const p of [t,a,b])p.setDefaultTimeout(8000);
    await t.goto(url+'/teacher');await t.getByRole('button',{name:'Open sign-up form'}).click();
    await t.fill('#aName','QA Teacher');await t.fill('#aEmail',`qa-${Date.now()}@example.test`);await t.fill('#aPass','Spark-QA-test-2026');await t.click('#authSubmit');
    async function join(p,pin,name){await p.goto(url+'/play?pin='+pin);await p.fill('#name',name);await p.getByRole('button',{name:'Join game'}).click();await p.locator('#sWait').waitFor();}
    const sample=t.getByRole('button',{name:/Create game room for: AI Basics/});
    await sample.click(); const pin=await t.innerText('#lobbyPin');await join(a,pin,'QA-A');
    await t.reload();await t.locator('#vLobby').waitFor();log('teacher refresh in lobby',{pin:await t.innerText('#lobbyPin'),count:await t.innerText('#pCount')});
    await t.click('#startGame');await a.locator('#sReady').waitFor();await t.reload();await t.waitForTimeout(350);log('host refresh during countdown',{ready:await t.locator('#vReady').isVisible(),library:await t.locator('#vLibrary').isVisible()});await t.locator('#vQuestion').waitFor();
    await a.locator('#answers button').nth(1).waitFor();await a.keyboard.press('B');await a.locator('#sLocked').waitFor();
    await tc.setOffline(true);await t.locator('#conn.show').waitFor();await tc.setOffline(false);await t.locator('#conn.show').waitFor({state:'detached'});
    await t.click('#skipQ');await t.locator('#vReveal').waitFor({timeout:2200});await a.locator('#sResult').waitFor({timeout:2200});log('host offline-online without reload',{revealed:await t.locator('#vReveal').isVisible(),studentResult:await a.locator('#sResult').isVisible()});
    log('legacy sample scored',{prompt:await t.innerText('#rText'),result:await a.innerText('#rPoints')});
    await join(b,pin,'QA-B');log('late join during reveal',{message:await b.innerText('#waitMsg'),resultVisible:await b.locator('#sResult').isVisible()});
    await t.click('#toBoard');await t.click('#nextQ');await b.locator('#sQuestion').waitFor();log('late join advances',{round:await b.innerText('#qNum'),question:await b.innerText('#qText')});
    const tt=await tc.newPage();await tt.goto(url+'/teacher');await tt.click('[data-new-activity=cloud]');await tt.fill('#quizTitle','QA Cloud Frequency');await tt.fill('#q0','Name a flower');await tt.click('#saveQuiz');await tt.getByRole('button',{name:'Create game room for: QA Cloud Frequency',exact:true}).click();
    const cloudPin=await tt.innerText('#lobbyPin');const cc=await browser.newContext({viewport:{width:390,height:844}});await cc.route('https://**/*',r=>r.abort());const c=await cc.newPage();
    await Promise.all([join(a,cloudPin,'QA-A'),join(b,cloudPin,'QA-B'),join(c,cloudPin,'QA-C')]);
    await tt.click('#startGame');await a.locator('#cloudWord').waitFor();await a.click('#cloudForm button');log('blank cloud response',{valid:await a.locator('#cloudWord').evaluate(el=>el.validity.valid),count:await tt.innerText('#ansCount')});
    const focusStyle=()=>a.evaluate(()=>({id:document.activeElement.id,action:document.activeElement.innerText,outline:getComputedStyle(document.activeElement).outlineColor,background:getComputedStyle(document.querySelector('#sQuestion')).backgroundColor,visible:document.activeElement.matches(':focus-visible')}));
    await a.locator('#cloudWord').focus();const input=await focusStyle();await a.keyboard.press('Tab');log('word cloud dark focus',{input,button:await focusStyle()});
    for(const [p,word] of [[a,'Rose'],[b,'rose'],[c,'Lily']]){await p.fill('#cloudWord',word);await p.click('#cloudForm button');await p.locator('#sLocked').waitFor();}
    await tt.click('#skipQ');await b.locator('#sCloud').waitFor();const render=p=>p.locator('.cloud-word:visible').evaluateAll(nodes=>nodes.map(n=>({text:n.innerText,fontSize:getComputedStyle(n).fontSize})));
    log('repeated word sizing',{host:await render(tt),student:await render(b)});
  } finally {await browser.close();}
}
run().catch(e=>{console.error(e.stack);process.exitCode=1;});
