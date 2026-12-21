/* Archivo → Markdown */
(function(){
  var $ = function(id){return document.getElementById(id);};
  var IN_LTI = window.location.pathname.indexOf("/tools") === 0;
  var BASE = IN_LTI ? "/tools/convertidor" : "/demo/convertidor";
  function apiUrl(path){
    if(!IN_LTI) return BASE + path;
    return BASE + path + (path.indexOf("?") >= 0 ? "&" : "?") + "session=" + encodeURIComponent(window.sessionToken || "");
  }
  var RESULT=null;
  function esc(s){return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}

  var dz=$("dropzone"),inp=$("file");
  dz.addEventListener("dragover",function(e){e.preventDefault();dz.classList.add("drag");});
  dz.addEventListener("dragleave",function(){dz.classList.remove("drag");});
  dz.addEventListener("drop",function(e){e.preventDefault();dz.classList.remove("drag");if(e.dataTransfer.files[0])convertir(e.dataTransfer.files[0]);});
  inp.addEventListener("change",function(){if(inp.files[0])convertir(inp.files[0]);});

  function convertir(file){
    $("estado").textContent="Convirtiendo "+file.name+"…";
    $("resultado").classList.add("hidden");
    var fd=new FormData();fd.append("file",file);
    fetch(apiUrl("/convertir"),{method:"POST",body:fd})
      .then(function(r){return r.json().then(function(d){if(!r.ok)throw new Error(d.error||("HTTP "+r.status));return d;});})
      .then(function(d){
        RESULT=d;
        $("estado").textContent="";
        $("resultado").classList.remove("hidden");
        $("metricas").innerHTML=
          '<div class="kpi"><div class="v">'+d.chars.toLocaleString("es-ES")+'</div><div class="l">Caracteres</div></div>'+
          '<div class="kpi"><div class="v">'+d.words.toLocaleString("es-ES")+'</div><div class="l">Palabras</div></div>'+
          '<div class="kpi"><div class="v">'+d.lines.toLocaleString("es-ES")+'</div><div class="l">Líneas</div></div>';
        var avisos="";
        if(d.vacio)avisos+='<div class="cert-bad">El archivo se procesó pero no se extrajo texto. ¿Es un PDF escaneado o una imagen sin OCR?</div>';
        if(d.truncado)avisos+='<div class="cert-info">Vista previa truncada a '+d.maxPreview.toLocaleString("es-ES")+' caracteres de '+d.chars.toLocaleString("es-ES")+'. La descarga contiene el texto completo.</div>';
        $("avisos").innerHTML=avisos;
        $("info-preview").textContent=d.truncado?"(truncada)":"";
        $("markdown").value=d.preview;
      })
      .catch(function(e){$("estado").innerHTML='<span class="err">Error: '+esc(e.message)+'</span>';});
  }

  function descargar(){
    if(!RESULT)return;
    fetch(apiUrl("/descargar"),{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({text:RESULT.text,nombre:RESULT.downloadName})})
      .then(function(r){return r.blob();})
      .then(function(b){var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=RESULT.downloadName;a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},2000);});
  }
  function limpiar(){RESULT=null;$("resultado").classList.add("hidden");$("estado").textContent="";$("markdown").value="";inp.value="";}

  window.descargar=descargar;window.limpiar=limpiar;
})();
