import {loadPyodide} from "/runtime/pyodide.mjs";
async function load() {
  const py = await loadPyodide({indexURL: new URL("/runtime/", location.href).href});
  postMessage({stage:"packages"});
  const response = await fetch("/engine.zip");
  if (!response.ok) throw Error("engine");
  py.unpackArchive(await response.arrayBuffer(), "zip");
  await py.loadPackage("cryptography");
  py.runPython("import sys; sys.path.insert(0,'.'); from engine import dispatch");
  globalThis.engineBytes=()=>py._module.HEAPU8.byteLength;
  globalThis.cryptoVersion=py.runPython("from cryptography.hazmat.backends.openssl.backend import backend; backend.openssl_version_text()");
  return py.globals.get("dispatch");
}
const engine = load();
engine.then(()=>postMessage({ready:true}),()=>postMessage({broken:true}));
onmessage = async ({data:{id,url,bytes}}) => {
  try { postMessage({id,result:(await engine)(url,bytes)}); }
  catch { postMessage({id,result:"E"}); }
};
