export type RequestItem = { id: string; name: string; done: boolean };
export class ApiError extends Error { constructor(message: string, public status: number) { super(message); } }
export async function requestApi(path: string, method = 'GET', data?: unknown): Promise<RequestItem[]> {
 const controller = new AbortController();
 const timer = setTimeout(() => controller.abort(), 8000);
 try {
  const response = await fetch('/api' + path, { method, signal: controller.signal, headers: data === undefined ? {} : {'Content-Type':'application/json'}, body: data === undefined ? undefined : JSON.stringify(data) });
  const payload = await response.json();
  if (!response.ok) throw new ApiError(typeof payload.error === 'string' ? payload.error : 'پاسخ سرور معتبر نیست.', response.status);
  if (!Array.isArray(payload.requests) || payload.requests.some((item: RequestItem) => typeof item.id !== 'string' || typeof item.name !== 'string' || typeof item.done !== 'boolean')) throw new Error('ساختار پاسخ معتبر نیست.');
  const ids = payload.requests.map((item: RequestItem) => item.id);
  if (new Set(ids).size !== ids.length) throw new Error('شناسه تکراری در پاسخ.');
  return payload.requests;
 } finally { clearTimeout(timer); }
}
