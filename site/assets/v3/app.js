/* Unicorn Factory Lisboa — redesign proposal v3.0. No dependencies, no trackers. */
(function(){
"use strict";
var d=document,root=d.documentElement;
var I18N={};try{I18N=JSON.parse(d.getElementById("i18n").textContent)}catch(e){}
function t(k,v){var s=I18N[k]||k;if(v)Object.keys(v).forEach(function(n){s=s.split("{"+n+"}").join(v[n])});return s}
var LOCALE=root.lang==="pt-PT"?"pt-PT":"en-GB";
function store(k,v){try{localStorage.setItem("ufl."+k,v)}catch(e){}}
function read(k,f){try{return localStorage.getItem("ufl."+k)||f}catch(e){return f}}
function reduced(){var m=root.getAttribute("data-motion");if(m==="reduce")return true;if(m==="full")return false;return window.matchMedia("(prefers-reduced-motion: reduce)").matches}
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))}

/* dialogs: menu + settings */
function wireDialog(openSel,dlgSel){
  var dlg=$(dlgSel);if(!dlg||!dlg.showModal)return;var opener=null;
  function open(b){opener=b||d.activeElement;dlg.showModal();$$(openSel).forEach(function(x){x.setAttribute("aria-expanded","true")});
    var f=$("[autofocus]",dlg)||$("h2[tabindex]",dlg)||$("button,a[href],input,select",dlg);if(f)f.focus()}
  dlg._open=open;
  $$(openSel).forEach(function(b){
    if(b.tagName==="A"){b.setAttribute("role","button");b.addEventListener("keydown",function(e){if(e.key===" "){e.preventDefault();open(b)}})}
    b.addEventListener("click",function(e){e.preventDefault();open(b)})});
  $$("[data-close]",dlg).forEach(function(b){b.addEventListener("click",function(){dlg.close()})});
  dlg.addEventListener("click",function(e){if(e.target===dlg)dlg.close()});
  dlg.addEventListener("close",function(){$$(openSel).forEach(function(b){b.setAttribute("aria-expanded","false")});if(opener&&opener.focus&&d.contains(opener))opener.focus();opener=null});
}
wireDialog("[data-open-menu]","#menu");
wireDialog("[data-open-settings]","#settings");
wireDialog("[data-open-a11y]","#a11y");

/* accessibility widget v2.1 */
var A11Y="speakfocus speakclick announce font dyslexia spacing lineheight align magnify contrast invert saturate lowsat hisat links headings guide mask reader alttext images focus targets cursor motion kbdhints".split(" ");
var LABEL={};
var SIZES=[100,112,125,140,160];
function aget(k){var v=root.getAttribute("data-"+k);if(k==="contrast")return v==="high";if(k==="motion")return v==="reduce";return v==="on"}
function aset(k,on){var v=k==="contrast"?(on?"high":"normal"):k==="motion"?(on?"reduce":"auto"):(on?"on":"off");root.setAttribute("data-"+k,v);store(k,v);
  if(k==="motion"){$$("video").forEach(function(x){if(on)x.pause()})}
  if(k==="alttext"&&on)altTips();}
var PRESETS={
  blind:{size:0,on:["speakfocus","speakclick","announce","focus","targets","kbdhints"]},
  low:{size:3,on:["contrast","links","focus","cursor","magnify"]},
  dys:{size:1,on:["dyslexia","spacing","lineheight","align","guide"]},
  adhd:{size:0,on:["mask","motion","lowsat","headings"]},
  cog:{size:1,on:["reader","font","headings","links","targets"]},
  seizure:{size:0,on:["motion","lowsat"]},
  cb:{size:0,on:["links","headings"],cb:"deutan"},
  motor:{size:1,on:["targets","cursor","focus"]},
  elder:{size:2,on:["targets","lineheight","contrast","cursor"]},
  kbd:{size:0,on:["focus","links","kbdhints"]}};
