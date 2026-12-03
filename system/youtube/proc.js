const sl=ms=>new Promise(r=>setTimeout(r,ms)); const log=[];
const sel=async(prefix,item)=>{const trig=[...document.querySelectorAll('ytcp-dropdown-trigger')].find(s=>s.innerText.trim().replace(/\s+/g,' ').startsWith(prefix)); if(!trig) return log.push('no trig '+prefix); trig.click(); await sl(900); const it=[...document.querySelectorAll('tp-yt-paper-item,[role=option]')].filter(e=>e.offsetParent!==null).find(e=>e.innerText.trim()===item); if(!it){document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); return log.push('no item '+item);} it.click(); await sl(700);};
const setText=async(q,text)=>{const el=document.querySelector(q); if(!el) return log.push('miss '+q); el.focus(); document.execCommand('selectAll',false,null); document.execCommand('insertText',false,text); await sl(400);};
// 1. finalize draft
const eb=[...document.querySelectorAll('ytcp-button,button')].find(b=>b.innerText.trim()==='Edit draft');
if(eb){ eb.click(); await sl(2500); const d=document.querySelector('ytcp-uploads-dialog'); if(d){ for(let i=0;i<3;i++){const n=d.querySelector('#next-button'); if(n){n.click(); await sl(1500);}} const p=d.querySelector('tp-yt-paper-radio-button[name=PRIVATE]'); if(p){p.click(); await sl(700);} d.querySelector('#done-button').click(); await sl(3500); log.push('draft finalized'); } }
// 2. details
await setText('#title-textarea #textbox', M.title);
await setText('#description-textarea #textbox', M.desc);
const more=document.querySelector('#toggle-button'); if(more && /Show more/i.test(more.innerText)){more.click(); await sl(1200);}
for(const n of ['VIDEO_MADE_FOR_KIDS_NOT_MFK','VIDEO_PAID_PRODUCT_PLACEMENT_NO','VIDEO_HAS_ALTERED_CONTENT_NO']){const r=document.querySelector(`tp-yt-paper-radio-button[name=${n}]`); if(r&&r.getAttribute('aria-checked')!=='true'){r.click(); await sl(300);}}
const tin=document.querySelector('input[aria-label="Tags"]');
if(tin && document.body.innerText.match(/Tags[\s\S]*?(\d+)\/500/)[1]==='0'){ tin.focus(); document.execCommand('insertText',false,M.tags); await sl(300); tin.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true})); await sl(500);}
const cat=[...document.querySelectorAll('ytcp-form-select#category ytcp-dropdown-trigger')][0];
if(cat && cat.innerText.trim()!=='Education'){ cat.click(); await sl(900); const it=[...document.querySelectorAll('tp-yt-paper-item')].filter(e=>e.offsetParent!==null).find(e=>e.innerText.trim()==='Education'); if(it){it.click(); await sl(900);} }
await sel('Title and description language','English');
await sel('Type', M.type||'Lecture');
await sel('Level','Tertiary Education');
document.querySelector('ytcp-button#save').click(); await sl(3500);
const t=document.body.innerText;
log.push('title='+document.querySelector('#title-textarea #textbox').innerText);
log.push('tags='+(t.match(/(\d+)\/500/)||['?'])[0]);
log.push('cat='+((t.match(/Category\n[^\n]*\n([^\n]*)/)||['',''])[1]));
log.push('level='+((t.match(/Level\n([^\n]*)/)||['',''])[1]));
log.push('vis='+((t.match(/Visibility\n([^\n]*)/)||['',''])[1]));
log
