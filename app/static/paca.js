/* Asistente PACA — Ley 20/2009 */
(function(){
  var $ = function(id){return document.getElementById(id);};
  var IN_LTI = window.location.pathname.indexOf("/tools") === 0;
  var BASE = IN_LTI ? "/tools/paca" : "/demo/paca";
  function apiUrl(path){
    if(!IN_LTI) return BASE + path;
    return BASE + path + (path.indexOf("?") >= 0 ? "&" : "?") + "session=" + encodeURIComponent(window.sessionToken || "");
  }
  var DAT=null;
  function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
  function get(path){return fetch(apiUrl(path)).then(function(r){return r.json();});}
  function mostrar(id){
    document.querySelectorAll(".tab").forEach(function(b){b.classList.toggle("active",b.dataset.tab===id);});
    document.querySelectorAll(".panel").forEach(function(p){p.classList.toggle("hidden",p.id!==id);});
  }

  document.addEventListener("mouseover",function(e){
    var t=e.target.closest(".help-q");if(!t)return;
    var b=t.getBoundingClientRect(),div=document.createElement("div");div.textContent=t.dataset.tip||"";
    div.style.cssText="position:fixed;z-index:99;background:#1e293b;color:#fff;padding:10px;border-radius:8px;font-size:12px;max-width:300px;";
    div.style.left=Math.min(window.innerWidth-310,Math.max(8,b.left))+"px";div.style.top=(b.bottom+6)+"px";document.body.appendChild(div);
  });
  document.addEventListener("mouseout",function(e){if(e.target.closest(".help-q")){var d=document.querySelector("div[style*='z-index: 99']");if(d)d.remove();}});

  function label(a){var t=a.text;return a.code+" — "+(t.length>95?t.slice(0,95)+"…":t)+" ("+a.annex+")";}

  function cargarDatos(d){
    DAT=d;
    var s=$("sector");s.innerHTML='<option value="">— Selecciona sector —</option>';
    d.sectores.forEach(function(x){var o=document.createElement("option");o.value=x;o.textContent=x;s.appendChild(o);});
    var fa=$("filtroAnexo");fa.innerHTML='<option value="">Todos los anexos</option>';
    d.anexos.forEach(function(x){var o=document.createElement("option");o.value=x;o.textContent="Anexo "+x;fa.appendChild(o);});
    var fr=$("filtroRegimen");fr.innerHTML='<option value="">Todos los regímenes</option>';
    d.regimenes.forEach(function(x){var o=document.createElement("option");o.value=x;o.textContent=x;fr.appendChild(o);});
    $("contadorAnexo").textContent=d.total+" actividades";
    renderDocs();
    renderAnexos();
  }

  function cambiarTipo(){
    var v=$("tipoProyecto").value;
    var msg=$("msgTipo");
    if(v==="actividad"){
      msg.textContent="La Ley PACA regula actividades empresariales/industriales con incidencia ambiental.";
      $("bloqueActividad").classList.remove("hidden");$("bloqueInstalacion").classList.add("hidden");
      cargarActividades();
    } else if(v==="instalacion"){
      msg.textContent="Las instalaciones técnicas no se clasifican por PACA: se legalizan por su normativa técnica/industrial. Si la instalación forma parte de una actividad industrial, clasifica la actividad.";
      $("bloqueActividad").classList.add("hidden");$("bloqueInstalacion").classList.remove("hidden");$("resultado").classList.add("hidden");
    } else {
      msg.textContent="";$("bloqueActividad").classList.add("hidden");$("bloqueInstalacion").classList.add("hidden");$("resultado").classList.add("hidden");
    }
  }

  function cargarActividades(){
    var sector=$("sector").value,q=$("filtroAct").value;
    get("/actividades?sector="+encodeURIComponent(sector)+"&q="+encodeURIComponent(q)).then(function(d){
      var sel=$("actividad");sel.innerHTML="";
      d.items.forEach(function(a){var o=document.createElement("option");o.value=a.annex+"|"+a.code;o.textContent=label(a);sel.appendChild(o);});
      if(!d.items.length){var o=document.createElement("option");o.textContent="Sin resultados";o.disabled=true;sel.appendChild(o);}
    });
  }

  function clasificar(){
    var val=$("actividad").value;if(!val)return;
    var p=val.split("|");
    get("/clasificar?annex="+encodeURIComponent(p[0])+"&code="+encodeURIComponent(p[1])).then(function(d){
      if(d.error)return;
      var h='<span class="badge '+d.cls+'">'+esc(d.regime)+"</span>"+
        "<h3>"+esc(d.code)+" · "+esc(d.text)+"</h3>"+
        '<div class="small"><strong>Anexo:</strong> '+esc(d.annex)+' · <strong>Sector:</strong> '+esc(d.sector)+"</div>"+
        '<div class="small"><strong>Autoridad competente:</strong> '+esc(d.authority)+"</div>"+
        '<div class="small"><strong>Control periódico:</strong> '+esc(d.control)+"</div>"+
        "<h4 style='margin-top:12px'>Documentación mínima requerida</h4><ul>"+d.docs.map(function(x){return "<li>☐ "+esc(x)+"</li>";}).join("")+"</ul>"+
        '<p class="small">Si en un mismo centro se ejercen varias actividades sujetas a distintos regímenes, se aplica el régimen de mayor incidencia ambiental (art. 7.2). La clasificación definitiva corresponde a la administración competente.</p>';
      $("resultado").innerHTML=h;$("resultado").classList.remove("hidden");
      document.querySelectorAll(".doc-card").forEach(function(c){c.style.outline="";});
      var card=document.querySelector('.doc-card[data-regime="'+d.regime+'"]');
      if(card){card.style.outline="3px solid #1f6f53";card.scrollIntoView({behavior:"smooth",block:"nearest"});}
    });
  }

  function limpiar(){
    $("tipoProyecto").value="";$("msgTipo").textContent="";
    $("bloqueActividad").classList.add("hidden");$("bloqueInstalacion").classList.add("hidden");
    $("sector").value="";$("filtroAct").value="";$("actividad").innerHTML="";
    $("resultado").classList.add("hidden");$("resultado").innerHTML="";
  }

  function renderAnexos(){
    var q=$("busquedaAnexo").value,an=$("filtroAnexo").value,reg=$("filtroRegimen").value;
    get("/anexos?q="+encodeURIComponent(q)+"&annex="+encodeURIComponent(an)+"&regime="+encodeURIComponent(reg)).then(function(d){
      $("contadorAnexo").textContent=d.total+" actividades de "+DAT.total;
      $("listaAnexo").innerHTML=d.items.map(function(a){
        return '<li style="cursor:pointer;padding:3px 0"><span class="mono" style="color:#1f6f53">'+esc(a.code)+"</span> "+esc(a.text)+' <span class="small">· '+esc(a.annex)+" · "+esc(a.regime)+"</span></li>";
      }).join("");
      Array.prototype.forEach.call($("listaAnexo").children,function(li,i){
        li.onclick=function(){
          var a=d.items[i];
          mostrar("clasificador");$("tipoProyecto").value="actividad";cambiarTipo();
          $("sector").value=a.sector;cargarActividades();
          $("filtroAct").value=a.code;cargarActividades();
          setTimeout(function(){
            var opt=Array.prototype.find.call($("actividad").options,function(o){return o.value===a.annex+"|"+a.code;});
            if(opt)$("actividad").value=opt.value;
            var p=a.annex+"|"+a.code;
            get("/clasificar?annex="+encodeURIComponent(a.annex)+"&code="+encodeURIComponent(a.code)).then(function(d2){
              var h='<span class="badge '+d2.cls+'">'+esc(d2.regime)+"</span><h3>"+esc(d2.code)+" · "+esc(d2.text)+"</h3>"+
                '<div class="small"><strong>Anexo:</strong> '+esc(d2.annex)+' · <strong>Autoridad:</strong> '+esc(d2.authority)+' · <strong>Control:</strong> '+esc(d2.control)+"</div>"+
                "<h4 style='margin-top:12px'>Documentación mínima</h4><ul>"+d2.docs.map(function(x){return "<li>☐ "+esc(x)+"</li>";}).join("")+"</ul>";
              $("resultado").innerHTML=h;$("resultado").classList.remove("hidden");
            });
          },150);
        };
      });
    });
  }

  var REGIMES=[
    {name:"Autorización ambiental",emoji:"🔴",info:"Anexos I.1 e I.2 · Generalitat · Control cada 2 o 4 años"},
    {name:"Licencia ambiental",emoji:"🟠",info:"Anexo II · Ayuntamiento · Control cada 6 años"},
    {name:"Comunicación ambiental",emoji:"🟢",info:"Anexo III · Comunicación previa al Ayuntamiento · Autocontrol"}
  ];
  function renderDocs(){
    $("doc-cards").innerHTML=REGIMES.map(function(r){
      return '<div class="card doc-card" data-regime="'+r.name+'"><h3>'+r.emoji+" "+r.name+"</h3><p class='small'>"+r.info+"</p><ul>"+
        DAT.actividades.length? "" : "";
    }).join("");
    // Obtener la documentación desde el backend por cada régimen
    REGIMES.forEach(function(r){
      fetch(apiUrl("/anexos?regime="+encodeURIComponent(r.name)+"&q=zzzznone")).then(function(x){return x.json();}).then(function(){});
    });
    // Simplemente pedimos un clasificador de ejemplo para cada régimen
    REGIMES.forEach(function(r){
      var ejemplo=DAT.actividades.find(function(a){return a.regime===r.name;});
      if(!ejemplo)return;
      get("/clasificar?annex="+encodeURIComponent(ejemplo.annex)+"&code="+encodeURIComponent(ejemplo.code)).then(function(d){
        var card=document.querySelector('.doc-card[data-regime="'+r.name+'"]');
        if(card)card.innerHTML="<h3>"+r.emoji+" "+r.name+"</h3><p class='small'>"+r.info+"</p><ul>"+
          d.docs.map(function(x){return '<li style="margin:4px 0;font-weight:400"><input type="checkbox" style="width:auto;margin-right:6px" />'+esc(x)+"</li>";}).join("")+"</ul>";
      });
    });
  }
  function resetChecks(){document.querySelectorAll(".checklist input[type=checkbox], .doc-card input[type=checkbox]").forEach(function(c){c.checked=false;});}

  get("/datos").then(cargarDatos);
  window.mostrar=mostrar;window.cambiarTipo=cambiarTipo;window.cargarActividades=cargarActividades;
  window.clasificar=clasificar;window.limpiar=limpiar;window.renderAnexos=renderAnexos;window.resetChecks=resetChecks;
})();