var dlgA=$("#a11y"),live=$("[data-a11y-live]");
function say(msg){if(live){live.textContent="";setTimeout(function(){live.textContent=msg},30)}if(aget("announce"))speak(msg,true)}
/* speech engine */
var SS=window.speechSynthesis,voices=[];
function pickVoice(){var id=read("voice","");if(!id||!SS)return null;for(var i=0;i<voices.length;i++)if(voices[i].voiceURI===id)return voices[i];return null}
function utter(tx){var u=new SpeechSynthesisUtterance(tx);u.lang=root.lang||"en";var v=pickVoice();if(v)u.voice=v;u.rate=Number(read("rate","1"))||1;u.volume=Number(read("vol","1"));if(isNaN(u.volume))u.volume=1;return u}
function speak(tx,interrupt){if(!SS||!tx)return;if(interrupt!==false)SS.cancel();SS.speak(utter(tx))}
function nameOf(el){if(!el)return"";var tx=el.getAttribute("aria-label")||(el.tagName==="IMG"?el.getAttribute("alt"):"")||el.innerText||el.textContent||"";tx=tx.replace(/\s+/g," ").trim().slice(0,400);
  var role=el.tagName==="A"?"Link":el.tagName==="BUTTON"?"Button":/^H[1-6]$/.test(el.tagName)?"Heading level "+el.tagName.slice(1):el.tagName==="IMG"?"Image":el.tagName==="INPUT"||el.tagName==="SELECT"?"Field":"";
  if(el.tagName==="INPUT"&&el.type==="checkbox")tx=(el.closest("label")||el).innerText.replace(/\s+/g," ").trim()+", "+(el.checked?"on":"off");
  return (role?role+": ":"")+tx}
/* page reader */
var rq=[],ri=-1,reading=false,rstat=$("[data-rd-status]");
function blocks(){return $$("main h1, main h2, main h3, main p, main li, main blockquote, main dt, main dd, main figcaption, main td").filter(function(el){
  if(el.offsetParent===null||el.closest("[aria-hidden=true],template,.vh"))return false;
  if(el.querySelector("p,li,h2,h3,blockquote,dd"))return false;return (el.innerText||"").trim().length>1})}
function mark(el){$$(".reading").forEach(function(x){x.classList.remove("reading")});if(el){el.classList.add("reading");try{el.scrollIntoView({block:"center",behavior:reduced()?"auto":"smooth"})}catch(e){}}}
function rstatus(msg){if(rstat)rstat.textContent=msg;var mb=$('[data-rd="play"]');if(mb){mb.innerHTML=reading?mb.getAttribute("data-pause-html"):mb.getAttribute("data-play-html");mb.setAttribute("aria-label",reading?"Pause reading (Alt+R)":"Read the page aloud (Alt+R)")}}
function readAt(i){if(!SS)return;if(!rq.length)rq=blocks();if(i<0)i=0;if(i>=rq.length){stopRead();rstatus("Finished reading the page.");return}
  ri=i;reading=true;SS.cancel();var el=rq[i];mark(el);var u=utter(el.innerText.replace(/\s+/g," ").trim());
  u.onend=function(){if(reading&&ri===i)readAt(i+1)};u.onerror=function(ev){if(ev.error!=="interrupted"&&ev.error!=="canceled"){reading=false;rstatus("Reading stopped.")}};
  SS.speak(u);rstatus("Reading "+(i+1)+" of "+rq.length+".")}
function pauseRead(){reading=false;if(SS)SS.cancel();rstatus("Paused at "+(ri+1)+" of "+rq.length+". Press play to continue.")}
function stopRead(){reading=false;if(SS)SS.cancel();ri=-1;rq=[];mark(null);rstatus("Not reading.")}
function toggleRead(){if(reading)pauseRead();else readAt(ri<0?0:ri)}
function describe(){var hs=$$("main h2").filter(function(h){return h.offsetParent!==null}).map(function(h){return h.textContent.trim()});
  var tx="This page is "+d.title+". It has "+hs.length+" sections: "+hs.join(". ")+". There are "+$$("main a[href]").length+" links. Press Alt R to read the page, Alt H to jump between headings, Alt A for accessibility options.";speak(tx)}
function nextHeading(){var hs=$$("main h1, main h2, main h3").filter(function(h){return h.offsetParent!==null});if(!hs.length)return;
  var y=window.scrollY+80,n=hs.filter(function(h){return h.getBoundingClientRect().top+window.scrollY>y+4})[0]||hs[0];
  n.setAttribute("tabindex","-1");n.focus({preventScroll:true});try{n.scrollIntoView({block:"start",behavior:reduced()?"auto":"smooth"})}catch(e){}speak(nameOf(n))}
