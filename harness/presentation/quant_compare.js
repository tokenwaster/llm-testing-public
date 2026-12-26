(() => {
  const get = id => document.getElementById(id);
  const filter = get('effect-filter');
  if (filter) {
    const body = document.querySelector('.q-impact tbody');
    const rows = [...body.rows];
    function apply() {
      let count = 0;
      for (const row of filter.value === 'loss' ? rows.slice().reverse() : rows) {
        row.hidden = (filter.value !== 'all' && row.dataset.direction !== filter.value) ||
                     (get('effect-multi').checked && +row.dataset.models < 2);
        if (!row.hidden) count++;
        body.append(row);
      }
      get('effect-count').textContent = count ? count + (count === 1 ? ' task' : ' tasks') : 'No tasks match these filters.';
      body.closest('.q-table').scrollTop = 0;
    }
    filter.onchange = get('effect-multi').onchange = apply;
  }
  if (!get('raw-data')) return;
  const views = JSON.parse(get('raw-data').textContent);
  const pair = get('raw-pair'), task = get('raw-task'), match = get('raw-match');
  const panes = ['left','right'].map(side => {
    const box = get('raw-' + side);
    return {side,box,run:box.querySelector('select'),pre:box.querySelector('pre')};
  });
  const current = () => views.find(v => v.key === pair.value);
  const matched = views.find(v => Object.values(v.tasks).some(t=>t.matched));
  const choice = pane => current().tasks[task.value][pane.side][pane.run.selectedIndex];
  let version = 0;
  function refresh() {
    version++;
    const [a,b] = panes.map(choice);
    const comparable = current().tasks[task.value].matched && a.condition && a.condition === b.condition;
    match.classList.toggle('warning', !comparable);
    const reason = a.context !== b.context ? 'Loaded context differs.' :
      !a.condition || !b.condition ? 'Recorded settings are incomplete.' : 'Recorded trial conditions differ.';
    match.textContent = comparable ? 'Matched settings. The summary averages all eligible trials for this task.' :
      'Inspection only. ' + reason + ' This comparison is excluded from the summary.';
    const url = new URL(location.href);
    url.searchParams.set('a',current().a);
    url.searchParams.set('b',current().b);
    url.hash = 'raw-output';
    url.searchParams.set('pair',pair.value);
    url.searchParams.set('task',task.value);
    for (const pane of panes) {
      const entry = choice(pane);
      const link = pane.box.querySelector('a');
      link.href = entry.receipt;
      pane.box.querySelector('.q-meta span').textContent = 'Score ' + entry.score + ' · ' +
        (entry.context ? entry.context.toLocaleString() + ' context' : 'Context unknown');
      pane.pre.textContent = 'Select Show outputs to read the saved response.';
      url.searchParams.set(pane.side,entry.run);
    }
    get('raw-link').href = url.href;
  }
  function setRuns(params) {
    for (const pane of panes) {
      pane.box.querySelector('h4').textContent = current()[pane.side];
      pane.run.replaceChildren();
      for (const row of current().tasks[task.value][pane.side]) {
        const label = row.eligible ? '' : ' · inspection only';
        pane.run.add(new Option(row.run + ' · ' + row.score + label, row.run));
      }
    }
    const rows = current().tasks[task.value];
    // Honor saved links, including explicitly selected mismatched trials.
    const requested = panes.map(p => rows[p.side].find(r => r.run === params?.get(p.side)));
    const preferred = requested[0] || requested[1] || rows.left.find(r => r.eligible);
    panes.forEach((pane,i) => {
      const selected = requested[i] || (preferred?.condition &&
        rows[pane.side].find(r => r.condition === preferred.condition));
      if (selected) pane.run.value = selected.run;
    });
    refresh();
  }
  function select(key,tid,params) {
    if (views.some(v=>v.key===key)) pair.value=key;
    task.replaceChildren();
    for (const id of Object.keys(current().tasks)) {
      const label = id === 'ctx-008-recall-128k' ? 'CTX-008 · Needle recall' : id;
      task.add(new Option(label,id));
    }
    if (Object.hasOwn(current().tasks,tid)) task.value=tid;
    else task.value=Object.keys(current().tasks).find(id=>current().tasks[id].matched) || task.options[0].value;
    setRuns(params);
  }
  async function load() {
    const ticket = ++version;
    await Promise.all(panes.map(async pane => {
      const entry = choice(pane);
      pane.pre.textContent = 'Loading saved responses…';
      try {
        const response = await fetch('assets/quant/' + entry.asset + '.json', {cache:'no-cache'});
        if (!response.ok) throw Error();
        const events = await response.json();
        if (ticket !== version) return;
        pane.pre.textContent = events.map((e,i) => {
          const header = events.length > 1 ? '── Response ' + (i+1) +
            (e.attempt ? ' · attempt ' + e.attempt : '') + (e.stop ? ' · ' + e.stop : '') + ' ──\n' : '';
          return header + (e.text || '[Empty response]');
        }).join('\n\n') || 'No assistant response recorded for this trial.';
        pane.pre.scrollTop = 0;
      } catch {
        if (ticket === version) pane.pre.textContent = 'Output unavailable. Open the full receipt to check the original transcript.';
      }
    }));
  }
  for (const pane of panes) {
    pane.run.onchange = refresh;
    const other = panes.find(p=>p!==pane).pre;
    pane.pre.addEventListener('scroll', () => {
      const max = pane.pre.scrollHeight - pane.pre.clientHeight;
      if (!get('raw-sync').checked || max <= 0) return;
      const y = (other.scrollHeight-other.clientHeight)*pane.pre.scrollTop/max;
      if (Math.abs(y-other.scrollTop)>1) other.scrollTop=y;
    });
  }
  pair.onchange = () => select(pair.value);
  task.onchange = () => setRuns();
  get('raw-load').onclick = load;
  get('raw-wrap').onchange = e => document.querySelector('.q-panes').classList.toggle('no-wrap', !e.target.checked);
  document.querySelectorAll('a[data-pair]').forEach(a=>a.addEventListener('click',e=>{
    e.preventDefault();
    select(a.dataset.pair,a.dataset.task);
    const url = new URL(location.href);
    const selection = new URL(get('raw-link').href);
    for (const field of ['pair','task','left','right']) url.searchParams.set(field,selection.searchParams.get(field));
    url.hash = 'raw-output';
    history.replaceState(null,'',url);
    get('raw-title').focus();
    get('raw-output').scrollIntoView();
    load();
  }));
  const params = new URLSearchParams(location.search);
  const a=params.get('a'), b=params.get('b');
  const same=views.find(v => (v.a===a && v.b===b) || (v.a===b && v.b===a));
  select(params.get('pair') || same?.key || matched?.key,params.get('task'),params);
  if (location.hash==='#raw-output' && params.has('pair')) load();
})();
