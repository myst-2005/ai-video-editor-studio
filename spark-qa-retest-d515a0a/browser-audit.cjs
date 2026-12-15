const { chromium } = require('C:/Users/muham/.claude/skills/launch-video/engine/node_modules/playwright-core');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const root = `http://127.0.0.1:${process.env.PORT || 38428}`;
const domain = 'https://spark.myst.international';
const log = (step, data) => console.log(JSON.stringify({step,data}));
const loc = (p, s) => p.locator(s);
const text = (p, s) => loc(p,s).innerText();
const click = (p,s) => loc(p,s).click();
const visible = (p,s) => loc(p,s).waitFor({state:'visible'});
const read = (p,s) => loc(p,s).getAttribute('src');
const shot = (p,n) => p.screenshot({path:`evidence/${n}.png`,fullPage:true,animations:'disabled'});
const focus = p => p.evaluate(() => ({id:document.activeElement.id,tag:document.activeElement.tagName}));
const dimensions = p => p.evaluate(() => ({viewport:innerWidth, document:document.documentElement.scrollWidth}));
const join = async (p,url,pin,name) => { await p.goto(url); if (pin) await loc(p,'#pin').fill(pin); await loc(p,'#name').fill(name); await p.getByRole('button',{name:'Join game'}).click(); await loc(p,'#meScore').waitFor(); };
const start = async (t,a,b) => { await click(t,'#startGame'); await Promise.all([visible(t,'#vReady'),visible(a,'#sReady')]); const ready=await text(t,'#readyCount'); await Promise.all([visible(t,'#vQuestion'),visible(a,'#sQuestion'),...(b?[visible(b,'#sQuestion')]:[])]); return ready; };
const cloudInput = async (p, word, double=false) => { await loc(p,'#cloudWord').fill(word); const button=loc(p,'#cloudForm button'); double ? await button.dblclick() : await button.click(); await visible(p,'#sLocked'); };
const board = async t => { await click(t,'#toBoard'); await visible(t,'#vBoard'); await t.waitForTimeout(1300); return text(t,'#rBoard'); };
const decodeQr = () => execFileSync('python',['-c','import cv2; im=cv2.imread("evidence/qr.png"); im=cv2.copyMakeBorder(im,20,20,20,20,cv2.BORDER_CONSTANT,value=(255,255,255)); print(cv2.QRCodeDetector().detectAndDecode(im)[0])'],{encoding:'utf8'}).trim();
const measure = p => p.evaluate(() => [...document.querySelectorAll('h1,h2,.muted,.lbl,.pill,button,input')].filter(e=>e.checkVisibility() && e.getBoundingClientRect().width && (e.innerText||e.placeholder)).slice(0,40).map(e=>{const s=getComputedStyle(e);return [(e.innerText||e.placeholder).trim().slice(0,50), s.color,s.backgroundColor,s.fontSize]}));
async function main(){
  fs.mkdirSync('evidence',{recursive:true});
  const browser = await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--no-proxy-server']});
  try {
    const tc=await browser.newContext({viewport:{width:1440,height:900},colorScheme:'dark',permissions:['clipboard-read','clipboard-write']});
    const ac=await browser.newContext({viewport:{width:1280,height:800},colorScheme:'dark'});
    const bc=await browser.newContext({viewport:{width:320,height:720},isMobile:true,hasTouch:true,colorScheme:'dark'});
    // Send generated invite navigations to the local copy. No requests reach production.
    for (const c of [tc,ac,bc]) { await c.route('https://**/*',r=>r.abort()); await c.route(`${domain}/**`,async route=>{ const url=new URL(route.request().url()); await route.fulfill({status:302,headers:{location:root+url.pathname+url.search}}); }); }
    const [t,a,b]=await Promise.all([tc.newPage(),ac.newPage(),bc.newPage()]);
    const answerFrames=[];
    for(const [index,p] of [t,a,b].entries()){p.setDefaultTimeout(8000);p.on('pageerror',e=>log('page error',e.message));p.on('websocket',ws=>ws.on('framesent',({payload})=>{const match=String(payload).match(/\["player:answer",(\d)\]/);if(match)answerFrames.push({index,choice:+match[1],at:Date.now()});}));}
    await t.goto(`${root}/teacher`);
    await t.getByRole('button',{name:'Open sign-up form'}).click();
    const qs=Date.now();
    await loc(t,'#aName').fill('QA Teacher'); await loc(t,'#aEmail').fill(`qa${qs}@example.test`); await loc(t,'#aPass').fill('Spark-QA-test-2026'); await click(t,'#authSubmit');
    await visible(t,'[data-new-activity=cloud]');
    const header={'x-teacher':await t.evaluate(()=>localStorage.getItem('x-teacher'))};
    const create=async body=>{const r=await tc.request.post(`${root}/api/quizzes`,{headers:header,data:body}); assert.equal(r.status(),200);return r.json();};
    const apiGet=async id=>(await tc.request.get(`${root}/api/quizzes${id?`/${id}`:''}`,{headers:header})).json();
    const edit=async title=>t.getByRole('button',{name:`Edit activity: ${title}`,exact:true}).click();
    const host=async title=>{await t.getByRole('button',{name:`Create game room for: ${title}`,exact:true}).click();await visible(t,'#vLobby');return text(t,'#lobbyPin');};
    const back=async()=>{await t.goto(`${root}/teacher`);await visible(t,'#vLibrary');};
    const close=async()=>{await click(t,'#endGame');await click(t,'#confirmAct');await visible(t,'#vLibrary');};
    if (!process.env.QA_QUIZZES_ONLY) {
    log('library word cloud wording',await text(t,'[data-new-activity=cloud]'));
    await loc(t,'[data-new-activity=cloud]').focus(); await t.keyboard.press('Enter');
    log('cloud editor',{summary:await text(t,'#edSummary'),cards:await loc(t,'.qcard').count(),addVisible:await loc(t,'#addQ').isVisible(),upVisible:await loc(t,'[data-up]').isVisible(),removeVisible:await loc(t,'[data-rm]').isVisible(),focus:await focus(t)});
    await loc(t,'#quizTitle').fill('QA standalone'); await loc(t,'#q0').fill('Cloud prompt one');
    await click(t,'#addQ');await loc(t,'#q1').fill('Cloud prompt two');await click(t,'#addQ');await loc(t,'#q2').fill('Cloud prompt three');
    await t.getByRole('button',{name:'Move prompt 3 up'}).click();await t.getByRole('button',{name:'Move prompt 2 up'}).click();await shot(t,'01-editor-three-prompts');
    await click(t,'#saveQuiz');await edit('QA standalone');await visible(t,'#q2');const readPrompts=()=>loc(t,'.qcard textarea').evaluateAll(els=>els.map(e=>e.value)); assert.deepEqual(await readPrompts(),['Cloud prompt three','Cloud prompt one','Cloud prompt two']);log('reopened reordered prompts',await readPrompts());
    await loc(t,'#q1').fill('Cloud prompt one edited');await click(t,'#saveQuiz');await edit('QA standalone');await visible(t,'#q2');assert.deepEqual(await readPrompts(),['Cloud prompt three','Cloud prompt one edited','Cloud prompt two']);log('reopened edited prompts',await readPrompts());await click(t,'#edBack');
    const prompts=['Cloud prompt one','Cloud prompt two','Cloud prompt three'].map(text=>({text,mode:'cloud',options:[]}));
    const standalone=(await apiGet()).find(x=>x.title==='QA standalone');
    const createdCloud=await create({title:'QA standalone API POST',activityMode:'cloud',questions:prompts});
    const updated=[...prompts].reverse();const update=await tc.request.put(`${root}/api/quizzes/${createdCloud.id}`,{headers:header,data:{title:'QA standalone API POST',activityMode:'cloud',questions:updated}});
    const get=(await apiGet(createdCloud.id)).questions.map(q=>q.text);assert.deepEqual(get,updated.map(q=>q.text));const saved=JSON.parse(fs.readFileSync('qa-data/quizzes.json')).find(x=>x.id===standalone.id).questions.map(q=>q.text);assert.equal(saved.length,3);
    log('cloud API and persistence',{putStatus:update.status(),put:(await update.json()).questions.map(q=>q.text),post:createdCloud.questions.map(q=>q.text),get,uiSavedFile:saved});
    const pin=await host('QA standalone');await click(t,'#copyLink');const invite=await t.evaluate(()=>navigator.clipboard.readText());
    const qrSrc=await read(t,'#qr'); const qrPayload=new URL(qrSrc,root).searchParams.get('url'); assert.equal(qrPayload,`${domain}/play?pin=${pin}`);assert.ok(invite.includes(qrPayload));
    await loc(t,'#qr').evaluate(img=>img.decode()); await loc(t,'#qr').screenshot({path:'evidence/qr.png',scale:'css'});
    const decoded=decodeQr(); assert.equal(decoded,qrPayload);
    await join(a,`${root}/play`,pin,'QA-A'); await join(b,invite.match(/https:\/\/\S+\?pin=\d+/)[0],null,'QA-B');await shot(t,'02-lobby-custom-domain');
    log('joins and invite',{pin,host:await text(t,'#joinHost'),invite,qrPayload,joined:await text(t,'#pCount'),mobile:await dimensions(b),mobileStyles:await measure(b)});
    log('cloud ready',await start(t,a,b)); await shot(b,'03-mobile-cloud-input');
    await loc(a,'#cloudWord').fill('   '); await click(a,'#cloudForm button'); log('whitespace response',{feedback:await text(a,'#answerStatus'),hostCount:await text(t,'#ansCount')});
    await cloudInput(a,'<b>QA literal</b>',true);await cloudInput(b,'Orchid');
    log('before teacher reveal',{count:await text(t,'#ansCount'),wordOnSharedQuestion:(await text(t,'#vQuestion')).includes('Orchid'),a:await text(a,'#lockedPick'),b:await text(b,'#lockedPick'),bFocus:await focus(b)});
    await t.reload();await visible(t,'#vQuestion');log('teacher refresh in cloud question',{count:await text(t,'#ansCount'),label:await text(t,'#qNum')});
    await a.reload();await visible(a,'#sLocked');log('student refresh after cloud answer',{locked:await text(a,'#sLocked'),pick:await text(a,'#lockedPick')});
    await click(t,'#skipQ');await Promise.all([visible(t,'#vReveal'),visible(a,'#sCloud'),visible(b,'#sCloud')]);
    const axClient=await bc.newCDPSession(b); const ax=await axClient.send('Accessibility.getFullAXTree');
    log('cloud reveal',{t:await text(t,'#vReveal'),b:await text(b,'#sCloud'),bMarkupCount:await loc(b,'#studentCloud span b').count(),bFocus:await focus(b),role:await loc(b,'#sCloud').getAttribute('role'),live:await loc(b,'#sCloud').getAttribute('aria-live'),accessibility:ax.nodes.filter(n=>/Class word cloud|Orchid|QA literal/.test(n.name?.value)).map(n=>({role:n.role.value,name:n.name.value})),mobile:await dimensions(b)});await shot(b,'04-mobile-cloud-reveal');
    const later=[['Birch','Cedar'],['Dahlia','Elm']];let prior=['QA literal','Orchid'];
    log('standalone reveal 1',{advance:await text(t,'#toBoard')});
    for(const [i,words] of later.entries()){
      await click(t,'#toBoard');await Promise.all([visible(a,'#sQuestion'),visible(b,'#sQuestion')]);assert.equal(await text(a,'#qText'),saved[i+1]);
      await cloudInput(a,words[0]);await cloudInput(b,words[1]);await click(t,'#skipQ');await Promise.all([visible(t,'#vReveal'),visible(a,'#sCloud'),visible(b,'#sCloud')]);
      for (const [p,selector] of [[t,'#revealAnswers'],[a,'#studentCloud'],[b,'#studentCloud']]) {const result=await text(p,selector);for(const word of words)assert.ok(result.includes(word));for(const word of prior)assert.ok(!result.includes(word));}
      prior.push(...words);log('standalone reveal '+(i+2),{label:await text(t,'#rNum'),prompt:await text(t,'#rText'),teacher:await text(t,'#revealAnswers'),desktop:await text(a,'#studentCloud'),mobile:await text(b,'#studentCloud'),advance:await text(t,'#toBoard')});
    }
    await click(t,'#toBoard');await Promise.all([visible(t,'#vCloudDone'),visible(a,'#sCloudDone'),visible(b,'#sCloudDone')]);assert.equal(await loc(t,'#vBoard').isVisible(),false);assert.equal(await loc(b,'#sFinal').isVisible(),false);log('cloud unranked final',{student:await text(b,'#sCloudDone'),teacher:await text(t,'#vCloudDone'),focus:await focus(b)});await shot(t,'05-cloud-complete');
    await create({title:'QA legacy cloud prompts',questions:prompts});
    await create({title:'QA legacy mixed',questions:[...prompts.slice(0,1),{text:'Legacy timed',time:10,options:['Yes','No'],correct:0}]});
    await back();await edit('QA legacy mixed');log('legacy mixed edit',{mode:await loc(t,'#m0').inputValue(),modeVisible:await loc(t,'#m0').isVisible(),rounds:await loc(t,'.qcard').count()});await click(t,'#edBack');
    const cp=await host('QA legacy cloud prompts');await loc(t,'#qr').evaluate(img=>img.decode());await loc(t,'#qr').screenshot({path:'evidence/qr.png',scale:'css'});const qrJoin=decodeQr();assert.equal(qrJoin,`${domain}/play?pin=${cp}`);await join(a,`${root}/play`,cp,'QA-A');await join(b,qrJoin,null,'QA-B');log('QR decoded join',{qrJoin,confirmation:await text(b,'#waitTitle')});await start(t,a,b);
    const roundWords=[['Alpha','alpha'],['Beta','Gamma'],['Delta','Epsilon']];
    for(const [i,words] of roundWords.entries()){
      await Promise.all([cloudInput(a,words[0]),cloudInput(b,words[1])]);await click(t,'#skipQ');await visible(a,'#sCloud');
      const current=await text(a,'#studentCloud'); for(const word of words) assert.ok(current.toLowerCase().includes(word.toLowerCase())); for(const earlier of roundWords.slice(0,i).flat()) assert.ok(!current.toLowerCase().includes(earlier.toLowerCase()));
      log('legacy cloud isolation',{i:i+1,teacher:await text(t,'#revealAnswers'),student:current,action:await text(t,'#toBoard')});await board(t);await click(t,'#nextQ');if(i<2) await visible(a,'#sQuestion');
    }
    await visible(t,'#vFinal');await back();
    }
    const legacy=(await apiGet()).find(x=>x.title.startsWith('AI Basics'));
    await edit(legacy.title);await visible(t,'#q0');log('legacy timed sample',{type:legacy.activityMode,count:await loc(t,'.qcard').count(),timer:await loc(t,'#t0').inputValue(),question:await loc(t,'#q0').inputValue()});await click(t,'#edBack');
    const makeUIQuiz=async(mode,title,timeout)=>{await click(t,`[data-new-activity=${mode}]`);await loc(t,'#quizTitle').fill(title);for(let i=0;i<2;i++){if(i)await click(t,'#addQ');const card=loc(t,'.qcard').nth(i);await loc(t,`#q${i}`).fill(`${title} ${i+1}?`);await card.locator('[data-opt="0"]').fill('Correct');await card.locator('[data-opt="1"]').fill('Incorrect');if(timeout)await loc(t,`#t${i}`).selectOption(timeout);}await click(t,'#saveQuiz');};
    await makeUIQuiz('race','QA Speed'); const rp=await host('QA Speed');
    await join(a,`${root}/play`,rp,'QA-A');await join(b,`${root}/play`,rp,'QA-B'); await start(t,a,b);
    await a.keyboard.press('B'); await a.getByText('Not quite. Pick another answer.',{exact:true}).waitFor();
    log('speed wrong retry',{a:await text(a,'#answerStatus'),timer:await loc(a,'#qTimerBadge').isVisible(),teacherTimer:await loc(t,'#timer').isVisible(),focus:await focus(a)});
    const taps=Date.now(); await Promise.all([a.keyboard.press('A'),b.keyboard.press('A')]); await Promise.all([visible(a,'#sResult'),visible(b,'#sResult')]);
    const wins=[await text(a,'#rPoints'),await text(b,'#rPoints')];log('speed competing answers',{actionDispatchMs:Date.now()-taps,frames:answerFrames.filter(e=>e.at>=taps),points:wins,a:await text(a,'#rHead'),b:await text(b,'#rHead'),aRank:await text(a,'#rRank'),bRank:await text(b,'#rRank')}); assert.equal(wins.filter(s=>s.includes('1,000')||s.includes('1000')).length,1);
    log('speed leaderboard',await board(t));await click(t,'#nextQ');await visible(a,'#sQuestion'); await loc(b,'#answers button').first().tap();
    await visible(t,'#vReveal');await board(t);await click(t,'#nextQ');await visible(t,'#vFinal');await back();
    await makeUIQuiz('timed','QA Timed','10'); const tp=await host('QA Timed');await join(a,`${root}/play`,tp,'QA-A');
    log('timed ready',await start(t,a)); await join(b,`${root}/play`,tp,'QA-B');await visible(b,'#sQuestion');
    await loc(a,'#answers button').first().focus(); await a.keyboard.press('Tab');
    log('late join during timed question',{timer:await text(b,'#qTime'),mobile:await dimensions(b),styles:await measure(b),outline:await a.evaluate(()=>({active:document.activeElement.getAttribute('aria-label'),outlineColor:getComputedStyle(document.activeElement).outlineColor,outlineWidth:getComputedStyle(document.activeElement).outlineWidth,adjacent:getComputedStyle(document.querySelector('#sQuestion')).backgroundColor,focusVisible:document.activeElement.matches(':focus-visible')}))});await shot(b,'06-mobile-timed-question');
    await b.close();const b2=await bc.newPage();await b2.goto(`${root}/play?pin=${tp}`);await visible(b2,'#sQuestion');log('student reconnect unanswered',{q:await text(b2,'#qText'),t:await text(b2,'#qTime')});
    await a.keyboard.press('A');await visible(a,'#sLocked');log('timed response confirmed',await text(a,'#sLocked'));const tile=await loc(b2,'#answers button').nth(1).boundingBox();await b2.touchscreen.tap(tile.x+tile.width/2,tile.y+tile.height/2);await b2.touchscreen.tap(tile.x+tile.width/2,tile.y+tile.height/2);await visible(b2,'#sLocked');await loc(t,'#vReveal').waitFor({timeout:15000});
    await a.waitForTimeout(950);log('timed expiry with scores',{a:await text(a,'#sResult'),b:await text(b2,'#sResult'),host:await text(t,'#rNum')});log('timed leaderboard',await board(t));await click(t,'#nextQ');await visible(t,'#vQuestion');
    await t.reload();await visible(t,'#vQuestion');log('teacher refresh timed',{q:await text(t,'#qText'),time:await text(t,'#timerNum')});
    await click(t,'#pauseQ');const paused=await text(t,'#timerNum');await t.waitForTimeout(1200);log('pause',{before:paused,after:await text(t,'#timerNum'),label:await text(t,'#pauseQ')});await click(t,'#extendQ');await t.waitForTimeout(250);log('extended while paused',await text(t,'#timerNum'));await click(t,'#pauseQ');
    await click(t,'#skipQ'); await visible(t,'#vReveal');
    await t.reload();await visible(t,'#vReveal');log('teacher refresh reveal',await text(t,'#rNum'));
    await board(t);await click(t,'#nextQ');await visible(b2,'#sFinal');await b2.reload();await b2.waitForTimeout(1200);log('student reload after final',{screen:await b2.locator('[id^=s]:not(.hidden)').evaluateAll(els=>els.filter(el=>el.checkVisibility()).map(e=>e.id)),focus:await focus(b2)});
    await back();const moderatorPin=await host('QA Timed');await join(a,`${root}/play`,moderatorPin,'QA-A');await join(b2,`${root}/play`,moderatorPin,'QA-B');
    await b2.getByRole('button',{name:'Send applause'}).click();await t.getByText('Clap',{exact:true}).waitFor({timeout:3000}).catch(()=>{});log('reaction',{student:await text(b2,'#reactionFeedback'),teacher:await text(t,'#reactions')});
    await t.getByRole('button',{name:'Remove QA-B',exact:true}).click();log('remove dialog',{focus:await focus(t),title:await text(t,'#confirmTitle')});await click(t,'#confirmAct');await visible(b2,'#sJoin');log('teacher removed student',{message:await text(b2,'#joinErr'),count:await text(t,'#pCount')});await close(t);
    await t.setViewportSize({width:320,height:720});await click(t,'[data-new-activity=timed]');await loc(t,'#quizTitle').fill('Focus sample');await loc(t,'#q0').fill('Focus sample?');await loc(t,'[data-correct="1"]').focus();await t.keyboard.press('Enter');log('keyboard editor focus after marking',{focus:await focus(t),mobile:await dimensions(t),correct:await loc(t,'[data-correct="1"]').getAttribute('aria-pressed')});await shot(t,'07-mobile-teacher-editor');
  } finally { await browser.close(); }
}
main().catch(e=>{console.error(e.stack);process.exitCode=1;});
