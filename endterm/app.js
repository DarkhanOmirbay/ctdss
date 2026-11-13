(function(){
  var secs=[].slice.call(document.querySelectorAll("section.page"));
  var ids=secs.map(function(s){return s.id;});
  var titles={};secs.forEach(function(s){titles[s.id]=s.dataset.short||s.id;});
  function load(){try{return JSON.parse(localStorage.getItem("endterm-read")||"{}");}catch(e){return {};}}
  function save(o){try{localStorage.setItem("endterm-read",JSON.stringify(o));}catch(e){}}
  var read=load(),cur=ids[0];
  var tabs=document.getElementById("tabs"),dnav=document.querySelector("#drawer nav");
  // tabs and drawer links
  ids.forEach(function(id){var a=document.createElement("a");a.href="#"+id;a.dataset.id=id;a.textContent=titles[id];tabs.appendChild(a);});
  dnav.querySelectorAll("a").forEach(function(a){a.dataset.id=a.getAttribute("href").slice(1);});
  // per-section toc, pager, done button
  secs.forEach(function(s,i){
    var h2=s.querySelectorAll("h2");
    if(h2.length>2&&s.id!=="index"){
      var d=document.createElement("details");d.className="toc";
      var html="<summary>Содержание раздела</summary><ol>";
      h2.forEach(function(h,k){h.id=s.id+"-"+k;html+='<li><a href="#'+h.id+'" data-jump="'+s.id+'">'+h.textContent+"</a></li>";});
      d.innerHTML=html+"</ol>";
      var first=s.querySelector(".lead")||s.querySelector("h1");first.insertAdjacentElement("afterend",d);
    }
    var p=document.createElement("div");p.className="pager";var h="";
    if(i>0)h+='<a href="#'+ids[i-1]+'"><small>← Назад</small>'+titles[ids[i-1]]+"</a>";
    if(i<ids.length-1)h+='<a class="next" href="#'+ids[i+1]+'"><small>Дальше →</small>'+titles[ids[i+1]]+"</a>";
    p.innerHTML=h;s.appendChild(p);
    if(s.id!=="index"){var r=document.createElement("div");r.className="done-row";
      r.innerHTML='<button class="done-btn" data-id="'+s.id+'"></button>';s.appendChild(r);}
  });
  function paint(){
    var n=0;
    document.querySelectorAll("#tabs a,#drawer nav a").forEach(function(a){
      var id=a.dataset.id;a.classList.toggle("active",id===cur);
      var rd=!!read[id]&&id!=="index";a.classList.toggle("read",rd);
    });
    ids.forEach(function(id){if(read[id]&&id!=="index")n++;});
    document.getElementById("prog").textContent="Прочитано: "+n+" из "+(ids.length-1);
    document.querySelectorAll(".done-btn").forEach(function(b){
      var on=!!read[b.dataset.id];b.classList.toggle("on",on);b.textContent=on?"✓ Прочитано":"Отметить как прочитанное";});
    document.getElementById("cur").textContent=titles[cur];
  }
  function show(id,scroll){
    if(ids.indexOf(id)<0)id=ids[0];cur=id;
    secs.forEach(function(s){s.classList.toggle("active",s.id===id);});
    paint();
    var a=tabs.querySelector('a[data-id="'+id+'"]');if(a&&a.scrollIntoView)a.scrollIntoView({inline:"center",block:"nearest"});
    if(scroll!==false)window.scrollTo(0,0);
    try{history.replaceState(null,"","#"+id);}catch(e){}
    try{localStorage.setItem("endterm-last",id);}catch(e){}
  }
  document.addEventListener("click",function(e){
    var a=e.target.closest("a[href^='#']");
    if(a){
      var href=a.getAttribute("href").slice(1);
      document.getElementById("drawer").classList.remove("open");
      if(ids.indexOf(href)>-1){e.preventDefault();show(href);}
      else if(a.dataset.jump){e.preventDefault();if(cur!==a.dataset.jump)show(a.dataset.jump,false);
        var t=document.getElementById(href);if(t)t.scrollIntoView();}
      return;
    }
    var b=e.target.closest(".done-btn");
    if(b){read[b.dataset.id]=!read[b.dataset.id];save(read);paint();}
  });
  document.getElementById("menu-btn").addEventListener("click",function(){document.getElementById("drawer").classList.add("open");});
  document.querySelector("#drawer .shade").addEventListener("click",function(){document.getElementById("drawer").classList.remove("open");});
  var all=document.getElementById("all-btn");
  all.addEventListener("click",function(){document.body.classList.toggle("all");all.classList.toggle("on");
    all.textContent=document.body.classList.contains("all")?"Один раздел":"Всё подряд";});
  var start=location.hash.slice(1);
  if(!start){try{start=localStorage.getItem("endterm-last")||"";}catch(e){}}
  show(start||ids[0],false);
})();
