(() => {
  const el = id => document.getElementById(id);
  const form = el('filters');
  if (!form) return;

  const rows = [...document.querySelectorAll('.record')];
  const params = new URLSearchParams(location.search);
  const fields = ['topic', 'kind', 'year'];
  const normalize = text => text.toLowerCase().replace(/[-‐‑–—]/g, ' ').replace(/\s+/g, ' ').trim();
  const records = rows.map(row => ({
    row,
    text: normalize(row.textContent + ' ' + row.dataset.terms)
  }));

  function show() {
    const query = el('query').value.trim()
      .replace(/^doi:\s*/i, '')
      .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, '');
    const words = normalize(query).split(' ');
    const topic = el('topic').value;
    const kind = el('kind').value;
    const year = el('year').value;
    let count = 0;
    for (const {row, text} of records) {
      const match = (!kind || row.dataset.kind === kind)
        && (!topic || row.dataset.topics.includes(topic))
        && (!year || row.dataset.year === year)
        && words.every(word => text.includes(word));
      row.hidden = !match;
      if (match) count++;
    }
    el('count').hidden = !(query || kind || year || topic);
    el('count').textContent = count + ' of ' + records.length + ' records';
    el('empty').hidden = count !== 0;
  }

  for (const id of fields) {
    if (params.has(id)) el(id).value = params.get(id);
  }
  el('query').value = params.get('q') || '';
  form.addEventListener('input', show);
  form.addEventListener('change', show);
  form.addEventListener('submit', event => event.preventDefault());
  el('clear').addEventListener('click', () => {
    form.reset();
    show();
    el('query').focus();
  });
  show();
})();
