import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';

import { requestApi, ApiError } from './api';
import type { RequestItem } from './api';
type Store = { requests: RequestItem[]; lastDeleted: { item: RequestItem; index: number } | null };
type View = 'home' | 'create' | 'manage';
type StatusFilter = 'all' | 'pending' | 'done';
type Editing = { id: string; name: string; error: string } | null;
const fa = (n: number) => String(n).replace(/[0-9]/g, d => '۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
const validateRequestName = (raw: string) => raw.trim();

export default function App() {
  const [store, setStore] = useState<Store>({ requests: [], lastDeleted: null });
  const [view, setView] = useState<View>('home');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [editing, setEditing] = useState<Editing>(null);
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);
  const searchRef = useRef<HTMLInputElement>(null);
  const firstRender = useRef(true);
  const { requests, lastDeleted } = store;
  const doneCount = requests.filter(item => item.done).length;
  // Derived display: filtering never removes data from the requests State.
  const visibleRequests = requests.filter(item =>
    item.name.toLocaleLowerCase('fa').includes(query.trim().toLocaleLowerCase('fa')) &&
    (statusFilter === 'all' || (statusFilter === 'done' ? item.done : !item.done))
  );
  useEffect(() => {
    if (firstRender.current) { firstRender.current = false; return; }
    document.getElementById('heading-' + view)?.focus();
  }, [view]);
  useEffect(() => {
    if (editing) document.getElementById('edit-' + editing.id)?.focus();
  }, [editing?.id]);
  useEffect(() => {
    if (confirmId) document.getElementById('cancel-delete-' + confirmId)?.focus();
  }, [confirmId]);

  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false);
  const [connectionError, setConnectionError] = useState('');
  const [hasLoaded, setHasLoaded] = useState(false);
  const inFlight = useRef(false);
  async function loadRequests() {
    if (inFlight.current) return;
    inFlight.current = true; setBusy(true);
    try { const rows = await requestApi('/requests'); setStore(previous => ({...previous, requests: rows})); setHasLoaded(true); setReady(true); setConnectionError(''); }
    catch { setReady(false); setConnectionError('ارتباط با سرور برقرار نشد. پس از بررسی ارتباط، دوباره دریافت کن.'); }
    finally { inFlight.current = false; setBusy(false); }
  }
  useEffect(() => { void loadRequests(); }, []);
  async function change(path: string, method: string, data: unknown, success: (rows: RequestItem[]) => void) {
    if (inFlight.current || !ready) return;
    inFlight.current = true; setBusy(true);
    try { const rows = await requestApi(path, method, data); success(rows); setConnectionError(''); }
    catch (e) {
      if (e instanceof ApiError && e.status >= 400 && e.status < 500) {
        setConnectionError(e.message);
      } else {
        setReady(false);
        setConnectionError('پاسخ ذخیره دریافت نشد؛ نتیجه قطعی نیست. ابتدا دوباره فهرست را دریافت و وضعیت درخواست را بررسی کن.');
      }
    } finally { inFlight.current = false; setBusy(false); }
  }
  function register(event: FormEvent) {
    event.preventDefault(); setSuccess('');
    const cleaned = validateRequestName(name);
    if (!cleaned || cleaned.length > 80) { setError('نام وسیله را بنویس؛ حداکثر ۸۰ نویسه.'); inputRef.current?.focus(); return; }
    setError('');
    void change('/requests', 'POST', {name: cleaned}, rows => {
      setStore(previous => ({...previous, requests: rows}));
      setName(''); setSuccess('درخواست «' + cleaned + '» در سرور ذخیره شد.'); inputRef.current?.focus();
    });
  }
  function toggleRequest(id: string) {
    const item = requests.find(row => row.id === id); if (!item) return;
    void change('/requests/' + id, 'PATCH', {done: !item.done}, rows => setStore(previous => ({...previous, requests: rows})));
  }
  function saveName(id: string) {
    if (!editing || editing.id !== id) return;
    const cleaned = validateRequestName(editing.name);
    if (!cleaned || cleaned.length > 80) { setEditing({...editing, error: 'نام درخواست را بنویس؛ حداکثر ۸۰ نویسه.'}); return; }
    void change('/requests/' + id, 'PATCH', {name: cleaned}, rows => {
      setStore(previous => ({...previous, requests: rows})); setEditing(null); searchRef.current?.focus();
    });
  }
  function removeRequest(id: string) {
    const index = requests.findIndex(item => item.id === id); if (index < 0) return;
    const item = requests[index];
    void change('/requests/' + id, 'DELETE', undefined, rows => {
      setStore({requests: rows, lastDeleted: {item, index}});
      setConfirmId(null); setEditing(null); setFeedback('حذف در سرور انجام شد؛ آخرین حذف این نوبت قابل بازگردانی است.'); searchRef.current?.focus();
    });
  }
  function undoDelete() {
    if (!lastDeleted) return;
    void change('/requests/' + lastDeleted.item.id + '/restore', 'POST', {}, rows => {
      setStore({requests: rows, lastDeleted: null}); setFeedback('درخواست در سرور بازگردانده شد.'); searchRef.current?.focus();
    });
  }
  const labels: Record<View, string> = { home: 'خانه', create: 'ثبت درخواست', manage: 'مدیریت درخواست‌ها' };
  return <main>
    <header><h1>درخواست وسایل کلاس</h1><p>اینجا می‌توانیم درخواست وسایل کلاس را ثبت کنیم.</p></header>
    <div className="connection" aria-live="polite">
      {busy && <p role="status">در حال ارتباط با سرور…</p>}
      {connectionError && <p role="alert">{connectionError}</p>}
      {(!ready || connectionError) && <button type="button" disabled={busy} onClick={() => void loadRequests()}>دریافت دوباره فهرست</button>}
    </div>
    <nav aria-label="صفحه‌های برنامه">{(['home', 'create', 'manage'] as View[]).map(key =>
      <button key={key} type="button" aria-controls={'view-' + key} aria-current={view === key ? 'page' : undefined} onClick={() => setView(key)}>{labels[key]}</button>
    )}</nav>
    <section id="view-home" hidden={view !== 'home'} className="app-view" aria-labelledby="heading-home">
      <h2 id="heading-home" tabIndex={-1}>از اینجا شروع کن</h2><p>یک درخواست ثبت کن؛ بعد در مدیریت، پیدایش کن و وضعیتش را تغییر بده.</p>
      <div className="summary-cards"><div>کل درخواست‌ها<strong id="total-count">{hasLoaded ? fa(requests.length) : '-'}</strong></div><div>انجام‌شده<strong id="done-count">{hasLoaded ? fa(doneCount) : '-'}</strong></div></div>
      <button type="button" onClick={() => setView('create')}>شروع ثبت درخواست</button><button type="button" onClick={() => setView('manage')}>رفتن به مدیریت</button>
    </section>
    <section id="view-create" hidden={view !== 'create'} className="app-view" aria-labelledby="heading-create">
      <h2 id="heading-create" tabIndex={-1}>ثبت درخواست</h2><p>نام وسیله را بنویس؛ بعد درخواستت را در مدیریت پیدا کن.</p>
      <form onSubmit={register} noValidate><fieldset disabled={busy || !ready}><label htmlFor="item-name">نام وسیله</label>
        <input id="item-name" ref={inputRef} value={name} onChange={e => setName(e.target.value)} maxLength={80} placeholder="مثل: کابل برای کلاس" aria-required="true" aria-invalid={Boolean(error)} aria-describedby="error-message" />
        <p id="error-message" className="error" role="alert">{error}</p><button type="submit">ثبت درخواست</button>
      </fieldset></form>
      <p id="registered-message" role="status">{success}</p><button type="button" onClick={() => setView('manage')}>مشاهده درخواست‌ها</button>
    </section>
    <section id="view-manage" hidden={view !== 'manage'} className="app-view" aria-labelledby="heading-manage">
      <h2 id="heading-manage" tabIndex={-1}>درخواست‌ها</h2><label htmlFor="search-name">جست‌وجوی درخواست</label>
      <input id="search-name" ref={searchRef} type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="بخشی از نام را بنویس" />
      <label htmlFor="status-filter" className="filter-label">نمایش وضعیت</label>
      <select id="status-filter" value={statusFilter} onChange={e => setStatusFilter(e.target.value as StatusFilter)}>
        <option value="all">همه</option><option value="pending">در انتظار</option><option value="done">انجام‌شده</option>
      </select>
      {!hasLoaded ? <p>فهرست هنوز از سرور دریافت نشده است.</p> : requests.length === 0 ? <><p id="empty-message" className="empty">هنوز درخواستی نداریم؛ از ثبت درخواست شروع کن.</p><button type="button" onClick={() => setView('create')}>اولین درخواست را ثبت کن</button></> :
        visibleRequests.length === 0 && <p id="no-results" className="empty" role="status">درخواستی با این جست‌وجو و وضعیت پیدا نشد؛ عبارت را پاک کن یا وضعیت را روی همه بگذار.</p>}
      <button id="undo-delete" type="button" disabled={!lastDeleted || busy || !ready} onClick={undoDelete}>بازگرداندن آخرین حذف</button><p id="delete-feedback" role="status">{feedback}</p>
      <ul id="requests">{visibleRequests.map(item =>
        <li key={item.id} className={item.done ? 'done' : ''}>
          <span className="request-title">{item.name}</span><span className="status" aria-live="polite">{item.done ? 'انجام شد' : 'ثبت شد'}</span>
          <button className="toggle" type="button" disabled={busy || !ready} aria-label={(item.done ? 'بازگردان: ' : 'انجام شد: ') + item.name} aria-pressed={item.done} onClick={() => toggleRequest(item.id)}>{item.done ? 'بازگردان' : 'انجام شد'}</button>
          <button className="edit-button" type="button" disabled={editing?.id === item.id || busy || !ready} aria-label={'ویرایش: ' + item.name} onClick={() => { setConfirmId(null); setEditing({ id: item.id, name: item.name, error: '' }); }}>ویرایش</button>
          <button className="delete-button" type="button" disabled={busy || !ready} aria-label={'حذف: ' + item.name} onClick={() => { setEditing(null); setConfirmId(item.id); }}>حذف</button>
          {editing?.id === item.id && <div className="edit-panel"><label htmlFor={'edit-' + item.id}>نام جدید درخواست</label>
            <input id={'edit-' + item.id} className="edit-input" disabled={busy} aria-label={'نام جدید درخواست: ' + item.name} aria-invalid={Boolean(editing.error)} aria-describedby={'edit-error-' + item.id} value={editing.name} onChange={e => setEditing({ ...editing, name: e.target.value })} maxLength={80} onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); saveName(item.id); } if (e.key === 'Escape') { setEditing(null); searchRef.current?.focus(); } }} />
            <p id={'edit-error-' + item.id} className="error" role="alert">{editing.error}</p>
            <button type="button" disabled={busy || !ready} onClick={() => saveName(item.id)}>ذخیره</button><button type="button" disabled={busy} onClick={() => { setEditing(null); searchRef.current?.focus(); }}>انصراف</button>
          </div>}
          {confirmId === item.id && <div className="confirm-delete"><p>این درخواست حذف شود؟</p><button type="button" disabled={busy || !ready} onClick={() => removeRequest(item.id)}>تأیید حذف</button><button id={'cancel-delete-' + item.id} type="button" disabled={busy} onClick={() => { setConfirmId(null); searchRef.current?.focus(); }}>لغو حذف</button></div>}
        </li>
      )}</ul>
    </section>
    <p className="note">نام و وضعیت درخواست‌ها در پایگاه داده همین سیستم ذخیره می‌شوند؛ هنوز حساب کاربری نداریم. فرصت بازگردانی آخرین حذفِ این نوبت با بازکردن دوباره صفحه پاک می‌شود.</p>
  </main>;
}
