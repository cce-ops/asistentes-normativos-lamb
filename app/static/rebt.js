/* Asistente REBT */
(function(){
  var $ = function(id){return document.getElementById(id);};
  var IN_LTI = window.location.pathname.indexOf("/tools") === 0;
  var BASE = IN_LTI ? "/tools/rebt" : "/demo/rebt";
  function apiUrl(path){
    if(!IN_LTI) return BASE + path;
    return BASE + path + (path.indexOf("?") >= 0 ? "&" : "?") + "session=" + encodeURIComponent(window.sessionToken || "");
  }
  var DAT=null;
  function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
  function post(path,body){return fetch(apiUrl(path),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body||{})}).then(function(r){return r.json();});}
  function mostrar(id){
    document.querySelectorAll(".tab").forEach(function(b){b.classList.toggle("active",b.dataset.tab===id);});
    document.querySelectorAll(".panel").forEach(function(p){p.classList.toggle("hidden",p.id!==id);});
  }
  function val(id){var e=$(id);return e?(e.type==="checkbox"?e.checked:e.value):"";}
  function kv(items){return items.map(function(x){
    if(x.length===3)return '<div class="card" style="padding:8px;margin:4px 0"><strong>'+esc(x[0])+'</strong> · '+x[1]+'<div class="small">'+esc(x[2])+'</div></div>';
    return '<li>'+esc(x)+'</li>';
  }).join("");}

  function renderDatos(d){
    DAT=d;
    var g=$("d-grupo");d.bt04.forEach(function(x){var o=document.createElement("option");o.value=x[0];o.textContent=x[0]+" — "+x[1].replace(/<[^>]+>/g,"");g.appendChild(o);});
    var escalon=$("v-escalon");
    function escalones(){
      escalon.innerHTML="";
      var tabla=val("v-caso")==="uni"?d.bt52t1:d.bt52t2;
      tabla.forEach(function(r){var o=document.createElement("option");o.value=r[1].split(" ")[0];o.textContent=r[1].replace(/<[^>]+>/g,"");escalon.appendChild(o);});
    }
    $("v-caso").addEventListener("change",escalones);escalones();
    $("lista-itcs").innerHTML='<ul style="padding-left:18px">'+d.itcs.map(function(x){return "<li><strong>"+esc(x[0])+"</strong> — "+esc(x[1])+'<div class="small">'+esc(x[2])+"</div></li>";}).join("")+"</ul>";
    $("lista-tablas").innerHTML=d.tablas.map(function(t){return '<details class="ayuda"><summary>'+esc(t.titulo||t.nombre||"Tabla")+"</summary>"+
      (t.filas?'<div style="overflow:auto"><table class="tabla"><tbody>'+t.filas.map(function(f){return "<tr>"+f.map(function(c){return "<td>"+esc(c)+"</td>";}).join("")+"</tr>";}).join("")+"</tbody></table></div>":"")+"</details>";}).join("");
    $("lista-normas").innerHTML='<ul style="padding-left:18px">'+d.normas.map(function(n){return '<li><a href="'+n.u+'" target="_blank" rel="noopener">'+n.t+"</a></li>";}).join("")+"</ul>";
    $("lista-normas-une").innerHTML='<ul style="padding-left:18px">'+d.normasUne.map(function(n){return "<li>"+esc(typeof n==="string"?n:(n.t||n))+"</li>";}).join("")+"</ul>";
    $("checklist-rebt").innerHTML=d.docGrupos.map(function(g,gi){
      return '<div class="card" style="padding:10px;margin:6px 0"><h3>'+esc(g.grupo)+"</h3>"+g.items.map(function(it,ii){
        return '<label style="display:block;margin:4px 0;font-weight:400"><input type="checkbox" style="width:auto;margin-right:6px" />'+it+"</label>";
      }).join("")+"</div>";
    }).join("");
  }

  var CONFIG={
    cargas:{url:"/cargas",dest:"res-cargas",datos:function(){return {nViv:val("nViv"),potViv:val("potViv"),servGen:val("servGen"),locCom:val("locCom"),garaje:val("garaje"),garTipo:val("garTipo"),plazasVE:val("plazasVE"),potVE:val("potVE"),suministro:val("suministro"),nCircuitos:val("nCircuitos"),esquema:val("esquema"),electAlta:val("electAlta"),tarifaNoct:val("tarifaNoct"),conSPL:val("conSPL")};},
      render:function(r){return '<h3>Total previsto: '+r.total.toLocaleString("es-ES")+' W</h3><div class="grid">'+
        '<div class="kpi"><div class="v">'+r.intensidad.toFixed(1)+' A</div><div class="l">Intensidad a '+r.tension+' V</div></div>'+
        '<div class="kpi"><div class="v">'+esc(r.iga)+'</div><div class="l">IGA</div></div>'+
        '<div class="kpi"><div class="v">'+esc(r.icp)+'</div><div class="l">ICP</div></div>'+
        '<div class="kpi"><div class="v">'+r.diferenciales+'</div><div class="l">Diferenciales 30 mA</div></div></div>'+
        "<h4 style='margin-top:12px'>Componentes</h4><ul>"+kv(r.componentes)+"</ul><h4>Notas</h4><ul>"+kv(r.notas)+"</ul>";}},
    proteccion:{url:"/proteccion",dest:"res-proteccion",datos:function(){return {esquema:val("p-esquema"),U0:val("p-U0"),Zs:val("p-Zs"),Ia:val("p-Ia"),neutro:val("p-neutro")};},
      render:function(r){return '<div class="card" style="padding:10px"><h3>'+r.formula+"</h3><p>"+esc(r.detalle)+"</p><p class='small'>Tiempo máximo de interrupción: "+r.tiempo+" · Tensión límite U0 = "+r.U0+" V</p></div>";}},
    seccion:{url:"/seccion",dest:"res-seccion",datos:function(){return {I:val("s-I"),P:val("s-P"),L:val("s-L"),dv:val("s-dv"),sum:val("s-sum"),mat:val("s-mat"),cos:val("s-cos")};},
      render:function(r){return r.elegida?'<div class="cert-ok">I = '+r.I.toFixed(2)+' A · Sección requerida '+r.Sreq.toFixed(2)+' mm² → <strong>'+r.elegida+' mm²</strong> (cobre/aluminio: '+r.gamma+')</div>':'<div class="cert-bad">'+esc(r.error)+'</div>';}},
    tierra:{url:"/tierra",dest:"res-tierra",datos:function(){return {rho:val("t-rho"),L:val("t-L"),perimetro:val("t-perimetro"),tipo:val("t-tipo"),Ia:val("t-Ia")};},
      render:function(r){return r.R?'<div class="'+(r.cumple===false?"cert-bad":"cert-ok")+'">R = '+r.R.toFixed(2)+' Ω'+(r.Rmax?' · Rmax = '+r.Rmax.toFixed(2)+' Ω → '+(r.cumple?"CUMPLE":"NO CUMPLE"):"")+"</div>":'<div class="cert-bad">'+esc(r.error)+'</div>';}},
    doc:{url:"/doc",dest:"res-doc",datos:function(){return {grupo:val("d-grupo"),pot:val("d-pot"),exterior:val("d-exterior")==="si",modo4:val("d-modo4")==="si"};},
      render:function(r){return r.necesita?'<div class="cert-bad">Grupo '+r.grupo+' ('+r.tipo+'): se <strong>necesita proyecto o memoria técnica</strong>. Límite: '+r.limite+"</div>":'<div class="cert-ok">Grupo '+r.grupo+' ('+r.tipo+'): no requiere proyecto/memoria. Límite: '+r.limite+"</div>";}},
    ve:{url:"/ve",dest:"res-ve",datos:function(){return {caso:val("v-caso"),inUni:val("v-escalon"),inCole:val("v-escalon")};},
      render:function(r){return '<div class="card" style="padding:10px"><h3>'+esc(r.caso)+"</h3><p>"+esc(r.fila[1])+"</p><ul>"+kv(r.notas)+"</ul></div>";}}
  };

  function calcular(tipo){
    var c=CONFIG[tipo];if(!c)return;
    var dest=$(c.dest);if(dest)dest.style.display="block";
    if(dest)dest.innerHTML="Calculando…";
    post(c.url,c.datos()).then(function(r){
      if(r.error){if(dest)dest.innerHTML='<div class="cert-bad">'+esc(r.error)+"</div>";return;}
      if(dest)dest.innerHTML=c.render(r);
      if(tipo==="seccion"||tipo==="tierra"||tipo==="doc"||tipo==="ve"){var d2=$(c.dest);if(d2)d2.style.display="block";}
    }).catch(function(e){if(dest)dest.innerHTML='<div class="cert-bad">Error: '+esc(e.message)+"</div>";});
  }

  fetch(apiUrl("/datos")).then(function(r){return r.json();}).then(renderDatos);
  window.mostrar=mostrar;window.calcular=calcular;
})();
