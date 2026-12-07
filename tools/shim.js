/* Mishkefet standalone: local storage in place of Claude's db, user and downloads */
(function(){
if(window.claude)return;
var ST='docs',mem=new Map(),idb=null;
function lsLoad(){try{var a=JSON.parse(localStorage.getItem('mk-db')||'[]');a.forEach(function(p){mem.set(p[0],p[1]);});}catch(e){}}
var ready=new Promise(function(res){
  if(!window.indexedDB){lsLoad();return res();}
  var r;try{r=indexedDB.open('mishkefet',1);}catch(e){lsLoad();return res();}
  r.onupgradeneeded=function(){r.result.createObjectStore(ST);};
  r.onerror=function(){lsLoad();res();};
  r.onsuccess=function(){idb=r.result;var c=idb.transaction(ST).objectStore(ST).openCursor();
    c.onsuccess=function(e){var k=e.target.result;if(k){mem.set(k.key,k.value);k.continue();}else res();};
    c.onerror=function(){res();};};
});
try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist();}catch(e){}
function put(k,v){
  if(v===undefined)mem.delete(k);else mem.set(k,v);
  if(!idb){try{localStorage.setItem('mk-db',JSON.stringify(Array.from(mem)));}catch(e){return Promise.reject({code:'unavailable'});}return Promise.resolve();}
  return new Promise(function(res,rej){var t=idb.transaction(ST,'readwrite'),s=t.objectStore(ST);
    if(v===undefined)s.delete(k);else s.put(v,k);t.oncomplete=function(){res();};t.onerror=function(){rej({code:'unavailable'});};});
}
var cp=function(o){return o===undefined?undefined:JSON.parse(JSON.stringify(o));};
var AB='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
function rid(){var u=crypto.getRandomValues(new Uint8Array(20)),s='';for(var i=0;i<20;i++)s+=AB[u[i]%62];return s;}
function snap(id,path){var v=mem.get(path);return {id:id,exists:v!==undefined,data:function(){return cp(v);},ref:docRef(path)};}
function docRef(path){var id=path.split('/').pop();return {id:id,path:path,
  get:function(){return ready.then(function(){return snap(id,path);});},
  set:function(d){return ready.then(function(){return put(path,cp(d));});},
  update:function(d){return ready.then(function(){var cur=mem.get(path);if(cur===undefined)throw {code:'not_found'};return put(path,Object.assign({},cur,cp(d)));});},
  delete:function(){return ready.then(function(){return put(path,undefined);});},
  collection:function(n){return colRef(path+'/'+n);}};}
function cmp(x,op,v){switch(op){case'==':return x===v;case'!=':return x!==v;case'<':return x<v;case'<=':return x<=v;case'>':return x>v;case'>=':return x>=v;case'in':return v.indexOf(x)>=0;case'array-contains':return Array.isArray(x)&&x.indexOf(v)>=0;}return true;}
function query(path,f){return {
  where:function(k,op,v){return query(path,Object.assign({},f,{w:(f.w||[]).concat([[k,op,v]])}));},
  orderBy:function(k,dir){return query(path,Object.assign({},f,{o:[k,dir||'asc']}));},
  limit:function(n){return query(path,Object.assign({},f,{l:n}));},
  get:function(){return ready.then(function(){
    var pre=path+'/',rows=[];
    mem.forEach(function(v,k){if(k.indexOf(pre)===0&&k.slice(pre.length).indexOf('/')<0)rows.push({id:k.slice(pre.length),k:k,v:v});});
    (f.w||[]).forEach(function(w){rows=rows.filter(function(r){return cmp((r.v||{})[w[0]],w[1],w[2]);});});
    if(f.o){var k=f.o[0],s=f.o[1]==='desc'?-1:1;rows.sort(function(a,b){var x=(a.v||{})[k],y=(b.v||{})[k];return (x<y?-1:x>y?1:0)*s;});}
    if(f.l)rows=rows.slice(0,f.l);
    var docs=rows.map(function(r){return snap(r.id,r.k);});
    return {docs:docs,empty:!docs.length,size:docs.length,forEach:function(fn){docs.forEach(fn);}};});}};}
function colRef(path){return Object.assign(query(path,{}),{path:path,doc:function(id){return docRef(path+'/'+(id||rid()));}});}
var db={collection:colRef,doc:docRef};
var user={id:function(){return Promise.resolve('local');}};
var downloads={save:function(o){
  var data=o.data,name=o.filename||'mishkefet.json';
  var type=/\.json$/i.test(name)?'application/json':/\.csv$/i.test(name)?'text/csv':(data&&data.type)||'application/octet-stream';
  var file=new File([data],name,{type:type});
  if(navigator.canShare&&navigator.share){try{if(navigator.canShare({files:[file]}))return navigator.share({files:[file],title:name}).catch(function(e){if(e&&e.name==='AbortError')throw {code:'declined'};throw e;});}catch(e){}}
  var a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=name;document.body.appendChild(a);a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},1500);return Promise.resolve();}};
window.claude={use:function(n){return Promise.resolve({db:db,user:user,downloads:downloads}[n]||null);}};
if('serviceWorker' in navigator)window.addEventListener('load',function(){navigator.serviceWorker.register('sw.js').catch(function(){});});
})();