window.stopSpeak=stopRead;
/* alt-text tips */
function altTips(){$$("main img[alt]").forEach(function(im){var a=im.getAttribute("alt");if(!a||im._tip)return;var s=d.createElement("span");s.className="alt-tip";s.setAttribute("aria-hidden","true");s.textContent=a;var p=im.parentElement;if(getComputedStyle(p).position==="static")p.style.position="relative";p.appendChild(s);im._tip=1})}
if(aget("alttext"))altTips();
function syncA11y(){if(!dlgA)return;var n=0;
  A11Y.forEach(function(k){var i=dlgA.querySelector('input[data-a11y="'+k+'"]');var on=aget(k);if(on)n++;if(i)i.checked=on});
  var si=Number(root.getAttribute("data-size"))||0;if(si)n++;if((root.getAttribute("data-cb")||"none")!=="none")n++;
  $(".pct",dlgA).textContent=SIZES[si]+"%";
  $$(".dots i",dlgA).forEach(function(x,j){x.classList.toggle("on",j<=si)});
  $('[data-size-step="-1"]',dlgA).disabled=si<=0;$('[data-size-step="1"]',dlgA).disabled=si>=SIZES.length-1;
  $$("[data-a11y-select]",dlgA).forEach(function(s){s.value=root.getAttribute("data-"+s.getAttribute("data-a11y-select"))||s.options[0].value});
  Object.keys(PRESETS).forEach(function(p){var P=PRESETS[p],ok=P.on.every(aget)&&si>=P.size&&(!P.cb||root.getAttribute("data-cb")===P.cb);var b=dlgA.querySelector('[data-preset="'+p+'"]');if(b)b.setAttribute("aria-pressed",String(ok))});
  var c=$("[data-a11y-count]",dlgA);if(c)c.textContent=n?n+" active":"none active";
  var fb=$(".fab-n");if(fb){fb.hidden=!n;fb.textContent=n}
}
if(dlgA){
  $$(".tg",dlgA).forEach(function(l){var i=$("input",l);if(i)LABEL[i.getAttribute("data-a11y")]=$("span",l).firstChild.textContent.trim()});
  var mb=$('[data-rd="play"]',dlgA);if(mb){mb.setAttribute("data-play-html",mb.innerHTML);mb.setAttribute("data-pause-html",mb.innerHTML.replace(/<path d="M7 4l13 8-13 8z"><\/path>/,'<path d="M6 4h4v16H6zm8 0h4v16h-4z"></path>').replace("Read page","Pause"))}
  dlgA.addEventListener("change",function(e){var k=e.target.getAttribute("data-a11y");
    if(k){aset(k,e.target.checked);syncA11y();say((LABEL[k]||k)+(e.target.checked?" on":" off"));return}
    var sk=e.target.getAttribute("data-a11y-select");if(sk){root.setAttribute("data-"+sk,e.target.value);store(sk,e.target.value);syncA11y();say(e.target.options[e.target.selectedIndex].text)}});
  $$("[data-size-step]",dlgA).forEach(function(b){b.addEventListener("click",function(){var si=(Number(root.getAttribute("data-size"))||0)+Number(b.getAttribute("data-size-step"));si=Math.max(0,Math.min(SIZES.length-1,si));root.setAttribute("data-size",String(si));store("size",String(si));syncA11y();say("Text size "+SIZES[si]+" percent")})});
  $$("[data-preset]",dlgA).forEach(function(b){b.addEventListener("click",function(){var P=PRESETS[b.getAttribute("data-preset")],was=b.getAttribute("aria-pressed")==="true";
    P.on.forEach(function(k){aset(k,!was)});
    if(!was&&(Number(root.getAttribute("data-size"))||0)<P.size){root.setAttribute("data-size",String(P.size));store("size",String(P.size))}
    if(was&&P.size){root.setAttribute("data-size","0");store("size","0")}
    if(P.cb){var v=was?"none":P.cb;root.setAttribute("data-cb",v);store("cb",v)}
    syncA11y();say($("span",b).textContent+" profile "+(was?"off":"on"))})});
  $("[data-a11y-reset]",dlgA).addEventListener("click",function(){A11Y.forEach(function(k){aset(k,false)});root.setAttribute("data-size","0");store("size","0");root.setAttribute("data-cb","none");store("cb","none");stopRead();syncA11y();say("All accessibility settings reset")});
  /* find an option */
  var fd=$("#a11y-find",dlgA);if(fd)fd.addEventListener("input",function(){var q=fd.value.toLowerCase().trim();
    $$(".tg",dlgA).forEach(function(l){l.parentElement.hidden=q&&l.textContent.toLowerCase().indexOf(q)<0});
    $$("[data-preset]",dlgA).forEach(function(b){b.hidden=q&&b.textContent.toLowerCase().indexOf(q)<0});
    $$(".ag",dlgA).forEach(function(s){var any=$$("li:not([hidden]),[data-preset]:not([hidden]),.reader,.sz,.rd-set,.outline a,dl",s).length;s.hidden=q&&!any&&s.textContent.toLowerCase().indexOf(q)<0})});
  /* outline of the page */
  var ol=$("[data-outline]",dlgA);if(ol){$$("main h1, main h2").forEach(function(h,n){var tx=h.textContent.replace(/\s+/g," ").trim();if(!tx)return;if(!h.id)h.id="s-"+n;var a=d.createElement("a");a.href="#"+h.id;a.textContent=tx;a.addEventListener("click",function(){dlgA.close()});ol.appendChild(a)})}
  /* reader controls */
  if(!SS){$$("[data-rd]",dlgA).forEach(function(b){b.disabled=true});$("[data-nospeech]",dlgA).hidden=false}
  else{
    $$("[data-rd]",dlgA).forEach(function(b){b.addEventListener("click",function(){var a=b.getAttribute("data-rd");
      if(a==="play")toggleRead();else if(a==="next")readAt(ri+1);else if(a==="prev")readAt(Math.max(0,ri-1));else if(a==="stop")stopRead();
      else if(a==="describe")describe();else if(a==="selection"){var s=String(window.getSelection()||"").trim();speak(s||"Select some text on the page first, then press this button.")}})});
    var vs=$("#a11y-voice",dlgA);
    function loadVoices(){voices=SS.getVoices()||[];var lg=(root.lang||"en").slice(0,2),cur=read("voice","");vs.innerHTML='<option value="">Device default</option>';
      voices.filter(function(v){return v.lang&&v.lang.slice(0,2)===lg}).forEach(function(v){var o=d.createElement("option");o.value=v.voiceURI;o.textContent=v.name+" ("+v.lang+")";if(v.voiceURI===cur)o.selected=true;vs.appendChild(o)})}
    loadVoices();if("onvoiceschanged" in SS)SS.onvoiceschanged=loadVoices;
    vs.addEventListener("change",function(){store("voice",vs.value);speak("This is the selected voice.")});
    var rt=$("#a11y-rate",dlgA);rt.value=read("rate","1");rt.addEventListener("change",function(){store("rate",rt.value);speak("Reading speed changed.")});
    var vl=$("#a11y-vol",dlgA);vl.value=read("vol","1");vl.addEventListener("change",function(){store("vol",vl.value);speak("Volume "+Math.round(vl.value*100)+" percent.")});
  }
  syncA11y();
}
/* read on hover and focus, read on click */
var hvT=null,lastSpoken=null;
function hoverTarget(el){return el&&el.closest&&el.closest("a,button,summary,input,select,label,h1,h2,h3,h4,p,li,dt,dd,blockquote,figcaption,td,th,img")}
d.addEventListener("focusin",function(e){if(aget("speakfocus")&&!reading){var t=e.target;if(t===lastSpoken)return;lastSpoken=t;speak(nameOf(t))}});
d.addEventListener("pointerover",function(e){if(!aget("speakfocus")||reading||e.pointerType==="touch")return;var t=hoverTarget(e.target);if(!t||t===lastSpoken||t.closest("#a11y"))return;clearTimeout(hvT);hvT=setTimeout(function(){lastSpoken=t;speak(nameOf(t))},260)},{passive:true});
d.addEventListener("click",function(e){if(!aget("speakclick")||e.target.closest("a,button,input,select,label,summary,#a11y"))return;var t=e.target.closest("main p,main li,main h1,main h2,main h3,main blockquote,main dd,main td");if(t){mark(t);speak(nameOf(t))}});
/* magnifier */
var mag=$(".mag");
function showMag(t,x,y){if(!mag)return;var tx=(t.getAttribute("aria-label")||t.innerText||t.getAttribute("alt")||"").replace(/\s+/g," ").trim().slice(0,220);if(!tx){mag.classList.remove("on");return}
  mag.textContent=tx;mag.classList.add("on");var w=Math.min(520,window.innerWidth-24),left=Math.max(12,Math.min(window.innerWidth-w-12,x-w/2)),top=y+28;if(top+140>window.innerHeight)top=Math.max(12,y-160);mag.style.width=w+"px";mag.style.left=left+"px";mag.style.top=top+"px"}
