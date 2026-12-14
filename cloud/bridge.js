// The only API transport in this build is a private dedicated worker.
(() => {
  const network = window.fetch.bind(window);
  const worker = new Worker("/compute.mjs", {type:"module"});
  let sequence=0, broken=false, ready=false;
  const pending=new Map();
  const ar=()=>document.documentElement.lang==="ar";
  function notice(){
    const box=document.getElementById("browser-status");
    if (!box) return;
    box.textContent=broken ? (ar()?"تعذر تشغيل محرك التحليل. أعد تحميل الصفحة.":"Engine unavailable. Reconnect and reload.")
      : ready ? (ar()?"الملفات تبقى في علامة التبويب. مفتاح التوقيع مؤقت. لجلب مصادر جديدة استخدم النسخة المحلية.":"Browser session · Files stay in this tab. Reloading replaces the signing key. Live capture requires the desktop app.")
      : (ar()?"جارٍ تحميل محرّك التحليل داخل المتصفح…":"Loading the analysis engine in this browser. The first visit downloads the runtime…");
  }
  function stop(){
    broken=true;
    worker.terminate();
    for(const release of [...pending.values()]) release("E");
    notice();
  }
  worker.onerror=stop;
  worker.onmessage=({data})=>{
    if(data.stage) {
      const box=document.getElementById("browser-status");
      if(box) box.textContent=ar()?"جارٍ تحضير سجلات المصدر وأدوات التحقق…":"Preparing source records and signature verification…";
      return;
    }
    if(data.broken) return stop();
    if(data.ready){ready=true; notice(); return;}
    pending.get(data.id)?.(data.result);
  };
  const error=()=>Response.json({detail:ar()?"تعذر التحقق من الملف أو إتمام العملية.":"Invalid evidence or unsupported operation."},{status:422});
  window.fetch=async(input,options={})=>{
    const u=new URL(input instanceof Request? input.url:input,location.href);
    if(u.origin!==location.origin || !u.pathname.startsWith("/api/"))return network(input,options);
    const body=options.body;
    const limit=u.pathname==="/api/atlas-file"?5000000:10000000;
    if(broken||pending.size>=24||(body && (body.size??body.byteLength??Infinity)>limit))return error();
    const bytes=new Uint8Array(body instanceof Blob?await body.arrayBuffer():body||0);
    const id=++sequence;
    const out=await new Promise(resolve=>{
      const timer=setTimeout(stop,ready?30000:120000);
      pending.set(id,value=>{clearTimeout(timer);pending.delete(id);resolve(value);});
      worker.postMessage({url:u.pathname+u.search,id,bytes},[bytes.buffer]);
    });
    if(out==="E")return error();
    if(out[0]==="J")return new Response(out.slice(1),{headers:{"Content-Type":"application/json"}});
    return new Response(Uint8Array.from(atob(out.slice(1)),c=>c.charCodeAt(0)));
  };
  document.addEventListener("DOMContentLoaded",()=>{
    notice();
    new MutationObserver(notice).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
    document.addEventListener("click",async ev=>{
      const a=ev.target.closest("a[href^='/api/']");
      if(!a)return;
      ev.preventDefault();
      const response=await fetch(a.href);
      if(!response.ok)return;
      const link=document.createElement("a");
      link.href=URL.createObjectURL(await response.blob());
      link.download=a.id==="atlas-key"?"rivraq-session-public.pem":"retained-source.geojson";
      link.click();
      setTimeout(()=>URL.revokeObjectURL(link.href),10000);
    });
  });
})();
