(function () {
  const {React, fetchJSON} = window.__HERMES_PLUGIN_SDK__;
  const h = React.createElement;
  function Panel() {
    const [items, update] = React.useState([]);
    const [status, message] = React.useState('Loading proposals…');
    async function refresh() {
      update([]);
      try {
        const data = await fetchJSON('/api/plugins/starlotus-review/queue');
        update(data.items);
        message(data.items.length ? 'Showing up to 25 pending proposals.' : 'No pending proposals.');
      } catch {
        message('Review unavailable. Check your sign-in and default profile.');
      }
    }
    React.useEffect(() => {refresh();}, []);
    return h('main', {style: {padding: '2rem', maxWidth: '56rem', margin: 'auto', overflow: 'auto', height: '100%'}},
      h('h1', null, 'StarLotus Review'),
      h('p', null, 'Excerpts show up to 1,600 characters. Open the local review window to verify the full edit, approve, dismiss or undo.'),
      h('button', {onClick: refresh}, 'Refresh'),
      h('p', {role:'status'}, status),
      ...items.map(item => h('article', {key:item.id, style:{padding:'1rem', border:'1px solid #8899aa', borderRadius:10, marginBottom:12}},
        h('h2', null, item.file + ' · ' + item.id.slice(0,12)),
        ...['before','after'].map(name => h('section', {key:name},
          h('strong', null, name === 'before' ? 'Before' : 'Proposed'),
          h('pre', {style:{whiteSpace:'pre-wrap', overflowWrap:'anywhere'}}, JSON.stringify(item[name])))))));
  }
  window.__HERMES_PLUGINS__.register('starlotus-review', Panel);
})();
