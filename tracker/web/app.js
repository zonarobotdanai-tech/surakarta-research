'use strict';

/* =====================================================================
   Research Tracker — front end
   ===================================================================== */

const S = {
  seed: null, st: null, files: new Set(), mode: 'app',
  view: 'today', readerId: null, frameId: null,
  open: new Set(),                       // open <details> in task lists
  lib: { q: '', cat: 'all', pri: 'all', status: 'all', wu: false },
  logDate: null, vocabQ: '', vocabFilter: 'all', flash: null,
  saveT: null, pending: false, pop: null, pendingSel: null, importId: null,
  tcache: new Map(),
};

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = n => String(n).padStart(2, '0');
const todayStr = () => { const d = new Date(); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const parseD = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
const daysUntil = s => Math.round((parseD(s) - parseD(todayStr())) / 86400000);
const fmtD = (s, o = { weekday: 'short', day: 'numeric', month: 'short' }) => parseD(s).toLocaleDateString('en-GB', o);
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const trunc = (s, n) => (s = String(s ?? '')).length > n ? s.slice(0, n - 1) + '…' : s;
const pct = (a, b) => b ? Math.round(100 * a / b) : 0;
const byDate = (a, b) => a.date.localeCompare(b.date) || typeOrder(a) - typeOrder(b);
const typeOrder = t => ['learn', 'build', 'explain', 'project', 'milestone'].indexOf(t.type);

const TYPES = { learn: 'Learn', build: 'Learn + Build', explain: 'Explain', project: 'Build', milestone: 'Milestone' };
const PRI = { core: 'Core', rec: 'Recommended', opt: 'Optional' };
const STATUS = { todo: 'To read', reading: 'Reading', done: 'Done' };
const KIND = { paper: 'Paper', book: 'Book', web: 'Web page', code: 'Code', video: 'Video', report: 'Report', thesis: 'Thesis' };
const TITLES = {
  today: 'Today', plan: 'Plan & To-Do', library: 'Library', reader: 'Reader', log: 'Learning Log',
  check: 'Weekly Check', vocab: 'Vocabulary', title: 'Research Title', research: 'Research',
  rl: 'RL Roadmap', jr: 'Jurnal Roadmap', note: 'Catatan materi',
};
const LOGF = [
  ['learned', 'What did I learn today?', 'Explain it in your own words, as if to a friend.'],
  ['confused', 'What is still confusing?', 'Be honest: these are the gaps to close before anyone else finds them.'],
  ['question', 'One question for tomorrow', 'One concrete question to answer tomorrow.'],
];

/* ---------------------------------------------------------------------
   Server API + state
   --------------------------------------------------------------------- */
async function api(path, opts = {}) {
  const headers = typeof opts.body === 'string' ? { 'Content-Type': 'application/json' } : {};
  let r;
  try { r = await fetch(path, { headers, ...opts }); }
  catch (e) { return { error: 'The app server is not reachable. Is the app still running?' }; }
  let data = {};
  try { data = await r.json(); } catch (e) { /* not json */ }
  if (!r.ok && !data.error) data.error = 'HTTP ' + r.status;
  return data;
}

function merge(seed, st) {
  st = st && typeof st === 'object' ? st : {};
  st.version = 1;
  st.tasks = st.tasks || [];
  st.deletedTasks = st.deletedTasks || [];
  const have = new Map(st.tasks.map(t => [t.id, t]));
  for (const t of seed.tasks) {
    const cur = have.get(t.id);
    if (cur) {
      for (const k of ['week', 'type', 'title', 'details', 'output', 'resources']) cur[k] = t[k];
      if (!cur.userDate) cur.date = t.date;
    } else if (!st.deletedTasks.includes(t.id)) {
      st.tasks.push({ ...t, done: false, notes: '' });
    }
  }
  st.resourceData = st.resourceData || {};
  st.customResources = st.customResources || [];
  st.quiz = st.quiz || {};
  st.videos = st.videos || {};
  st.log = st.log || {};
  st.vocab = st.vocab || [];
  st.titleIdeas = st.titleIdeas || [];
  if (typeof st.finalTitle !== 'string') st.finalTitle = '';
  st.research = st.research || {};
  st.research.done = st.research.done || {};
  st.research.notes = st.research.notes || {};
  st.research.custom = st.research.custom || [];
  st.rl = st.rl || {};
  st.rl.done = st.rl.done || {};
  st.rl.notes = st.rl.notes || {};
  st.jr = st.jr || {};
  st.jr.done = st.jr.done || {};
  st.jr.notes = st.jr.notes || {};
  return st;
}

function save(now) {
  setSave('saving');
  S.pending = true;
  clearTimeout(S.saveT);
  S.saveT = setTimeout(async () => {
    const r = await api('/api/state', { method: 'PUT', body: JSON.stringify(S.st) });
    S.pending = false;
    setSave(r.error ? 'error' : 'ok');
  }, now ? 0 : 450);
}
function setSave(s) {
  const el = $('#saveStatus');
  el.className = s === 'saving' ? 'saving' : s === 'error' ? 'error' : '';
  el.textContent = s === 'saving' ? 'Saving…' : s === 'error' ? 'Could not save — is the app still running?' : 'All changes saved';
}
window.addEventListener('beforeunload', () => {
  if (S.pending) navigator.sendBeacon('/api/state', new Blob([JSON.stringify(S.st)], { type: 'application/json' }));
});

function resources() { return [...S.seed.resources, ...S.st.customResources]; }
function resById(id) { return resources().find(r => r.id === id); }
function resData(id) { return (S.st.resourceData[id] = S.st.resourceData[id] || { status: 'todo', notes: '' }); }
function shortTitle(r) {
  const i = r.title.indexOf(':');
  return i > 0 && i < 42 ? r.title.slice(0, i) : r.title;
}
function task(id) { return S.st.tasks.find(t => t.id === id); }
function weekOf(dateStr) {
  const ws = S.seed.weeks;
  return ws.find(w => dateStr >= w.start && dateStr <= w.end) || (dateStr < ws[0].start ? ws[0] : ws[ws.length - 1]);
}

/* ---------------------------------------------------------------------
   Routing + rendering
   --------------------------------------------------------------------- */
function go(view, arg) { location.hash = '#/' + view + (arg ? '/' + encodeURIComponent(arg) : ''); }
function route() {
  const parts = location.hash.replace(/^#\/?/, '').split('/');
  S.view = TITLES[parts[0]] ? parts[0] : 'today';
  if (S.view === 'reader' && parts[1]) S.readerId = decodeURIComponent(parts[1]);
  if (S.view === 'note') S.noteId = decodeURIComponent(parts[1] || '');
  render();
}

function render() {
  $$('#nav button').forEach(b => b.classList.toggle('active', b.dataset.view === S.view));
  $('#crumb').textContent = TITLES[S.view];
  renderChips();
  const reader = S.view === 'reader';
  $('#view').hidden = reader;
  $('#reader').hidden = !reader;
  if (reader) renderReader();
  else {
    const y = $('#view').scrollTop;
    $('#view').innerHTML = `<div class="wrap">${VIEWS[S.view]()}</div>`;
    $('#view').scrollTop = y;
    if (S.view === 'note') loadNote();
  }
  hideSelBtn();
}

function renderChips() {
  const m = S.seed.milestones;
  const e = daysUntil(m.email), a = daysUntil(m.acgInternal);
  const title = S.st.finalTitle.trim();
  let h = `<span class="chip link" data-go="title" title="Open the Research Title page">${title
    ? `Title: <b>${esc(trunc(title, 46))}</b>` : 'Research title: <b>not decided yet</b>'} ✎</span>`;
  h += `<span class="chip ${e >= 0 && e <= 7 ? 'red' : ''}">Email Prof. Wu (7 Jan): <b>${dayWord(e)}</b></span>`;
  h += `<span class="chip">ACG, optional (14 Jan): <b>${dayWord(a)}</b></span>`;
  $('#chips').innerHTML = h;
}
function dayWord(n) { return n > 1 ? `in ${n} days` : n === 1 ? 'tomorrow' : n === 0 ? 'today' : `${-n} days ago`; }

/* ---------- shared pieces ---------- */
function taskHTML(t) {
  const overdue = !t.done && t.date < todayStr();
  const res = (t.resources || []).map(resById).filter(Boolean);
  return `<div class="task ${t.done ? 'done' : ''}" data-task="${esc(t.id)}">
    <input type="checkbox" data-act="toggle" ${t.done ? 'checked' : ''} aria-label="Mark as done">
    <div class="task-main">
      <div class="task-top">
        <span class="task-date ${overdue ? 'overdue' : ''}">${fmtD(t.date)}</span>
        <span class="badge type-${esc(t.type)}">${TYPES[t.type] || esc(t.type)}</span>
        <span class="task-title">${esc(t.title)}</span>
      </div>
      ${t.output && t.output !== '—' ? `<div class="task-out">Output: ${esc(t.output)}</div>` : ''}
      <details data-open="${esc(t.id)}" ${S.open.has(t.id) ? 'open' : ''}>
        <summary>Details, resources &amp; notes${t.notes ? ' ●' : ''}</summary>
        ${t.details ? `<div class="det">${esc(t.details)}</div>` : ''}
        ${res.length ? `<div>${res.map(resChip).join('')}</div>` : ''}
        <textarea data-act="task-notes" placeholder="Your notes for this task…">${esc(t.notes || '')}</textarea>
        <div class="row">
          <span class="small muted">Date</span>
          <input type="date" data-act="task-date" value="${esc(t.date)}">
          <button class="btn ghost" data-act="task-del">Delete task</button>
        </div>
      </details>
    </div>
  </div>`;
}
function resChip(r) {
  const icon = S.files.has(r.id) ? '📄' : r.pdf ? '⬇' : '↗';
  return `<button class="res-chip" data-act="open-res" data-res="${esc(r.id)}" title="${esc(r.title)}">${icon} ${esc(trunc(shortTitle(r), 46))}</button>`;
}
function bar(done, total) { return `<div class="bar"><i style="width:${pct(done, total)}%"></i></div>`; }
function weekStats(wid) { const ts = S.st.tasks.filter(t => t.week === wid); return [ts.filter(t => t.done).length, ts.length]; }
function logHas(d) { const e = S.st.log[d]; return e && LOGF.some(([k]) => (e[k] || '').trim()); }
function streak() {
  let d = parseD(todayStr()), n = 0;
  const key = x => `${x.getFullYear()}-${pad(x.getMonth() + 1)}-${pad(x.getDate())}`;
  if (!logHas(key(d))) d.setDate(d.getDate() - 1);
  while (logHas(key(d))) { n++; d.setDate(d.getDate() - 1); }
  return n;
}
function logFields(date) {
  const e = S.st.log[date] || {};
  return LOGF.map(([k, label, ph]) => `<div class="field"><label>${label}</label>
    <textarea data-act="log" data-date="${date}" data-field="${k}" placeholder="${esc(ph)}">${esc(e[k] || '')}</textarea></div>`).join('');
}

/* ---------------------------------------------------------------------
   Views
   --------------------------------------------------------------------- */
const VIEWS = {};

VIEWS.today = () => {
  const t = todayStr();
  const tasks = S.st.tasks;
  const todays = tasks.filter(x => x.date === t).sort(byDate);
  const overdue = tasks.filter(x => x.date < t && !x.done).sort(byDate);
  const upcoming = tasks.filter(x => x.date > t).sort(byDate).slice(0, 4);
  const done = tasks.filter(x => x.done).length;
  const w = weekOf(t);
  const [wd, wt] = weekStats(w.id);
  const reading = resources().filter(r => resData(r.id).status === 'reading');
  const words = S.st.vocab.length, mastered = S.st.vocab.filter(v => v.mastered).length;
  return `
    <h1>${fmtD(t, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</h1>
    <p class="sub">${esc(w.name)} · ${esc(w.goal)}</p>
    <div class="grid k4">
      <div class="card stat"><div class="label">Overall progress</div><div class="value">${done}/${tasks.length}</div>${bar(done, tasks.length)}</div>
      <div class="card stat"><div class="label">${esc(w.name)}</div><div class="value">${wd}/${wt}</div>${bar(wd, wt)}</div>
      <div class="card stat"><div class="label">Learning-log streak</div><div class="value">${streak()} ${streak() === 1 ? 'day' : 'days'}</div><div class="note">Write a few lines every day.</div></div>
      <div class="card stat"><div class="label">Vocabulary</div><div class="value">${words}</div><div class="note">${mastered} mastered</div></div>
    </div>
    ${overdue.length ? `<h2>Overdue <span class="muted small">(${overdue.length})</span></h2><div class="tasks">${overdue.map(taskHTML).join('')}</div>` : ''}
    <h2>Today's tasks</h2>
    ${todays.length ? `<div class="tasks">${todays.map(taskHTML).join('')}</div>` : `<div class="empty">No tasks planned for today.</div>`}
    <div class="grid k2" style="margin-top:22px">
      <div class="card"><h3 style="margin-bottom:10px">Learning log — today</h3>${logFields(t)}</div>
      <div>
        <div class="card" style="margin-bottom:14px"><h3 style="margin-bottom:8px">Coming up</h3>
          ${upcoming.length ? upcoming.map(u => `<div class="small" style="margin:5px 0"><span class="badge type-${u.type}">${TYPES[u.type]}</span> <b>${fmtD(u.date)}</b> · ${esc(u.title)}</div>`).join('') : '<div class="empty">Nothing planned.</div>'}
        </div>
        <div class="card"><h3 style="margin-bottom:8px">Currently reading</h3>
          ${reading.length ? reading.map(resChip).join('') : '<div class="empty">Nothing yet. Set a resource to “Reading” in the Library.</div>'}
        </div>
      </div>
    </div>`;
};

VIEWS.plan = () => {
  const p = S.seed.principles;
  const weeks = S.seed.weeks.map(w => {
    const ts = S.st.tasks.filter(t => t.week === w.id).sort(byDate);
    const [d, n] = weekStats(w.id);
    return `<section class="week">
      <div class="week-head">
        <div><h2>${esc(w.name)} <span class="muted small">${esc(w.range)}</span></h2><p class="week-goal">${esc(w.goal)}</p></div>
        <div class="week-prog">${d}/${n} done${bar(d, n)}</div>
      </div>
      <div class="tasks">${ts.map(taskHTML).join('')}</div>
      <div class="add-task" data-week="${w.id}">
        <input type="date" value="${w.start > todayStr() ? w.start : (todayStr() <= w.end ? todayStr() : w.end)}" data-f="date">
        <select data-f="type">${Object.entries(TYPES).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select>
        <input type="text" placeholder="Add your own task to ${esc(w.name)}…" data-f="title" data-enter="add-task">
        <button class="btn" data-act="add-task">Add</button>
      </div>
    </section>`;
  }).join('');
  return `<h1>Plan &amp; To-Do</h1>
    <p class="sub">Learn → build → explain. Each task opens to show details, linked resources and your notes.</p>
    <details class="card" style="margin-bottom:22px" ${S.open.has('principles') ? 'open' : ''} data-open="principles">
      <summary style="cursor:pointer;font-weight:600">Rules for this plan (lessons from the last presentation)</summary>
      <ul class="principles" style="margin-top:10px">${p.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
    </details>
    ${weeks}`;
};

VIEWS.library = () => {
  const cats = S.seed.categories;
  const all = resources();
  const nLocal = all.filter(r => S.files.has(r.id)).length;
  const nDl = all.filter(r => r.pdf && !S.files.has(r.id)).length;
  return `<h1>Library</h1>
    <p class="sub">${all.length} resources · ${nLocal} PDFs on this computer. Prof. Wu's papers come first. Core = read during this plan.</p>
    <div class="toolbar">
      <input type="search" placeholder="Search title, author, venue…" value="${esc(S.lib.q)}" data-act="lib-q">
      <select data-act="lib-cat"><option value="all">All categories</option>${cats.map(c => `<option value="${c.id}" ${S.lib.cat === c.id ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select>
      <select data-act="lib-pri"><option value="all">Any priority</option>${Object.entries(PRI).map(([k, v]) => `<option value="${k}" ${S.lib.pri === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
      <select data-act="lib-status"><option value="all">Any status</option>${Object.entries(STATUS).map(([k, v]) => `<option value="${k}" ${S.lib.status === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
      <button class="btn primary" data-act="dl-all" ${nDl ? '' : 'disabled'}>⬇ Download all available PDFs${nDl ? ` (${nDl})` : ''}</button>
    </div>
    <div id="libGrid">${libGrid()}</div>`;
};
function libGrid() {
  const q = S.lib.q.trim().toLowerCase();
  const order = { core: 0, rec: 1, opt: 2 };
  const list = resources().filter(r =>
    (S.lib.cat === 'all' || r.cat === S.lib.cat) &&
    (S.lib.pri === 'all' || r.priority === S.lib.pri) &&
    (S.lib.status === 'all' || resData(r.id).status === S.lib.status) &&
    (!q || `${r.title} ${r.authors} ${r.venue} ${r.year || ''} ${r.why}`.toLowerCase().includes(q)));
  if (!list.length) return '<div class="empty">No resources match these filters.</div>';
  return S.seed.categories.map(c => {
    const rs = list.filter(r => r.cat === c.id).sort((a, b) => order[a.priority] - order[b.priority] || (b.year || 0) - (a.year || 0));
    if (!rs.length) return '';
    return `<h2>${esc(c.name)} <span class="muted small">(${rs.length})</span></h2><div class="res-grid">${rs.map(resCard).join('')}</div>`;
  }).join('');
}
function resCard(r) {
  const d = resData(r.id), local = S.files.has(r.id);
  let main;
  if (local) main = `<button class="btn primary" data-act="read" data-res="${r.id}">📄 Read in app</button>`;
  else if (r.pdf) main = `<button class="btn primary" data-act="download" data-res="${r.id}">⬇ Download PDF</button>`;
  else main = '';
  const canImport = !local && (r.kind === 'paper' || r.kind === 'report' || r.kind === 'book' || r.kind === 'thesis');
  return `<div class="card res-card ${d.status === 'done' ? 'done-read' : ''}">
    <div class="res-tags">
      <span class="pri pri-${r.priority}">${PRI[r.priority]}</span>
      ${r.wu ? '<span class="wu-tag">★ Prof. Wu</span>' : ''}
      <span class="kind">${KIND[r.kind] || r.kind}${r.pdf || local ? ' · PDF' : ''}</span>
      ${local ? '<span class="local-tag">✓ on this computer</span>' : ''}
    </div>
    <h3>${esc(r.title)}</h3>
    <div class="res-meta">${esc(r.authors)} · ${esc(r.venue)}${r.year ? ' · ' + r.year : ''}</div>
    <p class="res-why">${esc(r.why)}</p>
    ${r.manual && !local ? `<div class="manual-note">No automatic download for this one. Open the source, download the PDF in your browser (if it is free), then use “Import PDF”.</div>` : ''}
    <div class="res-actions">
      ${main}
      ${canImport ? `<button class="btn" data-act="import" data-res="${r.id}">Import PDF</button>` : ''}
      ${r.translation ? `<button class="btn" data-act="ext" data-url="${esc(location.origin + '/library/' + r.translation)}">🌐 English translation</button>` : ''}
      <button class="btn" data-act="ext" data-url="${esc(r.url)}">Source ↗</button>
      <select data-act="res-status" data-res="${r.id}">${Object.entries(STATUS).map(([k, v]) => `<option value="${k}" ${d.status === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    </div>
    ${r.note ? `<div style="margin-top:8px">${noteLink(r.note)}</div>` : ''}
    <details data-open="res-${r.id}" ${S.open.has('res-' + r.id) ? 'open' : ''}>
      <summary class="small" style="cursor:pointer;color:var(--accent)">✍️ My notes${d.notes ? ' ●' : ''}${r.guide && r.guide.length ? ' &amp; reading guide' : ''}</summary>
      ${r.guide && r.guide.length ? `<ol class="guide small" style="margin-top:8px">${r.guide.map(g => `<li>${esc(g)}</li>`).join('')}</ol>` : ''}
      <textarea data-act="res-notes" data-res="${r.id}" placeholder="Summary in your own words, open questions…" style="margin-top:8px">${esc(d.notes)}</textarea>
    </details>
  </div>`;
}

/* ---------- reader ---------- */
function renderReader() {
  const r = S.readerId && resById(S.readerId);
  const frame = $('#pdfFrame'), empty = $('#readerEmpty');
  if (!r || !S.files.has(r.id)) {
    frame.hidden = true; empty.hidden = false;
    const locals = resources().filter(x => S.files.has(x.id));
    $('#readerHead').innerHTML = `<span class="rt">Choose a document</span>`;
    empty.innerHTML = `<h1>Reader</h1><p class="sub">PDFs on this computer. Select any text and press <kbd>Space</kbd> to translate it; press Space again to close.</p>
      ${locals.length ? `<div class="pick-list">${locals.map(x => `<button data-act="read" data-res="${x.id}">${x.wu ? '<span class="wu-tag small">★ Prof. Wu</span> ' : ''}<b>${esc(x.title)}</b><br><span class="small muted">${esc(x.authors)} · ${esc(x.venue)} ${x.year || ''}</span></button>`).join('')}</div>`
        : `<div class="empty">No PDFs yet. Go to the <a href="#/library">Library</a> and download some.</div>`}`;
    $('#readerSide').innerHTML = `<h3>How to read a paper</h3><ol class="guide small">
      <li>First pass (10 min): title, abstract, figures, conclusion.</li>
      <li>Second pass: introduction and method. Mark every word you do not know and press Space.</li>
      <li>Answer the reading-guide questions in your own words.</li>
      <li>Close the PDF and explain the paper out loud in 2 minutes.</li></ol>`;
    return;
  }
  empty.hidden = true; frame.hidden = false;
  if (S.frameId !== r.id) {
    S.frameId = r.id;
    frame.src = `/vendor/pdfjs/web/viewer.html?file=${encodeURIComponent('/library/' + r.id + '.pdf')}`;
  }
  const d = resData(r.id);
  $('#readerHead').innerHTML = `<button class="btn" data-go="library">← Library</button>
    <span class="rt" title="${esc(r.title)}">${r.wu ? '★ ' : ''}${esc(r.title)}</span>
    <select data-act="res-status" data-res="${r.id}">${Object.entries(STATUS).map(([k, v]) => `<option value="${k}" ${d.status === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    <button class="btn" data-act="ext" data-url="${esc(r.url)}">Source ↗</button>`;
  const words = S.st.vocab.filter(v => v.source === shortTitle(r));
  $('#readerSide').innerHTML = `
    <div class="small muted" style="margin-bottom:12px">${esc(r.authors)} · ${esc(r.venue)} ${r.year || ''}</div>
    ${r.guide && r.guide.length ? `<h3>Reading guide</h3><ol class="guide small">${r.guide.map(g => `<li>${esc(g)}</li>`).join('')}</ol>` : ''}
    ${r.note ? `<div style="margin-bottom:10px">${noteLink(r.note)}</div>` : ''}
    <h3>✍️ My notes</h3>
    <textarea data-act="res-notes" data-res="${r.id}" placeholder="Answer the guide questions in your own words…">${esc(d.notes)}</textarea>
    <h3 style="margin-top:16px">Words saved from this paper (${words.length})</h3>
    ${words.length ? words.map(v => `<div class="small" style="margin:4px 0"><b>${esc(trunc(v.term, 60))}</b> — ${esc(trunc(v.translation, 80))}</div>`).join('') : '<div class="small muted">Select a word, press Space, then “Save to vocabulary”.</div>'}`;
}

/* ---------- learning log ---------- */
VIEWS.log = () => {
  const d = S.logDate || todayStr();
  const past = Object.keys(S.st.log).filter(logHas).sort().reverse();
  return `<h1>Learning Log</h1>
    <p class="sub">5–10 lines a day. Writing in your own words is how you find out what you really understand.</p>
    <div class="grid k2">
      <div class="card">
        <div class="row" style="display:flex;gap:10px;align-items:center;margin-bottom:12px">
          <b>Entry for</b><input type="date" value="${d}" data-act="log-date">
          ${d !== todayStr() ? `<button class="btn" data-act="log-today">Today</button>` : ''}
        </div>
        ${logFields(d)}
      </div>
      <div class="card"><h3 style="margin-bottom:6px">Past entries (${past.length})</h3>
        ${past.length ? past.map(k => {
          const e = S.st.log[k];
          return `<div class="entry"><div class="d"><a href="#" data-act="log-pick" data-date="${k}">${fmtD(k, { weekday: 'long', day: 'numeric', month: 'long' })}</a></div>
            ${LOGF.map(([f, label]) => e[f] && e[f].trim() ? `<p><span class="muted small">${label}</span><br>${esc(e[f])}</p>` : '').join('')}</div>`;
        }).join('') : '<div class="empty">No entries yet.</div>'}
      </div>
    </div>`;
};

/* ---------- weekly check ---------- */
VIEWS.check = () => {
  const cur = weekOf(todayStr()).id;
  return `<h1>Weekly Check</h1>
    <p class="sub">Answer from memory first, without notes. Then check against your notes or the paper. Tick a question only when you can explain it out loud.</p>
    ${S.seed.weeks.filter(w => w.questions.length).map(w => {
      const ok = w.questions.filter(q => (S.st.quiz[q.id] || {}).can).length;
      const vid = !!S.st.videos[w.id];
      return `<section class="week">
        <div class="week-head"><div><h2>${esc(w.name)} <span class="muted small">${esc(w.range)}${w.id === cur ? ' · this week' : ''}</span></h2></div>
          <div class="week-prog">${ok}/${w.questions.length} explained${bar(ok, w.questions.length)}</div></div>
        <label class="small" style="display:flex;gap:8px;align-items:center;margin-bottom:10px">
          <input type="checkbox" data-act="video" data-week="${w.id}" ${vid ? 'checked' : ''}> I recorded my 10-minute explanation video
        </label>
        ${w.questions.map(q => {
          const a = S.st.quiz[q.id] || {};
          return `<div class="q ${a.can ? 'ok' : ''}">
            <div class="q-top"><label>${esc(q.text)}</label>
              <span class="can"><input type="checkbox" data-act="q-can" data-q="${q.id}" ${a.can ? 'checked' : ''}> I can explain this</span></div>
            <textarea data-act="q-ans" data-q="${q.id}" placeholder="My answer, written from memory…">${esc(a.answer || '')}</textarea>
          </div>`;
        }).join('')}
      </section>`;
    }).join('')}`;
};

/* ---------- vocabulary ---------- */
VIEWS.vocab = () => {
  const q = S.vocabQ.trim().toLowerCase();
  const list = S.st.vocab.filter(v =>
    (S.vocabFilter === 'all' || (S.vocabFilter === 'mastered') === !!v.mastered) &&
    (!q || `${v.term} ${v.translation} ${v.definition}`.toLowerCase().includes(q)));
  const learning = S.st.vocab.filter(v => !v.mastered);
  return `<h1>Vocabulary</h1>
    <p class="sub">${S.st.vocab.length} words and phrases · ${S.st.vocab.length - learning.length} mastered. Save words from the translate popup, or add them here.</p>
    <div class="grid k2" style="margin-bottom:18px">
      <div class="card"><h3 style="margin-bottom:10px">Practice</h3>${flashHTML(learning)}</div>
      <div class="card"><h3 style="margin-bottom:10px">Add a word</h3>
        <div class="field"><input type="text" id="vTerm" placeholder="English word or phrase" data-enter="add-word"></div>
        <div class="field"><input type="text" id="vMean" placeholder="Meaning in Indonesian (leave empty to translate automatically)" data-enter="add-word"></div>
        <button class="btn primary" data-act="add-word">Add</button>
      </div>
    </div>
    <div class="toolbar">
      <input type="search" placeholder="Search words…" value="${esc(S.vocabQ)}" data-act="vocab-q">
      <select data-act="vocab-filter">${[['all', 'All'], ['learning', 'Still learning'], ['mastered', 'Mastered']].map(([k, v]) => `<option value="${k}" ${S.vocabFilter === k ? 'selected' : ''}>${v}</option>`).join('')}</select>
    </div>
    <div id="vocabTable">${vocabTable(list)}</div>`;
};
function vocabTable(list) {
  if (!list.length) return '<div class="empty">No words yet.</div>';
  return `<table class="vt"><thead><tr><th>English</th><th>Indonesian</th><th>Definition</th><th>From</th><th></th></tr></thead><tbody>
    ${list.map(v => `<tr class="${v.mastered ? 'mastered' : ''}" data-word="${v.id}">
      <td><b>${esc(v.term)}</b>${v.phonetic ? `<div class="small muted">${esc(v.phonetic)}</div>` : ''}${v.pos ? `<div class="small" style="color:var(--build)">${esc(v.pos)}</div>` : ''}</td>
      <td>${esc(v.translation)}</td>
      <td class="small">${esc(v.definition)}</td>
      <td class="small muted">${esc(v.source || '')}<br>${v.added ? fmtD(v.added) : ''}</td>
      <td style="white-space:nowrap"><button class="btn" data-act="speak-word" title="Listen">🔊</button>
        <label class="small"><input type="checkbox" data-act="word-mastered" ${v.mastered ? 'checked' : ''}> mastered</label>
        <button class="btn ghost" data-act="word-del" title="Delete">✕</button></td>
    </tr>`).join('')}</tbody></table>`;
}
function flashHTML(learning) {
  if (!learning.length) return '<div class="empty">Save some words first. Words you mark “I knew it” 3 times become mastered.</div>';
  let f = S.flash && learning.find(v => v.id === S.flash.id);
  if (!f) { f = learning[Math.floor(Math.random() * learning.length)]; S.flash = { id: f.id, show: false }; }
  return `<div class="flash">
    <div class="w">${esc(trunc(f.term, 80))}</div>
    <div class="m">${S.flash.show ? esc(f.translation) + (f.definition ? `<div class="small muted" style="margin-top:6px">${esc(f.definition)}</div>` : '') : '<span class="muted small">What does it mean?</span>'}</div>
    ${S.flash.show
      ? `<button class="btn primary" data-act="flash-yes">I knew it</button> <button class="btn" data-act="flash-no">Not yet</button>`
      : `<button class="btn primary" data-act="flash-show">Show meaning</button> <button class="btn" data-act="flash-say" data-term="${esc(f.term)}">🔊</button>`}
    <div class="small muted" style="margin-top:10px">Correct in a row: ${f.correct || 0}/3</div>
  </div>`;
}

/* ---------- research to-do ---------- */
function rsItems(ph) {
  const seedItems = ph.groups.flatMap(g => g.items);
  return [...seedItems, ...S.st.research.custom.filter(c => c.phase === ph.id)];
}
function rsItemHTML(it, custom) {
  const R = S.st.research, done = !!R.done[it.id], note = R.notes[it.id] || '';
  const learn = it.learn || [], read = it.read || [];
  return `<div class="task ${done ? 'done' : ''}" data-rs="${esc(it.id)}">
    <input type="checkbox" data-act="rs-toggle" ${done ? 'checked' : ''} aria-label="Mark as done">
    <div class="task-main">
      <div class="task-top"><span class="task-title">${esc(it.text)}</span></div>
      ${learn.map(x => `<div class="small" style="margin-top:3px">📖 <span class="muted">Pelajari:</span> ${esc(x)}</div>`).join('')}
      ${read.map(x => `<div class="small" style="margin-top:3px">📄 <span class="muted">Baca:</span> ${esc(x)}</div>`).join('')}
      <details data-open="rs-${esc(it.id)}" ${S.open.has('rs-' + it.id) ? 'open' : ''}>
        <summary>Notes${note ? ' ●' : ''}</summary>
        <textarea data-act="rs-notes" placeholder="Your notes, answers, numbers…">${esc(note)}</textarea>
        ${custom ? `<div class="row"><button class="btn ghost" data-act="rs-del">Delete item</button></div>` : ''}
      </details>
    </div>
  </div>`;
}
VIEWS.research = () => {
  const R = S.seed.research;
  if (!R) return '<h1>Research</h1><div class="empty">No research plan in seed.json.</div>';
  const all = R.phases.flatMap(rsItems);
  const nd = all.filter(i => S.st.research.done[i.id]).length;
  const phases = R.phases.map(ph => {
    const items = rsItems(ph);
    const d = items.filter(i => S.st.research.done[i.id]).length;
    const groups = ph.groups.map(g => `${g.name ? `<h3 style="margin:16px 0 8px">${esc(g.name)}</h3>` : ''}
      <div class="tasks">${g.items.map(i => rsItemHTML(i, false)).join('')}</div>`).join('');
    const custom = S.st.research.custom.filter(c => c.phase === ph.id);
    return `<section class="week">
      <div class="week-head">
        <div><h2>${esc(ph.name)} <span class="muted small">${esc(ph.when)}</span></h2><p class="week-goal">${esc(ph.goal)}</p></div>
        <div class="week-prog">${d}/${items.length} done${bar(d, items.length)}</div>
      </div>
      ${groups}
      ${custom.length ? `<h3 style="margin:16px 0 8px">My own items</h3><div class="tasks">${custom.map(i => rsItemHTML(i, true)).join('')}</div>` : ''}
      <div class="add-task" data-phase="${esc(ph.id)}">
        <input type="text" placeholder="Add your own item to this phase…" data-f="title" data-enter="rs-add">
        <button class="btn" data-act="rs-add">Add</button>
      </div>
    </section>`;
  }).join('');
  return `<h1>Research</h1>
    <p class="sub"><b>${esc(R.title)}</b><br><span class="muted">${esc(R.titleId)}</span></p>
    ${R.legend ? `<p class="small muted" style="margin:-6px 0 16px">${esc(R.legend)}</p>` : ''}
    <div class="grid k2" style="margin-bottom:22px">
      <div class="card"><h3 style="margin-bottom:8px">Structure: K1 → K2 → K3</h3>
        ${R.structure.map(([k, n, d, need]) => `<div class="small" style="margin:6px 0"><b>${esc(k)} — ${esc(n)}</b>: ${esc(d)} <span class="muted">(${esc(need)})</span></div>`).join('')}
      </div>
      <div class="card"><h3 style="margin-bottom:8px">Overall progress</h3>
        <div class="value" style="font-size:1.6em;font-weight:700">${nd}/${all.length}</div>${bar(nd, all.length)}
        <h3 style="margin:12px 0 6px">Reading priority</h3>
        <ol class="small" style="margin:0;padding-left:20px">${R.priority.map(p => `<li>${esc(p)}</li>`).join('')}</ol>
      </div>
    </div>
    ${R.accessLog ? `<details class="card" style="margin-bottom:22px" data-open="rs-access" ${S.open.has('rs-access') ? 'open' : ''}>
      <summary style="cursor:pointer;font-weight:600">Log akses paper &amp; alternatif (${R.accessLog.rows.length} paper, dicek ${fmtD(R.accessLog.checked)})</summary>
      <table class="small" style="width:100%;border-collapse:collapse;margin-top:10px">
        <tr><th style="text-align:left;padding:6px;border-bottom:1px solid #ddd">Paper</th><th style="text-align:left;padding:6px;border-bottom:1px solid #ddd">Status</th><th style="text-align:left;padding:6px;border-bottom:1px solid #ddd">Alternatif</th></tr>
        ${R.accessLog.rows.map(([a, b, c]) => `<tr><td style="padding:6px;border-bottom:1px solid #eee;vertical-align:top">${esc(a)}</td><td style="padding:6px;border-bottom:1px solid #eee;vertical-align:top;white-space:nowrap">${esc(b)}</td><td style="padding:6px;border-bottom:1px solid #eee;vertical-align:top">${esc(c)}</td></tr>`).join('')}
      </table>
    </details>` : ''}
    ${phases}`;
};
/* ---------- catatan materi (ditulis Claude, terpisah dari catatan sendiri) ---------- */
function noteLink(id) {
  return id ? `<a class="note-link" href="#/note/${encodeURIComponent(id)}">📘 Catatan materi</a>` : '';
}
function mdInline(t) {
  return esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\*(.+?)\*/g, '<i>$1</i>')
    .replace(/`([^`]+)`/g, '<code>$1</code>');
}
function mdToHTML(md) {
  const L = md.replace(/\r/g, '').split('\n'), out = [];
  let i = 0;
  while (i < L.length) {
    const l = L[i];
    if (l.startsWith('```')) {
      const buf = []; i++;
      while (i < L.length && !L[i].startsWith('```')) buf.push(L[i++]);
      i++; out.push(`<pre class="note-pre">${esc(buf.join('\n'))}</pre>`); continue;
    }
    const h = l.match(/^(#{1,3})\s+(.*)$/);
    if (h) { const n = h[1].length; out.push(`<h${n}>${mdInline(h[2])}</h${n}>`); i++; continue; }
    if (l.startsWith('|')) {
      const rows = [];
      while (i < L.length && L[i].startsWith('|')) rows.push(L[i++]);
      const cells = r => r.replace(/^\||\|$/g, '').split('|').map(c => c.trim());
      const body = rows.filter(r => !/^\|[\s:|-]+\|$/.test(r));
      out.push(`<table class="note-table">${body.map((r, k) => `<tr>${cells(r).map(c => k ? `<td>${mdInline(c)}</td>` : `<th>${mdInline(c)}</th>`).join('')}</tr>`).join('')}</table>`);
      continue;
    }
    if (/^\s*(-|\d+\.)\s/.test(l)) {
      const ordered = /^\s*\d+\.\s/.test(l), items = [];
      while (i < L.length && /^\s*(-|\d+\.)\s/.test(L[i])) {
        let t = L[i++].replace(/^\s*(-|\d+\.)\s/, '');
        while (i < L.length && /^\s{2,}\S/.test(L[i]) && !/^\s*(-|\d+\.)\s/.test(L[i])) t += '\n' + L[i++].trim();
        items.push(`<li>${mdInline(t).replace(/\n/g, '<br>')}</li>`);
      }
      out.push(ordered ? `<ol>${items.join('')}</ol>` : `<ul>${items.join('')}</ul>`);
      continue;
    }
    if (!l.trim()) { i++; continue; }
    const buf = [];
    while (i < L.length && L[i].trim() && !/^(#{1,3}\s|```|\||\s*(-|\d+\.)\s)/.test(L[i])) buf.push(L[i++]);
    out.push(`<p>${buf.map(mdInline).join('<br>')}</p>`);
  }
  return out.join('\n');
}
VIEWS.note = () => `<div class="row" style="display:flex;gap:8px;margin-bottom:14px">
    <button class="btn" onclick="history.back()">← Kembali</button>
    <span class="small muted" style="align-self:center">Catatan materi (penjelasan dari Claude) · tulis ringkasan versi Anda sendiri di <b>✍️ Catatan saya</b></span>
  </div><article class="card note-body" id="noteBody"><div class="empty">Memuat…</div></article>`;
async function loadNote() {
  const id = S.noteId, box = $('#noteBody');
  if (!box) return;
  let md;
  try {
    const r = await fetch(`/web/notes/${encodeURIComponent(id)}.md`, { cache: 'no-store' });
    md = r.ok ? await r.text() : null;
  } catch (e) { md = null; }
  if (S.view !== 'note' || S.noteId !== id) return;
  box.innerHTML = md ? mdToHTML(md) : `<div class="empty">Catatan “${esc(id)}” belum ada.</div>`;
}

/* ---------- RL roadmap ---------- */
function rlItems(ph) { return ph.groups.flatMap(g => g.items); }
function rlItemHTML(it, K = 'rl') {
  const R = S.st[K], done = !!R.done[it.id], note = R.notes[it.id] || '';
  const res = (it.res || []).map(resById).filter(Boolean);
  return `<div class="task ${done ? 'done' : ''}" data-rl="${esc(it.id)}" data-k="${K}">
    <input type="checkbox" data-act="rl-toggle" ${done ? 'checked' : ''} aria-label="Mark as done">
    <div class="task-main">
      <div class="task-top"><span class="task-title">${it.must ? '⭐ ' : ''}${esc(it.text)}</span></div>
      ${it.why ? `<div class="small muted" style="margin-top:3px">🎯 ${esc(it.why)}</div>` : ''}
      ${(it.read || []).map(x => `<div class="small" style="margin-top:3px">📖 <span class="muted">Baca:</span> ${esc(x)}</div>`).join('')}
      ${(it.videos || []).map(([t, u]) => `<div class="small" style="margin-top:3px">▶️ <a href="#" data-act="ext" data-url="${esc(u)}">${esc(t)}</a></div>`).join('')}
      ${it.practice ? `<div class="small" style="margin-top:3px">✍️ <span class="muted">Latihan:</span> ${esc(it.practice)}</div>` : ''}
      ${res.length ? `<div style="margin-top:6px">${res.map(resChip).join('')}</div>` : ''}
      ${it.note ? `<div style="margin-top:6px">${noteLink(it.note)}</div>` : ''}
      <details data-open="${K}-${esc(it.id)}" ${S.open.has(K + '-' + it.id) ? 'open' : ''}>
        <summary>✍️ Catatan saya${note ? ' ●' : ''}</summary>
        <textarea data-act="rl-notes" placeholder="${K === 'jr' ? 'Tiga kalimat: masalahnya apa, caranya bagaimana, hubungannya dengan riset saya…' : 'Rumus dengan kata-kata sendiri, jawaban latihan, pertanyaan…'}">${esc(note)}</textarea>
      </details>
    </div>
  </div>`;
}
function roadmapView(K) {
  const R = S.seed[K], D = S.st[K].done;
  if (!R) return `<h1>${esc(TITLES[K])}</h1><div class="empty">No roadmap "${K}" in seed.json.</div>`;
  const all = R.phases.flatMap(rlItems);
  const nd = all.filter(i => D[i.id]).length;
  const must = all.filter(i => i.must), nm = must.filter(i => D[i.id]).length;
  const phases = R.phases.map(ph => {
    const items = rlItems(ph), d = items.filter(i => D[i.id]).length;
    return `<section class="week">
      <div class="week-head">
        <div><h2>${esc(ph.name)} <span class="muted small">${esc(ph.when)}</span></h2><p class="week-goal">${esc(ph.goal)}</p></div>
        <div class="week-prog">${d}/${items.length} done${bar(d, items.length)}</div>
      </div>
      ${ph.groups.map(g => `${g.name ? `<h3 style="margin:16px 0 8px">${esc(g.name)}</h3>` : ''}<div class="tasks">${g.items.map(it => rlItemHTML(it, K)).join('')}</div>`).join('')}
    </section>`;
  }).join('');
  return `<h1>${esc(R.title)}</h1>
    <p class="sub">${esc(R.intro)}</p>
    <div class="grid k2" style="margin-bottom:22px">
      <div class="card stat"><div class="label">Semua item</div><div class="value">${nd}/${all.length}</div>${bar(nd, all.length)}</div>
      <div class="card stat"><div class="label">⭐ Wajib sebelum email (7 Jan)</div><div class="value">${nm}/${must.length}</div>${bar(nm, must.length)}</div>
    </div>
    ${phases}`;
}
VIEWS.rl = () => roadmapView('rl');
VIEWS.jr = () => roadmapView('jr');
function addRsItem(box) {
  const inp = $('[data-f="title"]', box);
  const text = inp.value.trim();
  if (!text) return inp.focus();
  S.st.research.custom.push({ id: 'rc-' + uid(), phase: box.dataset.phase, text, learn: [], read: [] });
  save(); render();
}

/* ---------- research title ---------- */
VIEWS.title = () => {
  const ideas = S.st.titleIdeas;
  const dd = daysUntil(S.seed.milestones.titleDecision);
  return `<h1>Research Title</h1>
    <p class="sub">You decided to choose the title <b>after</b> the learning phase. Collect ideas here while you learn.
      Planned decision: <b>${fmtD(S.seed.milestones.titleDecision, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</b> (${dayWord(dd)}).</p>
    <div class="grid k2">
      <div class="card"><h3 style="margin-bottom:10px">Title ideas (${ideas.length})</h3>
        <div class="field"><input type="text" id="ideaText" placeholder="A title idea…" data-enter="add-idea"></div>
        <div class="field"><input type="text" id="ideaNote" placeholder="Why this title? What did you just learn?" data-enter="add-idea"></div>
        <button class="btn primary" data-act="add-idea">Add idea</button>
        <div style="margin-top:14px">${ideas.length ? ideas.map(i => `<div class="idea" data-idea="${i.id}">
            <button class="star ${i.fav ? 'on' : ''}" data-act="idea-fav" title="Favourite">★</button>
            <div style="flex:1"><div class="t">${esc(i.text)}</div>${i.note ? `<div class="small muted">${esc(i.note)}</div>` : ''}<div class="small muted">${fmtD(i.added)}</div></div>
            <button class="btn ghost" data-act="idea-del">✕</button></div>`).join('') : '<div class="empty">No ideas yet. Add one whenever a reading gives you an idea.</div>'}</div>
      </div>
      <div>
        <div class="card" style="margin-bottom:14px"><h3 style="margin-bottom:8px">A good title…</h3>
          <ul class="principles small">
            <li>names the game: <i>Surakarta</i>, ideally <i>6×6</i>;</li>
            <li>names the method or the question (e.g. endgame databases, retrograde analysis, evaluating AlphaZero agents);</li>
            <li>promises only what your results can show;</li>
            <li>is short: about 8–15 words;</li>
            <li>is something you can explain in one sentence without notes.</li>
          </ul></div>
        <div class="card"><h3 style="margin-bottom:8px">Final title</h3>
          <p class="small muted" style="margin-top:0">Leave this empty until the learning phase is over. Once filled in, it appears in the top bar. Then copy it into <code>proposal/main.tex</code>.</p>
          <input type="text" style="width:100%" value="${esc(S.st.finalTitle)}" placeholder="Not decided yet" data-act="final-title">
        </div>
      </div>
    </div>`;
};

/* ---------------------------------------------------------------------
   Actions
   --------------------------------------------------------------------- */
async function openRes(id) {
  const r = resById(id);
  if (!r) return;
  if (S.files.has(id)) return go('reader', id);
  if (r.pdf) { if (await download(id)) go('reader', id); return; }
  openExternal(r.url);
}
async function download(id, quiet) {
  const btns = $$(`[data-act="download"][data-res="${id}"]`);
  btns.forEach(b => { b.disabled = true; b.textContent = 'Downloading…'; });
  const r = await api('/api/download', { method: 'POST', body: JSON.stringify({ id }) });
  if (r.ok) { S.files.add(id); if (!quiet) toast('Downloaded ✓'); if (!quiet) render(); return true; }
  btns.forEach(b => { b.disabled = false; b.textContent = '⬇ Download PDF'; });
  if (!quiet) toast(r.error || 'Download failed', 6000);
  return false;
}
async function downloadAll(btn) {
  const list = resources().filter(r => r.pdf && !S.files.has(r.id));
  btn.disabled = true;
  let ok = 0, fail = [];
  for (const [i, r] of list.entries()) {
    btn.textContent = `Downloading ${i + 1}/${list.length}…`;
    (await download(r.id, true)) ? ok++ : fail.push(shortTitle(r));
  }
  render();
  toast(`Downloaded ${ok} PDF${ok === 1 ? '' : 's'}${fail.length ? `. Failed: ${fail.join(', ')}` : ''}`, fail.length ? 8000 : 3500);
}
function openExternal(url) {
  if (!url) return;
  if (S.mode === 'app') api('/api/open', { method: 'POST', body: JSON.stringify({ url }) });
  else window.open(url, '_blank', 'noopener');
}
function addTask(box) {
  const title = $('[data-f="title"]', box).value.trim();
  if (!title) return $('[data-f="title"]', box).focus();
  const date = $('[data-f="date"]', box).value || todayStr();
  S.st.tasks.push({ id: 'c-' + uid(), week: box.dataset.week, date, type: $('[data-f="type"]', box).value,
    title, details: '', output: '', resources: [], done: false, notes: '', custom: true, userDate: true });
  save(); render();
}
async function addWord() {
  const term = $('#vTerm').value.trim();
  if (!term) return $('#vTerm').focus();
  let meaning = $('#vMean').value.trim();
  if (!meaning) {
    const r = await api('/api/translate', { method: 'POST', body: JSON.stringify({ text: term }) });
    meaning = r.translation || '';
  }
  upsertWord({ term, translation: meaning, definition: '', pos: '', phonetic: '', source: 'Added by hand' });
  render();
}
function upsertWord(data) {
  const key = data.term.trim().toLowerCase();
  const v = S.st.vocab.find(x => x.term.trim().toLowerCase() === key);
  if (v) Object.assign(v, data);
  else S.st.vocab.unshift({ id: uid(), added: todayStr(), mastered: false, correct: 0, ...data });
  save();
}
function addIdea() {
  const text = $('#ideaText').value.trim();
  if (!text) return $('#ideaText').focus();
  S.st.titleIdeas.unshift({ id: uid(), text, note: $('#ideaNote').value.trim(), added: todayStr(), fav: false });
  save(); render();
}
function speak(text) {
  if (!('speechSynthesis' in window)) return toast('Speech is not available here.');
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.slice(0, 1200));
  u.lang = 'en-US'; u.rate = 0.9;
  const v = speechSynthesis.getVoices().find(x => /^en(-|_)US/i.test(x.lang)) || speechSynthesis.getVoices().find(x => /^en/i.test(x.lang));
  if (v) u.voice = v;
  speechSynthesis.speak(u);
}
function toast(msg, ms = 3000) {
  const t = $('#toast');
  t.textContent = msg; t.hidden = false;
  clearTimeout(t._h); t._h = setTimeout(() => { t.hidden = true; }, ms);
}

function onClick(e) {
  const g = e.target.closest('[data-go]');
  if (g) { e.preventDefault(); return go(g.dataset.go); }
  const nav = e.target.closest('#nav [data-view]');
  if (nav) {
    if (nav.dataset.view === 'reader' && S.readerId) return go('reader', S.readerId);
    return go(nav.dataset.view);
  }
  const pop = $('#tPop');
  if (!pop.hidden && !e.target.closest('#tPop') && !e.target.closest('#selBtn')) hidePop();

  const el = e.target.closest('[data-act]');
  if (!el) return;
  const act = el.dataset.act;
  const tEl = el.closest('[data-task]');
  const t = tEl && task(tEl.dataset.task);
  const res = el.dataset.res;
  switch (act) {
    case 'task-del':
      if (t && confirm(`Delete the task “${t.title}”?`)) {
        S.st.tasks = S.st.tasks.filter(x => x !== t);
        if (!t.custom) S.st.deletedTasks.push(t.id);
        save(); render();
      }
      break;
    case 'add-task': addTask(el.closest('.add-task')); break;
    case 'open-res': openRes(res); break;
    case 'read': go('reader', res); break;
    case 'download': download(res).then(ok => ok && go('reader', res)); break;
    case 'dl-all': downloadAll(el); break;
    case 'import': S.importId = res; $('#fileInput').value = ''; $('#fileInput').click(); break;
    case 'ext': openExternal(el.dataset.url); break;
    case 'log-today': S.logDate = todayStr(); render(); break;
    case 'log-pick': e.preventDefault(); S.logDate = el.dataset.date; render(); break;
    case 'add-word': addWord(); break;
    case 'speak-word': { const v = S.st.vocab.find(x => x.id === el.closest('[data-word]').dataset.word); if (v) speak(v.term); break; }
    case 'word-del': {
      const id = el.closest('[data-word]').dataset.word;
      S.st.vocab = S.st.vocab.filter(x => x.id !== id); save(); render(); break;
    }
    case 'flash-show': S.flash.show = true; render(); break;
    case 'flash-say': speak(el.dataset.term); break;
    case 'flash-yes': case 'flash-no': {
      const v = S.st.vocab.find(x => x.id === S.flash.id);
      if (v) {
        v.correct = act === 'flash-yes' ? (v.correct || 0) + 1 : 0;
        if (v.correct >= 3) { v.mastered = true; toast(`“${trunc(v.term, 30)}” mastered!`); }
      }
      S.flash = null; save(); render(); break;
    }
    case 'rs-add': addRsItem(el.closest('.add-task')); break;
    case 'rs-del': {
      const id = el.closest('[data-rs]').dataset.rs;
      const c = S.st.research.custom.find(x => x.id === id);
      if (c && confirm(`Delete “${c.text}”?`)) {
        S.st.research.custom = S.st.research.custom.filter(x => x !== c);
        delete S.st.research.done[id]; delete S.st.research.notes[id];
        save(); render();
      }
      break;
    }
    case 'add-idea': addIdea(); break;
    case 'idea-fav': { const i = S.st.titleIdeas.find(x => x.id === el.closest('[data-idea]').dataset.idea); if (i) { i.fav = !i.fav; save(); render(); } break; }
    case 'idea-del': { const id = el.closest('[data-idea]').dataset.idea; S.st.titleIdeas = S.st.titleIdeas.filter(x => x.id !== id); save(); render(); break; }
    case 'pop-close': hidePop(); break;
    case 'speak': if (S.pop) speak(S.pop.text); break;
    case 'save-word': savePopWord(); break;
  }
}

function onChange(e) {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const act = el.dataset.act;
  const tEl = el.closest('[data-task]');
  const t = tEl && task(tEl.dataset.task);
  switch (act) {
    case 'rl-toggle': {
      const row = el.closest('[data-rl]'), id = row.dataset.rl, D = S.st[row.dataset.k || 'rl'].done;
      if (el.checked) D[id] = todayStr(); else delete D[id];
      save(); render(); break;
    }
    case 'rs-toggle': {
      const id = el.closest('[data-rs]').dataset.rs;
      if (el.checked) S.st.research.done[id] = todayStr(); else delete S.st.research.done[id];
      save(); render(); break;
    }
    case 'toggle': if (t) { t.done = el.checked; t.doneAt = el.checked ? todayStr() : null; save(); render(); } break;
    case 'task-date': if (t && el.value) { t.date = el.value; t.userDate = true; save(); render(); } break;
    case 'res-status': resData(el.dataset.res).status = el.value; save(); if (S.view !== 'reader') render(); break;
    case 'lib-cat': S.lib.cat = el.value; $('#libGrid').innerHTML = libGrid(); break;
    case 'lib-pri': S.lib.pri = el.value; $('#libGrid').innerHTML = libGrid(); break;
    case 'lib-status': S.lib.status = el.value; $('#libGrid').innerHTML = libGrid(); break;
    case 'log-date': if (el.value) { S.logDate = el.value; render(); } break;
    case 'video': S.st.videos[el.dataset.week] = el.checked; save(); break;
    case 'q-can': (S.st.quiz[el.dataset.q] = S.st.quiz[el.dataset.q] || {}).can = el.checked; save(); render(); break;
    case 'word-mastered': {
      const v = S.st.vocab.find(x => x.id === el.closest('[data-word]').dataset.word);
      if (v) { v.mastered = el.checked; if (!el.checked) v.correct = 0; save(); render(); }
      break;
    }
    case 'vocab-filter': S.vocabFilter = el.value; render(); break;
  }
}

function onInput(e) {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const act = el.dataset.act;
  const tEl = el.closest('[data-task]');
  const t = tEl && task(tEl.dataset.task);
  switch (act) {
    case 'task-notes': if (t) { t.notes = el.value; save(); } break;
    case 'rs-notes': S.st.research.notes[el.closest('[data-rs]').dataset.rs] = el.value; save(); break;
    case 'rl-notes': { const row = el.closest('[data-rl]'); S.st[row.dataset.k || 'rl'].notes[row.dataset.rl] = el.value; save(); break; }
    case 'res-notes': resData(el.dataset.res).notes = el.value; save(); break;
    case 'log': (S.st.log[el.dataset.date] = S.st.log[el.dataset.date] || {})[el.dataset.field] = el.value; save(); break;
    case 'q-ans': (S.st.quiz[el.dataset.q] = S.st.quiz[el.dataset.q] || {}).answer = el.value; save(); break;
    case 'final-title': S.st.finalTitle = el.value; save(); renderChips(); break;
    case 'lib-q': S.lib.q = el.value; $('#libGrid').innerHTML = libGrid(); break;
    case 'vocab-q': {
      S.vocabQ = el.value;
      const q = S.vocabQ.trim().toLowerCase();
      $('#vocabTable').innerHTML = vocabTable(S.st.vocab.filter(v =>
        (S.vocabFilter === 'all' || (S.vocabFilter === 'mastered') === !!v.mastered) &&
        (!q || `${v.term} ${v.translation} ${v.definition}`.toLowerCase().includes(q))));
      break;
    }
  }
}

function onEnter(e) {
  if (e.key !== 'Enter' || !e.target.dataset || !e.target.dataset.enter) return;
  e.preventDefault();
  const a = e.target.dataset.enter;
  if (a === 'add-task') addTask(e.target.closest('.add-task'));
  if (a === 'add-word') addWord();
  if (a === 'add-idea') addIdea();
  if (a === 'rs-add') addRsItem(e.target.closest('.add-task'));
}

async function onFile() {
  const f = $('#fileInput').files[0];
  if (!f || !S.importId) return;
  const buf = await f.arrayBuffer();
  const r = await api('/api/import?id=' + encodeURIComponent(S.importId), { method: 'POST', body: buf });
  if (r.ok) { S.files.add(S.importId); toast('PDF imported ✓'); render(); }
  else toast(r.error || 'Import failed', 6000);
}

/* ---------------------------------------------------------------------
   Translate: select text, then press Space; Space again closes (Ctrl+T / Alt+T also work)
   --------------------------------------------------------------------- */
function cleanText(t) {
  return String(t || '')
    .replace(/(\w)-\s*\n\s*(\w)/g, '$1$2')   // re-join words hyphenated across PDF lines
    .replace(/\s+/g, ' ').trim();
}
function readSelection(w, frame) {
  let text = '', rect = null;
  const ae = w.document.activeElement;
  if (ae && (ae.tagName === 'TEXTAREA' || ae.tagName === 'INPUT') && typeof ae.selectionStart === 'number' && ae.selectionEnd > ae.selectionStart) {
    text = ae.value.slice(ae.selectionStart, ae.selectionEnd);
    rect = ae.getBoundingClientRect();
  } else {
    const s = w.getSelection();
    text = s ? s.toString() : '';
    if (text && s.rangeCount) rect = s.getRangeAt(0).getBoundingClientRect();
  }
  if (rect && frame) {
    const fr = frame.getBoundingClientRect();
    rect = { left: rect.left + fr.left, right: rect.right + fr.left, top: rect.top + fr.top, bottom: rect.bottom + fr.top };
  }
  return { text: cleanText(text), rect };
}
function isEditable(el) {
  return !!el && (el.tagName === 'TEXTAREA' || el.tagName === 'SELECT' || el.isContentEditable ||
    (el.tagName === 'INPUT' && !/^(button|checkbox|radio|range|submit|reset|file|color)$/i.test(el.type)));
}
function onKey(e, w, frame) {
  const k = (e.key || '').toLowerCase();
  // Space toggles the translate popup: it opens it for the selected text and closes it
  // when it is already open. Space is left alone while typing in a text field, and when
  // nothing is selected, so it still types a space and scrolls the page as usual.
  const space = (e.key === ' ' || e.code === 'Space') && !e.ctrlKey && !e.metaKey && !e.altKey && !e.shiftKey;
  // Ctrl+T (desktop window) and Alt+T (browser) still work, so typing in a field can translate too.
  const ctrlT = k === 't' && (e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey;
  const altT = k === 't' && e.altKey && !e.ctrlKey && !e.metaKey;
  if (space && !isEditable(w.document.activeElement)) {
    if (e.repeat) { if (!$('#tPop').hidden) e.preventDefault(); return; }
    if (!$('#tPop').hidden) { e.preventDefault(); e.stopPropagation(); hidePop(); return; }
    const sel = readSelection(w, frame);
    if (sel.text) { e.preventDefault(); e.stopPropagation(); showTranslate(sel); }
    return;
  }
  if (ctrlT || altT) {
    e.preventDefault(); e.stopPropagation();
    const sel = readSelection(w, frame);
    if (sel.text) showTranslate(sel);
    else toast('Select some English text first, then press Space.');
    return;
  }
  if (k === 'escape') { hidePop(); hideSelBtn(); }
}
function onSelect(w, frame) {
  const sel = readSelection(w, frame);
  if (!sel.text || sel.text.length > 4000 || !sel.rect) return hideSelBtn();
  if (!frame && w.document.activeElement && w.document.activeElement.closest && w.document.activeElement.closest('#tPop')) return;
  S.pendingSel = sel;
  const b = $('#selBtn');
  b.hidden = false;
  const x = Math.min(Math.max(8, sel.rect.right - b.offsetWidth), innerWidth - b.offsetWidth - 8);
  let y = sel.rect.bottom + 6;
  if (y + b.offsetHeight > innerHeight - 8) y = sel.rect.top - b.offsetHeight - 6;
  b.style.left = x + 'px'; b.style.top = Math.max(8, y) + 'px';
}
function hideSelBtn() { $('#selBtn').hidden = true; }
function hidePop() { $('#tPop').hidden = true; S.pop = null; }
function hookWindow(w, frame) {
  w.document.addEventListener('keydown', e => onKey(e, w, frame), true);
  w.document.addEventListener('mouseup', e => {
    if (!frame && e.target.closest && e.target.closest('#tPop, #selBtn')) return;
    setTimeout(() => onSelect(w, frame), 10);
  });
  w.document.addEventListener('mousedown', e => {
    if (!frame && e.target.closest && e.target.closest('#selBtn')) return;
    hideSelBtn();
  });
  w.addEventListener('scroll', hideSelBtn, true);
}

async function showTranslate(sel) {
  hideSelBtn();
  const text = sel.text.slice(0, 5000);
  const single = /^[A-Za-z][A-Za-z'\-]{0,39}$/.test(text);
  S.pop = { text, translation: '', dict: null };
  const pop = $('#tPop');
  pop.innerHTML = `<div class="tp-head"><span>English → Indonesian</span><button class="tp-close" data-act="pop-close" title="Close (Space or Esc)">×</button></div>
    <div class="tp-src">${esc(trunc(text, 700))}</div>
    <div class="tp-out" id="tpOut"><span class="muted">Translating…</span></div>
    <div id="tpDict"></div>
    <div class="tp-actions"><button class="btn" data-act="speak">🔊 Listen</button><button class="btn" data-act="save-word">☆ Save to vocabulary</button></div>
    <div class="tp-foot" id="tpFoot"></div>`;
  pop.hidden = false;
  placePop(sel.rect);
  let tr = S.tcache.get(text);
  const df = single ? api('/api/define?word=' + encodeURIComponent(text)) : Promise.resolve(null);
  if (!tr) { tr = await api('/api/translate', { method: 'POST', body: JSON.stringify({ text, from: 'en', to: 'id' }) }); if (!tr.error) S.tcache.set(text, tr); }
  if (!S.pop || S.pop.text !== text) return;
  if (tr.error) $('#tpOut').innerHTML = `<span class="err">${esc(tr.error)}</span>`;
  else {
    S.pop.translation = tr.translation;
    $('#tpOut').textContent = tr.translation;
    $('#tpFoot').textContent = 'Translation: ' + tr.provider + (single ? ' · Definitions: dictionaryapi.dev' : '');
  }
  const d = await df;
  if (!S.pop || S.pop.text !== text) return;
  if (d && d.found) {
    S.pop.dict = d;
    $('#tpDict').innerHTML = `<div class="tp-dict"><b>${esc(d.word)}</b><span class="ph">${esc(d.phonetic || '')}</span>
      ${d.meanings.map(m => `<div class="pos">${esc(m.pos)}</div><ol>${m.defs.map(x => `<li>${esc(x.definition)}${x.example ? `<div class="ex">“${esc(x.example)}”</div>` : ''}</li>`).join('')}</ol>`).join('')}</div>`;
  }
  placePop(sel.rect);
}
function placePop(rect) {
  const p = $('#tPop');
  const w = p.offsetWidth, h = p.offsetHeight;
  let x, y;
  if (rect) {
    x = Math.min(Math.max(12, rect.left), innerWidth - w - 12);
    y = rect.bottom + 10;
    if (y + h > innerHeight - 12) y = rect.top - h - 10;
    if (y < 12) y = Math.max(12, innerHeight - h - 12);
  } else { x = (innerWidth - w) / 2; y = (innerHeight - h) / 2; }
  p.style.left = x + 'px'; p.style.top = y + 'px';
}
function savePopWord() {
  const p = S.pop;
  if (!p) return;
  const m = p.dict && p.dict.meanings && p.dict.meanings[0];
  const r = S.view === 'reader' && S.readerId && resById(S.readerId);
  upsertWord({
    term: trunc(p.text, 300), translation: p.translation,
    definition: (m && m.defs[0] && m.defs[0].definition) || '', pos: (m && m.pos) || '',
    phonetic: (p.dict && p.dict.phonetic) || '', source: r ? shortTitle(r) : TITLES[S.view],
  });
  toast('Saved to Vocabulary ✓');
  if (S.view === 'reader') renderReader();
}

/* ---------------------------------------------------------------------
   Boot
   --------------------------------------------------------------------- */
async function boot() {
  const b = await api('/api/bootstrap');
  if (b.error) { document.body.innerHTML = `<p style="padding:30px">${esc(b.error)}</p>`; return; }
  S.seed = b.seed; S.mode = b.mode; S.files = new Set(b.files);
  S.st = merge(b.seed, b.state);
  S.logDate = todayStr();
  if (!b.state) save(true);

  document.addEventListener('click', onClick);
  document.addEventListener('change', onChange);
  document.addEventListener('input', onInput);
  document.addEventListener('keydown', onEnter);
  document.addEventListener('toggle', e => {
    const d = e.target;
    if (d && d.dataset && d.dataset.open) d.open ? S.open.add(d.dataset.open) : S.open.delete(d.dataset.open);
  }, true);
  $('#fileInput').addEventListener('change', onFile);
  $('#selBtn').addEventListener('mousedown', e => e.preventDefault());
  $('#selBtn').addEventListener('click', () => S.pendingSel && showTranslate(S.pendingSel));
  hookWindow(window, null);
  $('#pdfFrame').addEventListener('load', () => {
    try { hookWindow($('#pdfFrame').contentWindow, $('#pdfFrame')); } catch (err) { /* cross-origin: ignore */ }
  });
  if ('speechSynthesis' in window) speechSynthesis.getVoices();
  window.addEventListener('hashchange', route);
  window.addEventListener('resize', () => { if (!$('#tPop').hidden) placePop(null); });
  route();
}
boot();
