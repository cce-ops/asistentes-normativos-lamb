/* Asistente UNE 157001:2014 */
(function(){
  var $ = function(id){return document.getElementById(id);};
  var IN_LTI = window.location.pathname.indexOf("/tools") === 0;
  var BASE = IN_LTI ? "/tools/une" : "/demo/une";
  function apiUrl(path){
    if(!IN_LTI) return BASE + path;
    return BASE + path + (path.indexOf("?") >= 0 ? "&" : "?") + "session=" + encodeURIComponent(window.sessionToken || "");
  }
  var DAT=null, VERIF_CHECKED=[], DOC_CHECKED=[];
  var CAMPOS=[
    ["hTitulo","Título del proyecto","Ej. Proyecto de instalación eléctrica"],
    ["hCodigo","Código o referencia","Ej. PI-2026-017"],
    ["hOrg","Organismo destinatario","Ej. Ayuntamiento de ..."],
    ["hProm","Promotor (nombre y apellidos)","Ej. Juan Pérez García"],
    ["hPromDni","DNI/NIF del promotor",""],
    ["hEmp","Emplazamiento (dirección y población)","Ej. Calle Mayor 1, Madrid"],
    ["hUtm","Coordenadas UTM (si procede)","Ej. 30T 440000 4470000"],
    ["hEmpOrg","Organización encargada","Ej. Ingeniería XYZ S.L."],
    ["hCif","CIF de la organización","B-12345678"],
    ["hDirOrg","Datos de la organización","Dirección, teléfono, correo"],
    ["hProy","Proyectista (nombre y apellidos)","Ej. María López Ruiz"],
    ["hTit","Titulación del proyectista","Ej. Ingeniero Industrial"],
    ["hCol","Colegio o entidad","Ej. COGITI Madrid"],
    ["hProyDni","DNI/NIF del proyectista",""],
    ["hDomProy","Domicilio profesional del proyectista","Dirección, teléfono, correo"]
  ];
  function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
  function post(path,body){return fetch(apiUrl(path),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body||{})}).then(function(r){return r.json();});}
  function mostrar(id){
    document.querySelectorAll(".tab").forEach(function(b){b.classList.toggle("active",b.dataset.tab===id);});
    document.querySelectorAll(".panel").forEach(function(p){p.classList.toggle("hidden",p.id!==id);});
  }

  document.addEventListener("mouseover",function(e){
    var t=e.target.closest(".help-q");if(!t)return;
    var b=t.getBoundingClientRect(),div=document.createElement("div");div.textContent=t.dataset.tip||"";
    div.style.cssText="position:fixed;z-index:99;background:#1e293b;color:#fff;padding:10px;border-radius:8px;font-size:12px;max-width:300px;";
    div.style.left=Math.min(window.innerWidth-310,Math.max(8,b.left))+"px";div.style.top=(b.bottom+6)+"px";
    document.body.appendChild(div);
  });
  document.addEventListener("mouseout",function(e){if(e.target.closest(".help-q")){var d=document.querySelector("div[style*='z-index: 99']");if(d)d.remove();}});

  function renderDatos(d){
    DAT=d;
    $("tbDocs").innerHTML=d.DOCUMENTOS.map(function(x,i){return "<tr><td>"+(i+1)+"</td><td><strong>"+x[0]+"</strong></td><td>"+x[1]+"</td></tr>";}).join("");
    $("reqGen").innerHTML=d.REQ_GEN.map(function(x){return "<li>"+x+"</li>";}).join("");
    $("infoIni").innerHTML=d.INFO_INI.map(function(x){return "<li>"+x+"</li>";}).join("");
    $("memoriaCapitulos").innerHTML=d.MEMORIA_CAPS.map(function(c){
      var h='<div class="card" style="padding:10px;margin:6px 0"><h3>'+c.id+" "+c.titulo+"</h3><p>"+c.texto+"</p>";
      if(c.sub)h+="<ul>"+c.sub.map(function(s){return "<li><strong>"+s[0]+":</strong> "+s[1]+"</li>";}).join("")+"</ul>";
      return h+"</div>";
    }).join("");
    $("anexosContenido").innerHTML=d.ANEXOS_ITEMS.map(function(x){return "<h3>"+x[0]+"</h3><p>"+x[1]+"</p>";}).join("");
    $("planosContenido").innerHTML=d.PLANOS_ITEMS.map(function(x){return "<p>"+x+"</p>";}).join("");
    $("pliegoContenido").innerHTML=d.PLIEGO_ITEMS.map(function(x){return "<h3>"+x[0]+"</h3><p>"+x[1]+"</p>";}).join("");
    $("medicionesContenido").innerHTML="<ul>"+d.MEDICIONES_ITEMS.map(function(x){return "<li>"+x+"</li>";}).join("")+"</ul>";
    $("presupuestoContenido").innerHTML="<ul>"+d.PRESUPUESTO_ITEMS.map(function(x){return "<li>"+x+"</li>";}).join("")+"</ul>";
    $("normasContenido").innerHTML="<ul>"+d.NORMAS_CONSULTA.map(function(n){return '<li><a href="'+n.u+'" target="_blank" rel="noopener">'+n.t+"</a></li>";}).join("")+"</ul>";
    $("glosarioContenido").innerHTML='<div class="tabla-wrap"><table class="tabla"><thead><tr><th>Término</th><th>Definición</th></tr></thead><tbody>'+
      d.DEFINICIONES.map(function(x){return "<tr><td><strong>"+x[0]+"</strong></td><td>"+x[1]+"</td></tr>";}).join("")+"</tbody></table></div>";
    $("campos-encabezado").innerHTML=CAMPOS.map(function(c){
      return '<div><label>'+c[1]+'</label><input id="'+c[0]+'" type="text" placeholder="'+esc(c[2])+'" /></div>';
    }).join("");
  }

  function generarEncabezado(){
    var campos={};CAMPOS.forEach(function(c){campos[c[0]]=$(c[0])?$(c[0]).value:"";});
    post("/encabezado",campos).then(function(d){$("hOut").value=d.texto;});
  }
  function copiarEncabezado(){
    navigator.clipboard.writeText($("hOut").value).then(function(){ alert("Encabezado copiado."); });
  }

  function verificarRender(r){
    var html="<p><strong>Completitud total: "+r.pctTotal+" %</strong> ("+r.totalMarcados+" de "+r.total+" elementos)</p>";
    html+='<div class="tabla-wrap"><table class="tabla"><caption>Completitud por bloque</caption><thead><tr><th>Bloque</th><th>Marcados</th><th>Total</th><th>%</th></tr></thead><tbody>'+
      r.bloques.map(function(b){return "<tr><td>"+b.bloque+"</td><td>"+b.marcados+"</td><td>"+b.total+"</td><td>"+b.pct+" %</td></tr>";}).join("")+"</tbody></table></div>";
    if(r.faltantes.length)html+="<h3>Elementos pendientes ("+r.faltantes.length+")</h3><ul>"+r.faltantes.map(function(f){return "<li>"+f+"</li>";}).join("")+"</ul>";
    else html+='<p class="small">Todos los elementos marcados como incluidos.</p>';
    html+='<div style="margin-top:14px">';
    DAT.VERIF_BLOQUES.forEach(function(b,bi){
      html+='<div class="card" style="padding:10px;margin:6px 0"><h3>'+b.bloque+"</h3>";
      b.items.forEach(function(it,ii){
        var id=bi+"|"+ii,checked=VERIF_CHECKED.indexOf(id)>=0;
        html+='<label style="display:block;margin:4px 0;font-weight:400"><input type="checkbox" class="verif" data-id="'+id+'"'+(checked?" checked":"")+' style="width:auto;margin-right:6px" />'+it+"</label>";
      });
      html+="</div>";
    });
    html+="</div>";
    $("verifRes").innerHTML=html;
    document.querySelectorAll(".verif").forEach(function(cb){cb.onchange=function(){
      var id=cb.dataset.id,i=VERIF_CHECKED.indexOf(id);
      if(cb.checked&&i<0)VERIF_CHECKED.push(id);if(!cb.checked&&i>=0)VERIF_CHECKED.splice(i,1);
      post("/verificador",{checked:VERIF_CHECKED}).then(function(d){VERIF_CHECKED=d.checked;verificarRender(d.resultado);});
    };});
  }
  function recargarVerificador(){post("/verificador",{checked:VERIF_CHECKED}).then(function(d){VERIF_CHECKED=d.checked;verificarRender(d.resultado);});}
  function resetVerificador(){VERIF_CHECKED=[];post("/verificador",{checked:[]}).then(function(d){verificarRender(d.resultado);});}

  function renderChecks(){
    var html="";
    DAT.DOC_GRUPOS.forEach(function(g,gi){
      html+='<div class="card" style="padding:10px;margin:6px 0"><h3>'+g.grupo+"</h3>";
      g.items.forEach(function(it,ii){
        var id=gi+"|"+ii,checked=DOC_CHECKED.indexOf(id)>=0;
        html+='<label style="display:block;margin:4px 0;font-weight:400"><input type="checkbox" class="doccb" data-id="'+id+'"'+(checked?" checked":"")+' style="width:auto;margin-right:6px" />'+it+"</label>";
      });
      html+="</div>";
    });
    $("checklist").innerHTML=html;
    document.querySelectorAll(".doccb").forEach(function(cb){cb.onchange=function(){
      var id=cb.dataset.id,i=DOC_CHECKED.indexOf(id);
      if(cb.checked&&i<0)DOC_CHECKED.push(id);if(!cb.checked&&i>=0)DOC_CHECKED.splice(i,1);
      post("/checklist",{checked:DOC_CHECKED});
    };});
  }
  function resetChecks(){DOC_CHECKED=[];post("/checklist",{checked:[]}).then(renderChecks);}

  fetch(apiUrl("/datos")).then(function(r){return r.json();}).then(function(d){
    renderDatos(d);
    return Promise.all([fetch(apiUrl("/verificador")).then(function(r){return r.json();}),fetch(apiUrl("/checklist")).then(function(r){return r.json();})]);
  }).then(function(r){
    VERIF_CHECKED=r[0].checked||[];DOC_CHECKED=r[1].checked||[];
    verificarRender(r[0].resultado);renderChecks();
  });

  window.mostrar=mostrar;window.generarEncabezado=generarEncabezado;window.copiarEncabezado=copiarEncabezado;
  window.recargarVerificador=recargarVerificador;window.resetVerificador=resetVerificador;window.resetChecks=resetChecks;
})();
