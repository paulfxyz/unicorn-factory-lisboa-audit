/* Runs in <head> before paint: applies saved display and accessibility settings so there is no flash. */
(function(){var d=document.documentElement,g=function(k,f){try{return localStorage.getItem("ufl."+k)||f}catch(e){return f}};
var D={theme:"system",size:"0",motion:"auto",contrast:"normal",font:"off",spacing:"off",align:"off",saturate:"off",links:"off",focus:"off",images:"off",cursor:"off",guide:"off"};
for(var k in D)d.setAttribute("data-"+k,g(k,D[k]));
d.classList.add("js");})();
