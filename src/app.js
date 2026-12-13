/* Unicorn Factory Lisboa — redesign proposal v2.0. No dependencies, no trackers. */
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

/* accessibility widget */
var A11Y=["font","spacing","align","contrast","saturate","links","focus","motion","images","cursor","guide"];
var SIZES=[100,112,125,140,160];
function aget(k){var v=root.getAttribute("data-"+k);if(k==="contrast")return v==="high";if(k==="motion")return v==="reduce";return v==="on"}
function aset(k,on){var v=k==="contrast"?(on?"high":"normal"):k==="motion"?(on?"reduce":"auto"):(on?"on":"off");root.setAttribute("data-"+k,v);store(k,v);
  if(k==="motion"){$$("video").forEach(function(x){if(on)x.pause()})}}
var PRESETS={low:{size:3,on:["contrast","links","focus","cursor"]},dys:{size:1,on:["font","spacing","align","guide"]},motion:{size:0,on:["motion","saturate"]},kbd:{size:0,on:["focus","links"]}};
var dlgA=$("#a11y");
function syncA11y(){if(!dlgA)return;
  A11Y.forEach(function(k){var i=dlgA.querySelector('input[data-a11y="'+k+'"]');if(i)i.checked=aget(k)});
  var si=Number(root.getAttribute("data-size"))||0;$(".pct",dlgA).textContent=SIZES[si]+"%";
  $$(".dots i",dlgA).forEach(function(d,n){d.classList.toggle("on",n<=si)});
  $('[data-size-step="-1"]',dlgA).disabled=si<=0;$('[data-size-step="1"]',dlgA).disabled=si>=SIZES.length-1;
  Object.keys(PRESETS).forEach(function(p){var P=PRESETS[p],ok=P.on.every(aget)&&(Number(root.getAttribute("data-size"))||0)>=P.size;var b=dlgA.querySelector('[data-preset="'+p+'"]');if(b)b.setAttribute("aria-pressed",String(ok))});
}
if(dlgA){
  dlgA.addEventListener("change",function(e){var k=e.target.getAttribute("data-a11y");if(k){aset(k,e.target.checked);syncA11y()}});
  $$("[data-size-step]",dlgA).forEach(function(b){b.addEventListener("click",function(){var si=(Number(root.getAttribute("data-size"))||0)+Number(b.getAttribute("data-size-step"));si=Math.max(0,Math.min(SIZES.length-1,si));root.setAttribute("data-size",String(si));store("size",String(si));syncA11y()})});
  $$("[data-preset]",dlgA).forEach(function(b){b.addEventListener("click",function(){var P=PRESETS[b.getAttribute("data-preset")],was=b.getAttribute("aria-pressed")==="true";
    P.on.forEach(function(k){aset(k,!was)});if(!was&&(Number(root.getAttribute("data-size"))||0)<P.size){root.setAttribute("data-size",String(P.size));store("size",String(P.size))}syncA11y()})});
  $("[data-a11y-reset]",dlgA).addEventListener("click",function(){A11Y.forEach(function(k){aset(k,false)});root.setAttribute("data-size","0");store("size","0");stopSpeak();syncA11y()});
  /* outline of the page */
  var ol=$("[data-outline]",dlgA);if(ol){$$("main h1, main h2").forEach(function(h,n){var lns=$$(".ln",h),tx=(lns.length?lns.map(function(x){return x.textContent}).join(" "):h.textContent).replace(/\s+/g," ").trim();if(!tx)return;if(!h.id)h.id="s-"+n;var a=d.createElement("a");a.href="#"+h.id;a.textContent=tx;a.addEventListener("click",function(){dlgA.close()});ol.appendChild(a)})}
  /* read aloud */
  var sb=$("[data-speak]",dlgA),speaking=false;
  function stopSpeak(){if(window.speechSynthesis)speechSynthesis.cancel();speaking=false;if(sb)$("span",sb).textContent=sb.getAttribute("data-read")}
  if(!("speechSynthesis" in window)){sb.disabled=true;$("[data-nospeech]",dlgA).hidden=false}
  else if(sb)sb.addEventListener("click",function(){if(speaking){stopSpeak();return}
    var parts=$$("main h1, main h2, main h3, main p, main li, main td.c1, main blockquote").filter(function(el){return el.offsetParent!==null&&!el.closest("[aria-hidden=true]")}).map(function(el){return el.textContent.replace(/\s+/g," ").trim()}).filter(Boolean);
    var rate=Number($("#a11y-rate").value)||1;speechSynthesis.cancel();
    parts.forEach(function(tx,n){var u=new SpeechSynthesisUtterance(tx);u.lang=root.lang;u.rate=rate;u.onerror=function(ev){if(ev.error!=="interrupted"&&ev.error!=="canceled")stopSpeak()};if(n===parts.length-1)u.onend=stopSpeak;speechSynthesis.speak(u)});
    speaking=true;$("span",sb).textContent=sb.getAttribute("data-stop")});
  window.stopSpeak=stopSpeak;
  syncA11y();
}
/* reading guide follows the pointer, or the focused element for keyboard users */
window.addEventListener("pagehide",function(){if(window.speechSynthesis)speechSynthesis.cancel()});
var guide=$(".guide");
if(guide){var gmove=function(y){var h=window.innerHeight;y=Math.max(32,Math.min(h-32,y));guide.style.transform="translateY("+(y-32)+"px)"};
  d.addEventListener("pointermove",function(e){if(root.getAttribute("data-guide")==="on")gmove(e.clientY)},{passive:true});
  d.addEventListener("focusin",function(e){if(root.getAttribute("data-guide")!=="on"||!e.target.getBoundingClientRect)return;var r=e.target.getBoundingClientRect();gmove(r.top+r.height/2)})}
