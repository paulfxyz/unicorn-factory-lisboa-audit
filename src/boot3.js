/* Runs in <head> before paint: applies saved display and accessibility settings so there is no flash. */
(function(){var d=document.documentElement,g=function(k,f){try{return localStorage.getItem("ufl."+k)||f}catch(e){return f}};
var D={theme:"system",size:"0",motion:"auto",contrast:"normal",cb:"none"};
var K="speakfocus speakclick announce font dyslexia spacing lineheight align magnify invert saturate lowsat hisat links headings guide mask reader alttext images focus targets cursor kbdhints".split(" ");
for(var i=0;i<K.length;i++)D[K[i]]="off";
for(var k in D)d.setAttribute("data-"+k,g(k,D[k]));
d.classList.add("js");})();