d.addEventListener("pointermove",function(e){if(!aget("magnify"))return;var t=hoverTarget(e.target);if(!t||t.closest("#a11y")){mag.classList.remove("on");return}showMag(t,e.clientX,e.clientY)},{passive:true});
d.addEventListener("focusin",function(e){if(!aget("magnify")||!e.target.getBoundingClientRect)return;var r=e.target.getBoundingClientRect();showMag(e.target,r.left+r.width/2,r.bottom)});
/* reading ruler and mask follow the pointer, or the focused element for keyboard users */
window.addEventListener("pagehide",function(){if(SS)SS.cancel()});
var guide=$(".guide"),mask=$(".mask");
function gmove(y){var h=window.innerHeight;y=Math.max(40,Math.min(h-40,y));if(guide)guide.style.transform="translateY("+(y-6)+"px)";if(mask){mask.firstChild.style.height=Math.max(0,y-60)+"px";mask.lastChild.style.top=(y+60)+"px"}}
d.addEventListener("pointermove",function(e){if(aget("guide")||aget("mask"))gmove(e.clientY)},{passive:true});
d.addEventListener("focusin",function(e){if(!(aget("guide")||aget("mask"))||!e.target.getBoundingClientRect)return;var r=e.target.getBoundingClientRect();gmove(r.top+r.height/2)});
gmove(window.innerHeight/2);
/* keyboard shortcuts */
d.addEventListener("keydown",function(e){if(!e.altKey||e.ctrlKey||e.metaKey)return;var c=e.code;
  if(c==="KeyA"&&dlgA&&dlgA.showModal){e.preventDefault();if(dlgA.open)dlgA.close();else if(dlgA._open)dlgA._open();else dlgA.showModal();return}
  if(!SS)return;
  if(c==="KeyR"){e.preventDefault();toggleRead()}else if(c==="KeyN"){e.preventDefault();readAt(ri+1)}else if(c==="KeyB"){e.preventDefault();readAt(Math.max(0,ri-1))}
  else if(c==="KeyS"){e.preventDefault();stopRead()}else if(c==="KeyH"){e.preventDefault();nextHeading()}else if(c==="KeyD"){e.preventDefault();describe()}});
