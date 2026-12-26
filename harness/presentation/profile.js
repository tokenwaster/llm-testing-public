(() => {
  function reveal() {
    const el = document.getElementById(location.hash.slice(1));
    if (!el) return;
    for (let node=el; node; node=node.parentElement) if (node.tagName==='DETAILS') node.open=true;
    el.scrollIntoView();
  }
  window.addEventListener('hashchange',reveal);
  document.querySelectorAll('.profile-actions a[href^="#"]').forEach(a => a.addEventListener('click', () => {
    if (a.hash === location.hash) reveal();
  }));
  reveal();
  const gpu = document.getElementById('profile-gpu'), ctx = document.getElementById('profile-ctx');
  if (gpu && ctx) {
    const fit = () => {
      const need = Number(ctx.value);
      const result = need <= Number(gpu.value) ? 'Estimated fit' : 'Partial offload expected';
      document.getElementById('profile-fit').textContent = need ?
        result+' · '+need.toFixed(1)+' GiB required' : 'Beyond the supported context';
    };
    gpu.addEventListener('change',fit);
    ctx.addEventListener('change',fit);
    fit();
  }
  const select = document.getElementById('preset');
  if (select) {
    const change = () => document.querySelectorAll('[data-preset]').forEach(node => node.hidden=node.dataset.preset!==select.value);
    select.addEventListener('change',change);
    change();
  }
  for (const button of document.querySelectorAll('.snippet-copy')) {
    button.addEventListener('click', () => {
      const box=button.parentElement.parentElement;
      Experience.copy(box.querySelector('pre').textContent,box.querySelector('[role=status]'));
    });
  }
})();
document.getElementById('copy-report')?.addEventListener('click', event => {
  const card = document.getElementById('report-card');
  const status = event.currentTarget.parentElement.querySelector('[role=status]');
  Experience.copy(card.innerText, status);
});
