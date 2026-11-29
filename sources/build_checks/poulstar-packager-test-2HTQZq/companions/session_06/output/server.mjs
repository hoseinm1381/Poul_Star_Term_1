import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import {randomUUID} from 'node:crypto';
import {mkdirSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=dirname(fileURLToPath(import.meta.url));
const dbPath=process.env.DB_FILE||resolve(root,'data/requests.sqlite');
mkdirSync(dirname(dbPath),{recursive:true});
const db=new DatabaseSync(dbPath);
db.exec('CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, name TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0,1)), deleted INTEGER NOT NULL DEFAULT 0 CHECK(deleted IN (0,1)), position INTEGER NOT NULL)');
const active=db.prepare('SELECT id,name,done FROM requests WHERE deleted=0 ORDER BY position');
const one=db.prepare('SELECT * FROM requests WHERE id=?');
const list=()=>active.all().map(row=>({id:row.id,name:row.name,done:Boolean(row.done)}));
function fail(status,message){const error=new Error(message);error.status=status;throw error}
async function body(req){
 if(!String(req.headers['content-type']||'').startsWith('application/json'))fail(415,'داده باید JSON باشد.');
 let text='',size=0;
 for await(const chunk of req){size+=chunk.length;if(size>16384)fail(413,'داده بیش از اندازه بزرگ است.');text+=chunk.toString()}
 let value;try{value=JSON.parse(text)}catch{fail(400,'JSON معتبر نیست.')}
 if(!value||typeof value!=='object'||Array.isArray(value))fail(400,'ساختار داده معتبر نیست.');
 return value;
}
function nameOf(raw){
 if(typeof raw!=='string')fail(400,'نام درخواست باید متن باشد.');
 const value=raw.trim();
 if(!value||value.length>80)fail(400,'نام درخواست باید بین ۱ تا ۸۰ نویسه باشد.');
 return value;
}
function fields(data,allowed){if(Object.keys(data).some(key=>!allowed.includes(key)))fail(400,'فیلد ناشناخته در داده وجود دارد.')}
function send(res,status,data){res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(data))}
const server=http.createServer(async(req,res)=>{
 try{
  const path=new URL(req.url,'http://localhost').pathname;
  if(req.method==='GET'&&path==='/api/health')return send(res,200,{ok:true});
  if(req.method==='GET'&&path==='/api/requests')return send(res,200,{requests:list()});
  if(req.method==='POST'&&path==='/api/requests'){
   const data=await body(req);fields(data,['name']);const name=nameOf(data.name);
   const id=randomUUID(),position=Number(db.prepare('SELECT COALESCE(MAX(position),0)+1 AS value FROM requests').get().value);
   db.prepare('INSERT INTO requests(id,name,position) VALUES(?,?,?)').run(id,name,position);
   return send(res,201,{requests:list(),item:{id,name,done:false}});
  }
  const match=path.match(/^\/api\/requests\/([0-9a-f-]{36})(\/restore)?$/i);
  if(!match)fail(404,'مسیر پیدا نشد.');
  const id=match[1],row=one.get(id);if(!row)fail(404,'درخواست پیدا نشد.');
  if(req.method==='POST'&&match[2]){
   const data=await body(req);fields(data,[]);
   if(!row.deleted)fail(409,'این درخواست حذف نشده است.');
   db.prepare('UPDATE requests SET deleted=0 WHERE id=?').run(id);
   return send(res,200,{requests:list()});
  }
  if(match[2])fail(405,'این روش برای مسیر مجاز نیست.');
  if(row.deleted)fail(404,'درخواست فعال پیدا نشد.');
  if(req.method==='PATCH'){
   const data=await body(req);fields(data,['name','done']);if(!Object.keys(data).length)fail(400,'تغییری ارسال نشده است.');
   const name=Object.hasOwn(data,'name')?nameOf(data.name):row.name;
   if(Object.hasOwn(data,'done')&&typeof data.done!=='boolean')fail(400,'وضعیت باید درست یا نادرست باشد.');
   const done=Object.hasOwn(data,'done')?Number(data.done):row.done;
   db.prepare('UPDATE requests SET name=?,done=? WHERE id=?').run(name,done,id);
   return send(res,200,{requests:list()});
  }
  if(req.method==='DELETE'){
   db.prepare('UPDATE requests SET deleted=1 WHERE id=?').run(id);
   return send(res,200,{requests:list()});
  }
  fail(405,'این روش برای مسیر مجاز نیست.');
 }catch(error){send(res,error.status||500,{error:error.status?error.message:'خطای سرور؛ دوباره ارتباط را بررسی کنید.'})}
});
const port=Number(process.env.API_PORT||3001);
server.listen(port,'127.0.0.1',()=>console.log('API: http://127.0.0.1:'+port+' | SQLite: '+dbPath));
function close(){server.close(()=>{db.close();process.exit(0)})}
process.on('SIGTERM',close);process.on('SIGINT',close);