/* Alt + A opens the accessibility panel */
d.addEventListener("keydown",function(e){if(e.altKey&&(e.key==="a"||e.key==="A"||e.code==="KeyA")&&dlgA&&dlgA.showModal){e.preventDefault();if(dlgA.open)dlgA.close();else if(dlgA._open)dlgA._open();else dlgA.showModal()}});

/* settings */
var sf=$("#settings form");
if(sf){
  ["theme","size","motion","contrast"].forEach(function(k){
    var cur=root.getAttribute("data-"+k);var r=sf.querySelector('input[name="'+k+'"][value="'+cur+'"]');if(r)r.checked=true;
  });
  sf.addEventListener("change",function(e){var i=e.target;if(!i.name)return;root.setAttribute("data-"+i.name,i.value);store(i.name,i.value);
    var live=$("#settings-live");if(live)live.textContent=t("saved")});
}

/* proposal bar */
var pbar=$(".pbar");
if(pbar){if(read("pbar","")==="off")pbar.hidden=true;var pon=function(){var y=window.scrollY,end=d.documentElement.scrollHeight-innerHeight-(innerHeight*.9);pbar.classList.toggle("off",y>=end)};pon();window.addEventListener("scroll",pon,{passive:true});var px=$(".x",pbar);if(px)px.addEventListener("click",function(){pbar.hidden=true;store("pbar","off")})}

/* hero line reveal */
function go(){$$(".rise,.after").forEach(function(el){el.classList.add("go")})}
if(d.fonts&&d.fonts.ready){var done=false;d.fonts.ready.then(function(){if(!done){done=true;requestAnimationFrame(go)}});setTimeout(function(){if(!done){done=true;go()}},700)}else go();

/* fit display lines to their box (no line may wrap) */
function fit(){
  $$(".rise").forEach(function(el){
    el.style.fontSize="";var lns=$$(".ln>span",el);if(!lns.length)return;
    var w=el.clientWidth;if(!w)return;var r=0;
    lns.forEach(function(s){var sw=s.scrollWidth;if(sw/w>r)r=sw/w});
    if(r>1){var fs=parseFloat(getComputedStyle(el).fontSize);el.style.fontSize=(fs/r*0.97)+"px";
      var wl=el.closest(".wl");if(wl&&el.tagName==="H1")wl.style.setProperty("--hs",(fs/r*0.97)+"px")}
  });
  /* single-line display words: shrink until they fit their parent */
  $$(".spec .w,.verbs .vw h2,.close h2").forEach(function(el){
    if(el.classList.contains("rise"))return;
    el.style.fontSize="";var par=el.parentElement,cs=getComputedStyle(par);
    var avail=par.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
    if(el.closest(".verbs"))avail=d.documentElement.clientWidth-40;
    var sw=el.scrollWidth;if(avail>0&&sw>avail){el.style.fontSize=(parseFloat(getComputedStyle(el).fontSize)*avail/sw*0.97)+"px"}
  });
}
fit();if(d.fonts&&d.fonts.ready)d.fonts.ready.then(fit);
var ft;window.addEventListener("resize",function(){clearTimeout(ft);ft=setTimeout(fit,120)});

/* entrances */
if("IntersectionObserver" in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px",threshold:.08});
  $$(".rv,.bars").forEach(function(el){io.observe(el)});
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
    var row=el.closest("tr.row,.cd-row");if(row)row.classList.toggle("closed",end<=now);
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

/* fit filter on line-up boards */
$$("[data-fit-filter]").forEach(function(bar){
  var table=d.getElementById(bar.getAttribute("data-fit-filter"));if(!table)return;
  var count=$("[data-fit-count]",bar.parentNode)||$("[data-fit-count]");
  $$("button[data-fit]",bar).forEach(function(b){b.addEventListener("click",function(){
    var f=b.getAttribute("data-fit");$$("button[data-fit]",bar).forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});
    var n=0;$$("tbody",table).forEach(function(tb){var any=false;$$("tr.row",tb).forEach(function(r){var ok=f==="all"||(" "+r.getAttribute("data-fit")+" ").indexOf(" "+f+" ")>-1;r.hidden=!ok;if(ok){n++;any=true}});tb.hidden=!any});
    if(count)count.textContent=t("matches",{n:n});
  })});
});

/* incubation: stage finder */
var stages=$("[data-stages]");
if(stages){var verdict=$("#verdict");
  $$("button",stages).forEach(function(b){b.addEventListener("click",function(){
    $$("button",stages).forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});
    var tpl=d.getElementById("v-"+b.getAttribute("data-stage"));if(tpl&&verdict){verdict.innerHTML="";verdict.appendChild(tpl.content.cloneNode(true));verdict.className="verdict "+(b.getAttribute("data-tone")||"p-green")}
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