d.addEventListener("keydown",function(e){if(e.key==="Escape"&&reading)stopRead()});
if(aget("announce")&&SS)setTimeout(function(){speak("Page: "+d.title+". Press Alt R to read it aloud.")},600);

/* settings */
var sf=$("#settings form");
if(sf){
  ["theme","size","motion","contrast"].forEach(function(k){
    var cur=root.getAttribute("data-"+k);var r=sf.querySelector('input[name="'+k+'"][value="'+cur+'"]');if(r)r.checked=true;
  });
  sf.addEventListener("change",function(e){var i=e.target;if(!i.name)return;root.setAttribute("data-"+i.name,i.value);store(i.name,i.value);
    var live=$("#settings-live");if(live)live.textContent=t("saved")});
}

/* proposal notice: dismissible, never covers content */
var nb=$(".notice");
if(nb){if(read("notice","")==="off")nb.hidden=true;var nx=$(".x",nb);if(nx)nx.addEventListener("click",function(){nb.hidden=true;store("notice","off");var m=$("#main");if(m){m.setAttribute("tabindex","-1");m.focus({preventScroll:true})}})}

/* header gets a solid background once the page scrolls */
var hdr=$(".hdr");
if(hdr){var hs=function(){hdr.classList.toggle("solid",window.scrollY>8)};hs();window.addEventListener("scroll",hs,{passive:true})}

/* logo marquee: pause/play button (WCAG 2.2.2) */
$$("[data-marquee-toggle]").forEach(function(b){var m=d.getElementById(b.getAttribute("aria-controls"));if(!m)return;
  function set(p){m.classList.toggle("paused",p);b.setAttribute("aria-pressed",String(p));$("span",b).textContent=p?b.getAttribute("data-play"):b.getAttribute("data-pause")}
  set(read("marquee","")==="paused");
  b.addEventListener("click",function(){var p=!m.classList.contains("paused");set(p);store("marquee",p?"paused":"")})});

