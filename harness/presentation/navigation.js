(() => {
  const nav = document.currentScript.previousElementSibling;
  const button = nav.querySelector('.nav-toggle');
  const menu = nav.querySelector('#suite-menu');
  const groups = [...menu.querySelectorAll('details')];
  const links = [...menu.querySelectorAll('a')];
  const small = matchMedia('(max-width: 1180px)');

  function key(path) {
    return path.replace(/\/+$/, '').replace(/\.html$/, '').replace(/\/index$/, '');
  }
  function highlight() {
    const path = key(location.pathname);
    const name = path.split('/').pop();
    const parent = path.split('/').at(-2);
    const nearby = {stories:'stories', models:'family', tasks:'discriminate', runs:'history'};
    const target = name.startsWith('compare--') ? 'compare' :
      name === 'families' ? 'family' : name === 'organize' ? 'families-edit' :
      Object.hasOwn(nearby, parent) ? nearby[parent] : null;
    const same = links.filter(a => key(a.pathname) === path ||
      (name === 'special' && key(a.pathname) === '/special'));
    const overview = links.find(a => a.pathname.endsWith('/index.html') && !a.hash);
    const selected = same.find(a => a.hash === location.hash) || same.find(a => !a.hash) ||
      links.find(a => target && a.pathname.endsWith('/' + target + '.html')) ||
      links.find(a => target && a.pathname.endsWith('/' + target)) || overview;
    for (const a of links) {
      if (a === selected) a.setAttribute('aria-current', a.hash || target ? 'location' : 'page');
      else a.removeAttribute('aria-current');
    }
    for (const g of groups) g.classList.toggle('current', g.contains(selected || null));
    if (selected) button.setAttribute('aria-label', 'Menu, current section: ' + selected.textContent);
  }
  function closeGroups(except) {
    for (const g of groups) if (g !== except) g.open = false;
  }
  function expand(open) {
    button.hidden = !small.matches;
    button.setAttribute('aria-expanded', String(open));
    menu.hidden = small.matches && !open;
    if (!open) closeGroups();
  }
  button.addEventListener('click', () => expand(menu.hidden));
  for (const g of groups) g.addEventListener('toggle', () => {
    if (g.open) closeGroups(g);
  });
  nav.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const open = groups.find(g => g.open);
    if (open) {
      open.open = false;
      open.querySelector('summary').focus();
    } else if (small.matches) {
      expand(false);
      button.focus();
    }
  });
  document.addEventListener('click', e => {
    if (!nav.contains(e.target) || e.target.closest('a')) expand(false);
  });
  nav.addEventListener('focusin', e => closeGroups(e.target.closest('details')));
  nav.addEventListener('focusout', e => {
    if (e.relatedTarget && !nav.contains(e.relatedTarget)) expand(false);
  });
  small.addEventListener('change', () => expand(false));
  window.addEventListener('hashchange', highlight);
  window.addEventListener('pageshow', () => { expand(false); highlight(); });
  expand(false);
  highlight();
})();
