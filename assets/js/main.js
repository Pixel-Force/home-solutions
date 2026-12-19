/* Premium Home Solutions template — client functionality. Data: window.CATALOG_DATA (generated), window.SITE_CONFIG (injected per page). */
(function(){
"use strict";
var $=function(s,c){return (c||document).querySelector(s)}, $$=function(s,c){return Array.prototype.slice.call((c||document).querySelectorAll(s))};
var site=window.SITE_CONFIG||{}, data=window.CATALOG_DATA||{products:[],categories:[],brands:[]};
var prefix=document.body.getAttribute("data-prefix")||"";
function waLink(msg){return "https://wa.me/"+(site.whatsapp||"")+"?text="+encodeURIComponent(msg);}
/* Reveal on scroll */
if("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target);}})},{threshold:.12});
  $$(".reveal").forEach(function(el){io.observe(el)});
}else{$$(".reveal").forEach(function(el){el.classList.add("in")});}
/* Mobile nav + scrim */
var mnav=$("#mobileNav"),scrim=$("#scrim");
function setNav(open){if(!mnav)return;mnav.classList.toggle("open",open);scrim.classList.toggle("open",open);mnav.setAttribute("aria-hidden",String(!open));}
var burger=$("#burger"); if(burger)burger.addEventListener("click",function(){setNav(true);});
if(scrim)scrim.addEventListener("click",function(){setNav(false);});
var mclose=$("#mobileClose"); if(mclose)mclose.addEventListener("click",function(){setNav(false);});
/* Search overlay */
var overlay=$("#searchOverlay"),sinput=$("#searchInput"),sresults=$("#searchResults");
function catName(slug){var c=data.categories.filter(function(x){return x.slug===slug})[0];return c?c.name:slug;}
function brandName(slug){var b=data.brands.filter(function(x){return x.slug===slug})[0];return b?b.name:slug;}
function runSearch(q){
  q=(q||"").trim().toLowerCase(); if(!sresults)return;
  if(!q){sresults.innerHTML='<p class="muted">Start typing to search products, categories and brands.</p>';return;}
  var out=[];
  data.products.forEach(function(p){if((p.name+" "+p.model+" "+p.type+" "+catName(p.category)+" "+brandName(p.brand)).toLowerCase().indexOf(q)>-1)
    out.push('<a href="'+prefix+'products/'+p.slug+'/index.html"><img src="'+prefix+'assets/images/'+p.image+'" alt=""><span><span class="tag">Product</span><br><b>'+p.name+'</b><br><small class="muted">'+catName(p.category)+' · '+p.model+'</small></span></a>');});
  data.categories.forEach(function(c){if(c.name.toLowerCase().indexOf(q)>-1)
    out.push('<a href="'+prefix+'categories/'+c.slug+'/index.html"><img src="'+prefix+'assets/images/'+c.image+'" alt=""><span><span class="tag">Category</span><br><b>'+c.name+'</b></span></a>');});
  data.brands.forEach(function(b){if(b.name.toLowerCase().indexOf(q)>-1)
    out.push('<a href="'+prefix+'brands/'+b.slug+'/index.html"><span class="brand-mark" style="width:52px;height:52px;font-size:1.3rem;margin:0">'+b.mark+'</span><span><span class="tag">Brand</span><br><b>'+b.name+'</b></span></a>');});
  sresults.innerHTML=out.length?out.join(""):'<p class="muted">No matches for “'+q+'”. Try “geyser”, “hood” or “tiles”.</p>';
}
function openSearch(){if(!overlay)return;overlay.classList.add("open");runSearch("");setTimeout(function(){sinput.focus();},30);}
function closeSearch(){if(overlay)overlay.classList.remove("open");}
$$("[data-open-search]").forEach(function(b){b.addEventListener("click",openSearch);});
if(sinput)sinput.addEventListener("input",function(){runSearch(sinput.value);});
if(overlay)overlay.addEventListener("click",function(e){if(e.target===overlay)closeSearch();});
/* Lightbox */
var lb=$("#lightbox"),lbImg=$("#lbImg"),lbCap=$("#lbCap");
function openLb(src,cap){if(!lb)return;lbImg.src=src;lbImg.alt=cap||"";lbCap.textContent=cap||"";lb.classList.add("open");}
function closeLb(){if(lb)lb.classList.remove("open");}
var lbClose=$("#lbClose"); if(lbClose)lbClose.addEventListener("click",closeLb);
if(lb)lb.addEventListener("click",function(e){if(e.target===lb)closeLb();});
document.addEventListener("keydown",function(e){if(e.key==="Escape"){closeSearch();closeLb();setNav(false);}});
$$("[data-lightbox]").forEach(function(el){el.addEventListener("click",function(){openLb(el.getAttribute("data-lightbox"),el.getAttribute("data-caption")||"");});});
/* Product gallery thumbs */
var mainImg=$("#pdMainImg");
$$(".thumbs button").forEach(function(btn){btn.addEventListener("click",function(){
  $$(".thumbs button").forEach(function(b){b.classList.remove("on");});btn.classList.add("on");
  if(mainImg){mainImg.src=btn.getAttribute("data-full");mainImg.alt=btn.getAttribute("data-alt")||mainImg.alt;
    var wrap=$("#pdMain"); if(wrap){wrap.setAttribute("data-lightbox",btn.getAttribute("data-full"));}
  }});});
var pdMain=$("#pdMain"); if(pdMain)pdMain.addEventListener("click",function(){openLb(pdMain.getAttribute("data-lightbox"),pdMain.getAttribute("data-caption")||"");});
/* FAQ accordion + search */
$$(".acc > button").forEach(function(btn){btn.addEventListener("click",function(){
  var item=btn.parentElement,open=item.classList.contains("open");
  item.classList.toggle("open",!open);btn.setAttribute("aria-expanded",String(!open));});});
var faqSearch=$("#faqSearch");
if(faqSearch)faqSearch.addEventListener("input",function(){
  var q=faqSearch.value.trim().toLowerCase(),any=false;
  $$(".acc").forEach(function(item){var hit=item.textContent.toLowerCase().indexOf(q)>-1;item.style.display=hit?"":"none";if(hit)any=true;});
  $$(".faq-group").forEach(function(g){var vis=$$(".acc",g).some(function(i){return i.style.display!=="none";});g.style.display=vis?"":"none";});
  var e=$("#faqEmpty"); if(e)e.style.display=any?"none":"block";
});
/* Gallery filters */
$$("[data-gallery-filter]").forEach(function(chip){chip.addEventListener("click",function(){
  $$("[data-gallery-filter]").forEach(function(c){c.classList.remove("on");});chip.classList.add("on");
  var f=chip.getAttribute("data-gallery-filter");
  $$("[data-gallery-item]").forEach(function(item){item.style.display=(f==="All"||item.getAttribute("data-gallery-item")===f)?"":"none";});
});});
/* Products catalogue: filters, sort, pagination */
var grid=$("#productGrid");
if(grid){
  var PAGE=8,page=1;
  var cards=$$(".product-card",grid);
  var fCat=$("#fCategory"),fBrand=$("#fBrand"),fType=$("#fType"),fSort=$("#fSort"),count=$("#resultCount"),empty=$("#productEmpty"),pager=$("#pagination");
  var params=new URLSearchParams(window.location.search);
  if(params.get("category")&&fCat)fCat.value=params.get("category");
  if(params.get("brand")&&fBrand)fBrand.value=params.get("brand");
  function apply(){
    var list=cards.filter(function(c){
      return (!fCat||!fCat.value||c.getAttribute("data-category")===fCat.value)
        &&(!fBrand||!fBrand.value||c.getAttribute("data-brand")===fBrand.value)
        &&(!fType||!fType.value||c.getAttribute("data-type")===fType.value);});
    var sort=fSort?fSort.value:"featured";
    list.sort(function(a,b){
      if(sort==="az")return a.getAttribute("data-name").localeCompare(b.getAttribute("data-name"));
      if(sort==="newest")return (+b.getAttribute("data-newest"))-(+a.getAttribute("data-newest"));
      return (+b.getAttribute("data-featured"))-(+a.getAttribute("data-featured"))||(+b.getAttribute("data-newest"))-(+a.getAttribute("data-newest"));});
    var pages=Math.max(1,Math.ceil(list.length/PAGE)); if(page>pages)page=pages;
    cards.forEach(function(c){c.style.display="none";});
    list.slice((page-1)*PAGE,page*PAGE).forEach(function(c){c.style.display="";grid.appendChild(c);});
    if(count)count.textContent=list.length+" product"+(list.length===1?"":"s")+" found";
    if(empty)empty.style.display=list.length?"none":"block";
    if(pager){pager.innerHTML="";for(var i=1;i<=pages;i++){(function(n){var b=document.createElement("button");b.textContent=n;b.className=n===page?"on":"";b.setAttribute("aria-label","Page "+n);b.addEventListener("click",function(){page=n;apply();grid.scrollIntoView({behavior:"smooth",block:"start"});});pager.appendChild(b);})(i);}}
  }
  [fCat,fBrand,fType,fSort].forEach(function(el){if(el)el.addEventListener("change",function(){page=1;apply();});});
  var reset=$("#filterReset"); if(reset)reset.addEventListener("click",function(){[fCat,fBrand,fType].forEach(function(el){if(el)el.value="";});if(fSort)fSort.value="featured";page=1;apply();});
  apply();
}
/* Forms: validate, then compose WhatsApp (honest — no fake submission) */
$$("form[data-wa-form]").forEach(function(form){
  form.addEventListener("submit",function(e){
    e.preventDefault();var valid=true,lines=["Hello "+(site.name||"")+", I have an enquiry ("+form.getAttribute("data-wa-form")+")."];
    $$("[name]",form).forEach(function(field){
      var wrap=field.closest(".field");var val=(field.value||"").trim();
      var bad=field.hasAttribute("required")&&!val;
      if(!bad&&field.type==="email"&&val&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val))bad=true;
      if(wrap)wrap.classList.toggle("invalid",bad);
      if(bad)valid=false;
      if(val)lines.push(field.getAttribute("data-label")+": "+val);
    });
    var note=$(".form-note",form);
    if(!valid){if(note)note.textContent="Please complete the highlighted fields, then try again.";return;}
    if(note)note.textContent="Opening WhatsApp with your enquiry pre-filled — press send there to deliver it. Nothing has been submitted on this website.";
    window.open(waLink(lines.join("\n")),"_blank","noopener");
  });
  var mailBtn=$("[data-mailto]",form);
  if(mailBtn)mailBtn.addEventListener("click",function(){
    var lines=[];$$("[name]",form).forEach(function(f){if((f.value||"").trim())lines.push(f.getAttribute("data-label")+": "+f.value.trim());});
    window.location.href="mailto:"+(site.email||"")+"?subject="+encodeURIComponent(form.getAttribute("data-wa-form")+" enquiry")+"&body="+encodeURIComponent(lines.join("\n"));
  });
});
/* Year */
$$("[data-year]").forEach(function(el){el.textContent=new Date().getFullYear();});
})();

/* Published build: images embedded as data URIs */
(function(){var D=window.IMAGE_DATA||{};function fix(el){var s=el.getAttribute&&el.getAttribute('src');if(s){var m=s.match(/assets\/images\/([^/?#]+)$/);if(m&&D[m[1]])el.setAttribute('src',D[m[1]]);}
 var st=el.getAttribute&&el.getAttribute('style');if(st&&st.indexOf('assets/images/')>-1){el.setAttribute('style',st.replace(/assets\/images\/([A-Za-z0-9._-]+)/g,function(_,n){return D[n]||_;}));}}
function fixAll(root){if(root.querySelectorAll){root.querySelectorAll('img,[style]').forEach(fix);}if(root.nodeType===1)fix(root);}
fixAll(document);
new MutationObserver(function(ms){ms.forEach(function(m){m.addedNodes.forEach(function(n){if(n.nodeType===1)fixAll(n);});});}).observe(document.documentElement,{childList:true,subtree:true});
})();