/* entrances */
if("IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px",threshold:.08});
  if(!reduced())$$(".rv,.bars").forEach(function(el){io.observe(el)});else $$(".rv,.bars").forEach(function(el){el.classList.add("in")});
  var vo=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting&&!reduced()){var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()})},{threshold:.2});
  $$("video[data-inview]").forEach(function(v){vo.observe(v)});
}else{$$(".rv,.bars").forEach(function(el){el.classList.add("in")})}

/* countdowns */
function left(ms){
  if(ms<=0)return t("closed");
  var m=Math.floor(ms/6e4),dd=Math.floor(m/1440),h=Math.floor(m%1440/60),mm=m%60;
  if(dd>=2)return t("daysLeft",{d:dd});
  if(dd===1)return t("dayHLeft",{h:h});
  return t("hmLeft",{h:h,m:("0"+mm).slice(-2)});
}
function tick(){
  var now=Date.now();
  $$("[data-deadline]").forEach(function(el){
    var end=Date.parse(el.getAttribute("data-deadline"));if(isNaN(end))return;
    var out=$(".left",el)||el;out.textContent=left(end-now);
    var row=el.closest("tr.row,.cd-row,.fit-item");if(row)row.classList.toggle("closed",end<=now);
  });
  var pill=$("[data-pill]");
  if(pill){var list=[];try{list=JSON.parse(d.getElementById("deadlines").textContent)}catch(e){}
    var open=list.filter(function(x){return Date.parse(x.end)>now}).sort(function(a,b){return Date.parse(a.end)-Date.parse(b.end)})[0];
    if(open){$("b",pill).textContent=open.name;$(".pl",pill).textContent=left(Date.parse(open.end)-now)}}
  $$("[data-until]").forEach(function(el){var s=Date.parse(el.getAttribute("data-until"));if(isNaN(s))return;var ms=s-now;
    if(ms<=0){el.textContent=t("now");return}
    var m=Math.floor(ms/6e4),dd=Math.floor(m/1440),h=Math.floor(m%1440/60),mm=m%60;
    el.textContent=dd>0?t("dh",{d:dd,h:h}):t("hm",{h:h,m:("0"+mm).slice(-2)})});
}
tick();setInterval(tick,30000);

/* fit filter: cards grouped in [data-fit-group], each card .fit-item[data-fit] */
$$("[data-fit-filter]").forEach(function(bar){
  var box=d.getElementById(bar.getAttribute("data-fit-filter"));if(!box)return;
  var count=$("[data-fit-count]",bar);
  $$("button[data-fit]",bar).forEach(function(b){b.addEventListener("click",function(){
    var f=b.getAttribute("data-fit");$$("button[data-fit]",bar).forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});
    var n=0;$$("[data-fit-group]",box).forEach(function(g){var any=false;$$(".fit-item",g).forEach(function(r){var ok=f==="all"||(" "+r.getAttribute("data-fit")+" ").indexOf(" "+f+" ")>-1;r.hidden=!ok;if(ok){n++;any=true}});g.hidden=!any});
    if(count)count.textContent=t("matches",{n:n});
  })});
});

/* incubation: stage finder */
var stages=$("[data-stages]");
if(stages){var verdict=$("#verdict");
  $$("button",stages).forEach(function(b){b.addEventListener("click",function(){
    $$("button",stages).forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});
    var tpl=d.getElementById("v-"+b.getAttribute("data-stage"));if(tpl&&verdict){verdict.innerHTML="";verdict.appendChild(tpl.content.cloneNode(true));verdict.setAttribute("data-tone",b.getAttribute("data-stage"))}
  })});
}

/* incubation: cost builder */
var cf=$("#cost");
if(cf){
  var seats=1,fmt=new Intl.NumberFormat(LOCALE,{style:"currency",currency:"EUR",maximumFractionDigits:0});
  var so=$("#seats-out",cf);
  function calc(){
    var ws=(cf.querySelector('input[name="ws"]:checked')||{}).value||"none";
    var vat=$("#vat",cf).checked,k=vat?1.23:1;
    var base=90,add=ws==="desk"?100*seats:ws==="office"?260:0;
    var month=(base+add)*k,enrol=120*(vat?1.23:1),year=month*12+enrol;
    $("#t-month").textContent=fmt.format(Math.round(month));
    $("#t-base").textContent=fmt.format(Math.round(base*k));
    $("#t-ws").textContent=(ws==="office"?t("from")+" ":"")+fmt.format(Math.round(add*k));
    $("#t-enrol").textContent=fmt.format(Math.round(enrol));
    $("#t-year").textContent=(ws==="office"?t("from")+" ":"")+fmt.format(Math.round(year));
    $("#t-vat").textContent=vat?t("inclVat"):t("exVat");
    $("#seat-row").hidden=ws!=="desk";
    if(so)so.textContent=seats;
  }
  cf.addEventListener("change",calc);
  $$("[data-seat]",cf).forEach(function(b){b.addEventListener("click",function(){seats=Math.max(1,Math.min(12,seats+Number(b.getAttribute("data-seat"))));calc()})});
  calc();
}

