import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';

type RequestItem = { id: string; name: string; done: boolean };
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

  function register(event: FormEvent) {
    event.preventDefault();
    const cleaned = validateRequestName(name);
    if (!cleaned) { setError('نام وسیله را بنویس'); setSuccess(''); inputRef.current?.focus(); return; }
    const item: RequestItem = { id: crypto.randomUUID(), name: cleaned, done: false };
    setStore(previous => ({ ...previous, requests: [...previous.requests, item] }));
    setName(''); setError(''); setSuccess('درخواست «' + cleaned + '» ثبت شد؛ برای پیگیری به مدیریت برو.');
    inputRef.current?.focus();
  }
  // Click -> handler -> immutable State update -> React displays the new data.
  function toggleRequest(target: RequestItem) {
    const done = !target.done;
    setStore(previous => ({
      ...previous,
      requests: previous.requests.map(item => item.id === target.id ? { ...item, done } : item)
    }));
    setFeedback('«' + target.name + '» ' + (done ? 'به وضعیت انجام‌شده رفت.' : 'به وضعیت در انتظار برگشت.'));
  }
  function saveName(id: string) {
    if (!editing || editing.id !== id) return;
    const cleaned = validateRequestName(editing.name);
    if (!cleaned) { setEditing({ ...editing, error: 'نام درخواست را بنویس' }); document.getElementById('edit-' + id)?.focus(); return; }
    setStore(previous => ({ ...previous, requests: previous.requests.map(item => item.id === id ? { ...item, name: cleaned } : item) }));
    setEditing(null); searchRef.current?.focus();
  }
  function removeRequest(id: string) {
    setStore(previous => {
      const index = previous.requests.findIndex(item => item.id === id);
      if (index < 0) return previous;
      return { requests: previous.requests.filter(item => item.id !== id), lastDeleted: { item: previous.requests[index], index } };
    });
    setConfirmId(null); setEditing(null);
    setFeedback('درخواست حذف شد؛ می‌توانید آخرین حذف را برگردانید.'); searchRef.current?.focus();
  }
  function undoDelete() {
    setStore(previous => {
      if (!previous.lastDeleted) return previous;
      const next = [...previous.requests];
      next.splice(Math.min(previous.lastDeleted.index, next.length), 0, previous.lastDeleted.item);
      return { requests: next, lastDeleted: null };
    });
    setFeedback('آخرین حذف بازگردانده شد.'); searchRef.current?.focus();
  }
  const labels: Record<View, string> = { home: 'خانه', create: 'ثبت درخواست', manage: 'مدیریت درخواست‌ها' };
  return <main>
    <header><h1>درخواست وسایل کلاس</h1><p>اینجا می‌توانیم درخواست وسایل کلاس را ثبت کنیم.</p></header>
    <nav aria-label="صفحه‌های برنامه">{(['home', 'create', 'manage'] as View[]).map(key =>
      <button key={key} type="button" aria-controls={'view-' + key} aria-current={view === key ? 'page' : undefined} onClick={() => setView(key)}>{labels[key]}</button>
    )}</nav>
    <p id="shared-total-count">کل درخواست‌ها: <strong>{fa(requests.length)}</strong></p>
    <section id="view-home" hidden={view !== 'home'} className="app-view" aria-labelledby="heading-home">
      <h2 id="heading-home" tabIndex={-1}>از اینجا شروع کن</h2><p>یک درخواست ثبت کن؛ بعد در مدیریت، پیدایش کن و وضعیتش را تغییر بده.</p>
      <div className="summary-cards"><div>کل درخواست‌ها<strong id="total-count">{fa(requests.length)}</strong></div><div>انجام‌شده<strong id="done-count">{fa(doneCount)}</strong></div></div>
      <button type="button" onClick={() => setView('create')}>شروع ثبت درخواست</button><button type="button" onClick={() => setView('manage')}>رفتن به مدیریت</button>
    </section>
    <section id="view-create" hidden={view !== 'create'} className="app-view" aria-labelledby="heading-create">
      <h2 id="heading-create" tabIndex={-1}>ثبت درخواست</h2><p>نام وسیله را بنویس؛ بعد درخواستت را در مدیریت پیدا کن.</p>
      <form onSubmit={register} noValidate><label htmlFor="item-name">نام وسیله</label>
        <input id="item-name" ref={inputRef} value={name} onChange={e => setName(e.target.value)} maxLength={80} placeholder="مثل: کابل برای کلاس" aria-required="true" aria-invalid={Boolean(error)} aria-describedby="error-message" />
        <p id="error-message" className="error" role="alert">{error}</p><button type="submit">ثبت درخواست</button>
      </form>
      <p id="registered-message" role="status">{success}</p><button type="button" onClick={() => setView('manage')}>مشاهده درخواست‌ها</button>
    </section>
    <section id="view-manage" hidden={view !== 'manage'} className="app-view" aria-labelledby="heading-manage">
      <h2 id="heading-manage" tabIndex={-1}>درخواست‌ها</h2><label htmlFor="search-name">جست‌وجوی درخواست</label>
      <input id="search-name" ref={searchRef} type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="بخشی از نام را بنویس" />
      <label htmlFor="status-filter" className="filter-label">نمایش وضعیت</label>
      <select id="status-filter" value={statusFilter} onChange={e => setStatusFilter(e.target.value as StatusFilter)}>
        <option value="all">همه</option><option value="pending">در انتظار</option><option value="done">انجام‌شده</option>
      </select>
      {requests.length === 0 ? <><p id="empty-message" className="empty">هنوز درخواستی نداریم؛ از ثبت درخواست شروع کن.</p><button type="button" onClick={() => setView('create')}>اولین درخواست را ثبت کن</button></> :
        visibleRequests.length === 0 && <p id="no-results" className="empty" role="status">درخواستی با این جست‌وجو و وضعیت پیدا نشد؛ عبارت را پاک کن یا وضعیت را روی همه بگذار.</p>}
      <button id="undo-delete" type="button" disabled={!lastDeleted} onClick={undoDelete}>بازگرداندن آخرین حذف</button><p id="delete-feedback" role="status">{feedback}</p>
      <ul id="requests">{visibleRequests.map(item =>
        <li key={item.id} className={item.done ? 'done' : ''}>
          <span className="request-title">{item.name}</span><span className="status" aria-live="polite">{item.done ? 'انجام شد' : 'ثبت شد'}</span>
          <button className="toggle" type="button" aria-label={(item.done ? 'بازگردان: ' : 'انجام شد: ') + item.name} aria-pressed={item.done} onClick={() => toggleRequest(item)}>{item.done ? 'بازگردان' : 'انجام شد'}</button>
          <button className="edit-button" type="button" disabled={editing?.id === item.id} aria-label={'ویرایش: ' + item.name} onClick={() => { setConfirmId(null); setEditing({ id: item.id, name: item.name, error: '' }); }}>ویرایش</button>
          <button className="delete-button" type="button" aria-label={'حذف: ' + item.name} onClick={() => { setEditing(null); setConfirmId(item.id); }}>حذف</button>
          {editing?.id === item.id && <div className="edit-panel"><label htmlFor={'edit-' + item.id}>نام جدید درخواست</label>
            <input id={'edit-' + item.id} className="edit-input" aria-label={'نام جدید درخواست: ' + item.name} aria-invalid={Boolean(editing.error)} aria-describedby={'edit-error-' + item.id} value={editing.name} onChange={e => setEditing({ ...editing, name: e.target.value })} maxLength={80} onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); saveName(item.id); } if (e.key === 'Escape') { setEditing(null); searchRef.current?.focus(); } }} />
            <p id={'edit-error-' + item.id} className="error" role="alert">{editing.error}</p>
            <button type="button" onClick={() => saveName(item.id)}>ذخیره</button><button type="button" onClick={() => { setEditing(null); searchRef.current?.focus(); }}>انصراف</button>
          </div>}
          {confirmId === item.id && <div className="confirm-delete"><p>این درخواست حذف شود؟</p><button type="button" onClick={() => removeRequest(item.id)}>تأیید حذف</button><button id={'cancel-delete-' + item.id} type="button" onClick={() => { setConfirmId(null); searchRef.current?.focus(); }}>لغو حذف</button></div>}
        </li>
      )}</ul>
    </section>
    <p className="note">این نمونه آموزشی است؛ با تازه‌کردن یا بستن صفحه، درخواست‌ها پاک می‌شوند.</p>
  </main>;
}
