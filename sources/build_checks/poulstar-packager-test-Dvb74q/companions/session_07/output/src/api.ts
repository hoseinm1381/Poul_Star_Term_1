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