/* batches: highlight the next one to apply for */
var bs=$$(".batch[data-apply-month]");
if(bs.length){var mo=new Date().getMonth()+1,best=null,bestGap=99;
  bs.forEach(function(b){var m=Number(b.getAttribute("data-apply-month"));var gap=(m-mo+12)%12;if(gap<bestGap){bestGap=gap;best=b}});
  if(best){best.classList.add("next");var bd=$(".badge",best);if(bd)bd.hidden=false}}

/* directory */
var dir=$("#dir");
if(dir){
  var items=$$("li",dir),q=$("#q"),fi=$("#fi"),fc=$("#fc"),fs=$("#fs"),cnt=$("#dir-n"),more=$("#more"),lim=60;
  var P=new URLSearchParams(location.search);
  if(P.get("q"))q.value=P.get("q");if(P.get("i"))fi.value=P.get("i");if(P.get("c"))fc.value=P.get("c");if(P.get("s"))fs.value=P.get("s");
  function norm(s){return (s||"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")}
  function run(keep){
    if(!keep)lim=60;
    var qq=norm(q.value.trim()),ii=fi.value,cc=fc.value,ss=fs.value,n=0,shown=0;
    items.forEach(function(li){
      var ok=(!qq||(li._k||(li._k=norm(li.getAttribute("data-k")+" "+li.textContent))).indexOf(qq)>-1)&&(!ii||(" "+li.getAttribute("data-i")+" ").indexOf(" "+ii+" ")>-1)&&(!cc||li.getAttribute("data-c")===cc)&&(!ss||li.getAttribute("data-s")===ss);
      if(ok){n++;li.hidden=shown>=lim;if(!li.hidden)shown++}else li.hidden=true;
    });
    cnt.textContent=t("companies",{n:n});
    more.hidden=n<=shown;
    var u=new URLSearchParams();if(q.value.trim())u.set("q",q.value.trim());if(ii)u.set("i",ii);if(cc)u.set("c",cc);if(ss)u.set("s",ss);
    try{history.replaceState(null,"",location.pathname+(u.toString()?"?"+u:""))}catch(e){}
  }
  var tmr;q.addEventListener("input",function(){clearTimeout(tmr);tmr=setTimeout(function(){run()},120)});
  [fi,fc,fs].forEach(function(s){s.addEventListener("change",function(){run()})});
  more.addEventListener("click",function(){lim+=60;run(true)});
  var rs2=$("#dir-reset");if(rs2)rs2.addEventListener("click",function(){q.value="";fi.value="";fc.value="";fs.value="";run()});
  run();
}

/* events: add to calendar (.ics generated in the browser, RFC 5545 text escaping) */
function icsx(t){return String(t||"").replace(/\\/g,"\\\\").replace(/[,;]/g,"\\$&").replace(/\r?\n/g,"\\n")}
$$("[data-ics]").forEach(function(b){b.addEventListener("click",function(){
  var e=JSON.parse(b.getAttribute("data-ics"));
  function z(s){return new Date(s).toISOString().replace(/[-:]/g,"").replace(/\.\d{3}/,"")}
  var body=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//UFL redesign proposal//EN","BEGIN:VEVENT","UID:"+e.id+"@factory.paulfleury.com","DTSTAMP:"+z(Date.now()),"DTSTART:"+z(e.s),"DTEND:"+z(e.e),"SUMMARY:"+icsx(e.n),"LOCATION:"+icsx(e.l),"URL:"+e.u,"END:VEVENT","END:VCALENDAR"].join("\r\n")+"\r\n";
  var a=d.createElement("a");a.href=URL.createObjectURL(new Blob([body],{type:"text/calendar"}));a.download=e.f+".ics";d.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);
})});
})();
