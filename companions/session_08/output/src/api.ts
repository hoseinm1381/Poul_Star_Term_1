export type RequestItem = { id: string; name: string; done: boolean; owner_id: string | null; ownerName: string | null };
export class ApiError extends Error { constructor(message: string, public status: number) { super(message); } }
export async function requestApi(path: string, method = 'GET', data?: unknown): Promise<RequestItem[]> {
 const controller = new AbortController();
 const timer = setTimeout(() => controller.abort(), 8000);
 try {
  const response = await fetch('/api' + path, { method, signal: controller.signal, headers: {...(method==='GET'?{}:{'X-Poulstar-Action':'1'}),...(data === undefined ? {} : {'Content-Type':'application/json'})}, body: data === undefined ? undefined : JSON.stringify(data) });
  const payload = await response.json();
  if (!response.ok) throw new ApiError(typeof payload.error === 'string' ? payload.error : 'پاسخ سرور معتبر نیست.', response.status);
  if (!Array.isArray(payload.requests) || payload.requests.some((item: RequestItem) => typeof item.id !== 'string' || typeof item.name !== 'string' || typeof item.done !== 'boolean')) throw new Error('ساختار پاسخ معتبر نیست.');
  const ids = payload.requests.map((item: RequestItem) => item.id);
  if (new Set(ids).size !== ids.length) throw new Error('شناسه تکراری در پاسخ.');
  return payload.requests;
 } finally { clearTimeout(timer); }
}

export type User = {id:string;username:string;role:'student'|'manager'};
export async function authApi(path:string,method='GET',data?:unknown):Promise<{user?:User}> {
 const response=await fetch('/api/auth/'+path,{method,signal:AbortSignal.timeout(8000),headers:{...(method==='GET'?{}:{'X-Poulstar-Action':'1'}),...(data?{'Content-Type':'application/json'}:{})},body:data?JSON.stringify(data):undefined});
 const payload=await response.json();if(!response.ok)throw new ApiError(typeof payload.error==='string'?payload.error:'پاسخ معتبر نیست.',response.status);
 if(['me','login'].includes(path)&&(!payload.user||typeof payload.user.id!=='string'||typeof payload.user.username!=='string'||!['student','manager'].includes(payload.user.role)))throw new Error('حساب معتبر دریافت نشد.');return payload;
}

export type AiUsage={mode:'live'|'fixture'|'off';enabled:boolean;used:number;remaining:number;globalRemaining:number;reservedUsd:number;budgetUsd:number};
export type Suggestion={suggestedName:string;question:string};
export async function aiApi(path:string,method='GET',data?:unknown):Promise<{suggestion?:Suggestion;mode?:string;usage?:AiUsage}&Partial<AiUsage>>{
 const r=await fetch('/api/ai/'+path,{method,signal:AbortSignal.timeout(15000),headers:{...(method==='GET'?{}:{'X-Poulstar-Action':'1'}),...(data?{'Content-Type':'application/json'}:{})},body:data?JSON.stringify(data):undefined});const p=await r.json();
 if(!r.ok)throw new ApiError(typeof p.error==='string'?p.error:'پاسخ کمک هوشمند معتبر نیست.',r.status);
 const u=path==='status'?p:p.usage;
 if(!u||!['live','fixture','off'].includes(u.mode)||typeof u.enabled!=='boolean'||!Number.isFinite(u.remaining)||!Number.isFinite(u.globalRemaining)||!Number.isFinite(u.reservedUsd)||!Number.isFinite(u.budgetUsd))throw new Error('ساختار مصرف معتبر نیست.');
 if(path==='suggest'&&(!p.suggestion||typeof p.suggestion.suggestedName!=='string'||!p.suggestion.suggestedName.trim()||p.suggestion.suggestedName.length>80||typeof p.suggestion.question!=='string'||p.suggestion.question.length>120))throw new Error('پیشنهاد معتبر نیست.');return p;
}
