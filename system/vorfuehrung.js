// A demonstration with one button: each click on "Weiter" types the next step into the terminal. Loaded by terminal.html
// when the address ends in ?vorfuehrung. A pattern beginning with ~ is looked for on the whole screen, not in its last line; taste names a key instead of Enter, \t goes to the next field. Whoever types in between is found again by what stands on the screen.
'use strict';
(async()=>{
  const D=await (await fetch('../vorfuehrung.json',{headers:H})).json(),L=D.schritte,wait=ms=>new Promise(f=>setTimeout(f,ms));
  const box=document.createElement('section');box.id='demo';box.lang='de';
  box.innerHTML='<style>#demo{max-width:52rem;margin:.4rem 0 1rem;padding:.8rem 1rem;background:#fff;border-left:5px solid #14532d}#demo h2{margin:0 0 .3rem;font-size:1.15rem}#demo p{margin:.2rem 0 .7rem;min-height:4.4em}#demo small{color:var(--soft);margin-left:.8rem}#demo .w{background:#14532d;color:#fff;border-color:#14532d;font-size:1.05rem;padding:.5rem 1.6rem;margin-right:.5rem}#demo .w:disabled{background:#8fa396;border-color:#8fa396;cursor:default}</style><h2></h2><p role="status"></p><button class="w" disabled>Weiter</button><button class="v">Von vorn</button><small></small>';
  $('set').before(box);document.title=D.titel;document.querySelectorAll('nav,table,#name,#where').forEach(x=>x.hidden=true);
  const [say,go,again,note]=['p','.w','.v','small'].map(q=>box.querySelector(q));box.querySelector('h2').textContent='Vorführung: '+D.titel;
  let i=0,run=0,active=false;
  const rows=()=>s.text().split('\n'),mode=()=>rows()[23].slice(58).trim().replace(/\s+SIXPACK.*/,''),last=()=>(rows().slice(0,22).filter(x=>x.trim()).pop()||' ').trimEnd();
  const all=()=>rows().slice(0,22).join('\n');         // the same question may come back: look at the whole screen
  const now=()=>{const l=last();return (l||' ')+'|'+mode()},is=re=>re[0]==='~'?new RegExp(re.slice(1)).test(all()):new RegExp(re).test(now()),more=()=>/MORE|HOLDING/.test(mode());
  const show=()=>{const d=i>=L.length;say.textContent=d?D.ende:L[i].sagt;note.textContent=d?'':`Schritt ${i+1} von ${L.length}`+(L[i].tippe&&L[i].tippe[0]!=='@'?`, getippt wird: ${L[i].tippe.replace('\t',' und ')}`:L[i].taste?`, gedrückt wird: ${L[i].taste}`:'');go.disabled=d;go.textContent=!d&&sid&&s&&more()?'Weiter (nächster Bildschirm)':'Weiter'};
  async function line(ok){                              // an old line needs up to a minute to end
    for(let k=0;k<40&&ok();k++){
      await connect();for(let n=0;n<20&&connect.on;n++)await wait(100);
      if(sid){await wait(700);return ok()}
      say.textContent=/sitting/.test(message)?'Am Terminal sitzt noch jemand, oder die letzte Verbindung läuft gerade aus. Die Seite versucht es von selbst weiter, das dauert höchstens eine Minute.':'Die Maschine ist gerade nicht zu erreichen. Die Seite versucht es von selbst weiter.';
      await wait(3000)
    }
    if(ok()){say.textContent='Der Platz ist nicht frei geworden. „Weiter“ versucht es noch einmal.';go.disabled=false}
    return false
  }
  async function step(){
    const me=run,ok=()=>me===run;go.disabled=true;
    if(!sid&&!await line(ok))return;
    if(more()){press('CLEAR');await wait(500);if(waiting)return settle(waiting,me);show();return}
    while(i<L.length&&L[i].nur&&!is(L[i].nur))i++;
    if(L[i].vor&&!is(L[i].vor)){                      // somebody typed: look for the step that fits, first ahead, then behind
      const fits=k=>!L[k].nur&&(!L[k].auto||L[k].vor==='PASSWORD')&&is(L[k].vor);let k=L.findIndex((x,k)=>k>i&&fits(k));if(k<0)for(k=i-1;k>=0&&!fits(k);k--);
      if(k<0){say.textContent='Der Bildschirm passt gerade zu keinem Schritt. Bitte die eigene Eingabe zu Ende bringen oder „Von vorn“ wählen.';go.disabled=false;return}
      i=k;show();return
    }
    const x=L[i];
    if(x.drucker){const w=open('about:blank');try{const j=await (await fetch('../state.json')).json(),n=j.devices.find(d=>d.name===x.drucker).jobs;if(w)w.location=new URL(`../${x.drucker}/${n}`,location.href)}catch{if(w)w.close()}i++;show();return}
    if(x.leer){press('CLEAR');await wait(500)}
    if(x.tippe){s.press('HOME');s.press('ERASE');for(const c of x.tippe){if(c==='\t')s.press('TAB');else s.type(c);draw();await wait(45);if(!ok())return}await wait(250)}
    const before=all();press(x.taste||'ENTER');return settle({x,before,moved:false,t:Date.now()},me)
  }
  let waiting=null;
  async function settle(w,me){
    waiting=w;let calm=0,poke=Date.now();
    while(me===run&&sid){
      await wait(60);if(all()!==w.before||more())w.moved=true;
      if(more()){if(w.x.auto){press('CLEAR');await wait(400);continue}say.textContent=!w.told&&w.x.mehr||'Der Bildschirm ist voll. In Ruhe lesen, dann weiter.';w.told=true;go.textContent='Weiter (nächster Bildschirm)';go.disabled=false;return}
      calm=w.moved&&!s.locked&&is(w.x.bis)?calm+1:0;
      if(calm>5){waiting=null;i++;while(i<L.length&&L[i].nur&&!is(L[i].nur))i++;show();return}
      if(w.x.wieder&&Date.now()-poke>1500&&!s.locked){poke=Date.now();press('ENTER')}
      if(Date.now()-w.t>90000){waiting=null;say.textContent='Die Maschine antwortet nicht wie erwartet. „Weiter“ versucht es noch einmal.';go.disabled=false;return}
    }
    if(me===run){waiting=null;if(i>=L.length-1)i=L.length;show();go.disabled=i>=L.length}
  }
  go.onclick=()=>{if(active)return;active=true;const me=run;step().catch(()=>{go.disabled=false;say.textContent='Da ging etwas schief. Bitte „Weiter“ noch einmal wählen.'}).finally(()=>{if(me===run)active=false})};
  again.onclick=async()=>{const me=++run;active=true;go.disabled=true;waiting=null;i=0;if(sid){const u=url('close');end('');await fetch(u,{method:'POST',headers:H}).catch(()=>{})}await wait(800);if(await line(()=>me===run)){active=false;show()}else if(me===run)active=false};
  active=true;for(let k=0;k<20&&connect.on;k++)await wait(100);if(sid||await line(()=>run===0))show();if(run===0)active=false;
})();
