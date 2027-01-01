'use strict';
const $ = id => document.getElementById(id);
const player = $('film');
const key = 'hem-hay-cuoi-v1';
const load = name => { try { return localStorage.getItem(key + name); } catch { return null; } };
function store(name, value) { try { localStorage.setItem(key + name, value); } catch {} }
const num = n => String(n).padStart(2, '0');
const hash = ep => '#tap-' + num(ep.n);
const normalize = text => text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
  .replace(/đ/g,'d').replace(/[^a-z0-9]+/g,' ').trim();
const isDom = ep => ep.id.startsWith('EP');
const duration = t => Math.floor(t / 60) + ':' + num(t % 60);
// Keep the original 51 storage keys. Subsequent series use their immutable production IDs.
const storageId = ep => isDom(ep) ? ep.id : ep.n;
const active = () => catalog[index];
const localHost = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
const videoSource = ep => !window.embeddedEpisodes && localHost ? (ep.localVideo || ep.video) : ep.video;
const groups = [...document.querySelectorAll('[data-series]')];
const items = [];
const done = new Set();
let catalog = [], index = -1, collection = 'all', lastWrite = 0, loadTimer, toastTimer;
let ready = false;

function startIndex() {
  const chosen = /^#tap-(\d+)$/i.exec(location.hash) || /^#tap-(\d+)$/i.exec(load('last') || '');
  return chosen ? Math.max(0, catalog.findIndex(ep => ep.n === Number(chosen[1]))) : 0;
}
function updateStatus(i) {
  const ep = catalog[i];
  const item = items[i];
  if (!item) return;
  const watched = done.has(ep.id);
  if (i === index) item.link.setAttribute('aria-current','true');
  else item.link.removeAttribute('aria-current');
  item.link.classList.toggle('finished',watched);
  item.label.textContent = 'Tập ' + num(ep.n) + (isDom(ep) ? ' · ' + ep.id : '') + (watched ? '  ✓ Đã xem' : '');
  $('watched').textContent = done.size ? 'Đã xem ' + done.size + ' / ' + catalog.length + ' tập' : 'Phim hoạt hình tiếng Việt';
}
function createList() {
  const fragment = document.createDocumentFragment();
  for (const [i, ep] of catalog.entries()) {
    if (load('done'+storageId(ep)) === '1') done.add(ep.id);
    const link = document.createElement('a');
    link.href = hash(ep);
    link.className = 'item' + (isDom(ep) ? ' short' : '');
    link.innerHTML = '<span class="thumbnail"><img alt="" loading="lazy" decoding="async"><small></small></span><span class="item-text"><span class="episode"></span><strong></strong></span>';
    const image = link.querySelector('img');
    image.width = ep.width;
    image.height = ep.height;
    image.src = ep.poster;
    link.querySelector('small').textContent = duration(Math.round(ep.seconds));
    link.querySelector('strong').textContent = ep.title;
    link.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choose(i, true, true);
      $('xem').scrollIntoView({block:'start'});
    };
    items.push({link, label:link.querySelector('.episode'), query:normalize(ep.title), group:isDom(ep)?'dom':'hhc'});
    updateStatus(i);
    fragment.append(link);
  }
  $('list').replaceChildren(fragment);
}
function scrollActive() {
  const link = items[index]?.link;
  if (!link || link.hidden) return;
  const a = link.getBoundingClientRect(), b = $('list').getBoundingClientRect();
  if (a.top < b.top || a.bottom > b.bottom) $('list').scrollTop += a.top - b.top - b.height / 3;
}
function filterList() {
  const query = normalize($('filter').value);
  const byNumber = /^(?:tap\s*)?(\d+)$/.exec(query);
  const byId = /^(ep|hhc)\s*(\d+)$/.exec(query);
  let found = 0;
  for (const [i,item] of items.entries()) {
    const ep = catalog[i];
    let match;
    if (byNumber) match = Number(byNumber[1]) === ep.n;
    else if (byId) match = ep.id.toLowerCase().startsWith(byId[1]) && Number(ep.id.replace(/\D/g,'')) === Number(byId[2]);
    else match = item.query.includes(query) || ('tap ' + num(ep.n) + ' ' + item.query).includes(query);
    item.link.hidden = !match || (collection !== 'all' && collection !== item.group);
    if (!item.link.hidden) found++;
  }
  $('list').scrollTop = 0;
  $('matches').textContent = 'Tìm thấy ' + found + ' tập';
  $('matches').hidden = !found || found === catalog.length;
  $('empty').hidden = found > 0;
}
function setCollection(group) {
  collection = group;
  for (const button of groups) button.setAttribute('aria-pressed',String(button.dataset.series === group));
  filterList();
}
function loading(on) {
  clearTimeout(loadTimer);
  $('load').hidden = true;
  if (on) loadTimer = setTimeout(() => {
    if ($('error').hidden && !player.paused) $('load').hidden = false;
  }, 450);
}
function fail() {
  loading(false);
  $('error').hidden = false;
  $('start').hidden = true;
}
function play() {
  const episode = active();
  if (!episode) return;
  $('error').hidden = true;
  $('start').hidden = true;
  player.controls = true;
  loading(true);
  player.play().catch(err => {
    if (err.name === 'AbortError' || episode !== active()) return;
    if (err.name === 'NotAllowedError') {
      loading(false);
      $('start').hidden = false;
      player.controls = false;
    } else fail();
  });
}
function savePosition() {
  if (ready && active() && player.currentTime > 0 && !player.ended && !player.seeking) {
    store('pos'+storageId(active()),player.currentTime);
    lastWrite = Date.now();
  }
}
function choose(i, run = false, push = false) {
  if (!catalog[i]) return;
  const ep = catalog[i];
  if (push && location.hash !== hash(ep)) history.pushState(null,'',hash(ep));
  if (i === index) { if (run) play(); return; }
  savePosition();
  ready = false;
  lastWrite = 0;
  player.pause();
  loading(false);
  const old = index;
  index = i;
  $('title').textContent = ep.title;
  document.title = ep.title + ' · Tập ' + num(ep.n) + ' · Hẻm Hay Cười';
  $('number').textContent = 'TẬP ' + num(ep.n);
  $('runtime').textContent = duration(Math.round(ep.seconds));
  $('series').textContent = isDom(ep) ? ep.series + ' · ' + ep.id : 'Mít & cô Mơ';
  $('description').textContent = ep.description;
  $('previous').disabled = index === 0;
  $('next').disabled = i+1 === catalog.length;
  $('direct').href = $('backup').href = videoSource(ep);
  $('sub').href = ep.vtt;
  $('toast').textContent = '';
  $('error').hidden = true;
  $('start').disabled = $('share').disabled = false;
  $('start').hidden = false;
  $('screen').classList.toggle('portrait',isDom(ep));
  $('screen').style.setProperty('--cover','url("' + new URL(ep.poster, document.baseURI).href + '")');
  player.controls = false;
  player.poster = ep.poster;
  player.setAttribute('aria-label',document.title);
  player.src = videoSource(ep);
  player.load();
  store('last', hash(ep));
  updateStatus(old);
  updateStatus(i);
  scrollActive();
  if (run) play();
}
$('auto').checked = load('advance') !== 'off';
$('auto').onchange = () => store('advance', $('auto').checked ? 'on' : 'off');
$('filter').oninput = filterList;
for (const button of groups) button.onclick = () => setCollection(button.dataset.series);
$('clear').onclick = () => { $('filter').value = ''; setCollection('all'); $('filter').focus(); };
$('start').onclick = play;
$('previous').onclick = () => choose(index-1,true,true);
$('next').onclick = () => choose(index+1,true,true);
$('retry').onclick = () => { ready = false; player.load(); play(); };
player.onloadedmetadata = () => {
  if (!active() || player.currentSrc !== player.src) return;
  ready = true;
  const pos = Number(load('pos'+storageId(active())));
  if (pos > 2 && pos < player.duration - 2) player.currentTime = pos;
};
player.ontimeupdate = () => {
  if (!player.paused && Date.now() - lastWrite > 1200) savePosition();
};
player.onwaiting = () => loading(true);
player.onplaying = () => loading(false);
player.onpause = () => { loading(false); savePosition(); };
player.onerror = () => { if (player.error) fail(); };
player.onended = () => {
  if (!ready || !player.ended) return;
  store('pos'+storageId(active()),0);
  store('done'+storageId(active()),'1');
  done.add(active().id);
  updateStatus(index);
  if ($('auto').checked && catalog[index+1]) choose(index+1,true,true);
};
$('share').onclick = async () => {
  const url = new URL(hash(active()), location.href).href;
  try {
    await navigator.clipboard.writeText(url);
    $('toast').textContent = 'Đã sao chép đường dẫn tập ' + num(active().n);
  } catch { $('toast').textContent = url; }
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $('toast').textContent = ''; }, 4000);
};
window.addEventListener('pagehide', savePosition);
window.addEventListener('hashchange', () => {
  if (catalog.length && location.hash.startsWith('#tap-')) {
    const chosen = startIndex();
    if (location.hash !== hash(catalog[chosen])) history.replaceState(null,'',hash(catalog[chosen]));
    choose(chosen);
  }
});
async function boot() {
  try {
    if (window.embeddedEpisodes) {
      catalog = window.embeddedEpisodes;
    } else if (location.protocol === 'file:') {
      location.replace('../XEM-PHIM.html' + location.hash);
      return;
    } else {
      const response = await fetch('episodes.json', {cache:'no-cache'});
      if (!response.ok) throw new Error('catalog');
      catalog = await response.json();
    }
    if (!Array.isArray(catalog) || !catalog.length ||
        catalog.some((ep,i) => !Number.isInteger(ep.n) || ep.n < 1 || (i > 0 && ep.n <= catalog[i-1].n) ||
          !ep.id || !ep.video || !ep.poster || !ep.vtt || !(ep.seconds>0)) ||
        new Set(catalog.map(ep => ep.id)).size !== catalog.length) throw new Error('catalog');
    $('total').textContent = catalog.length + ' tập';
    $('home').href = hash(catalog[0]);
    createList();
    const chosen = startIndex();
    if (location.hash.startsWith('#tap-') && location.hash !== hash(catalog[chosen])) history.replaceState(null,'',hash(catalog[chosen]));
    choose(chosen);
    filterList();
    scrollActive();
  } catch {
    $('errorText').textContent = 'Chưa tải được danh sách tập.';
    $('backup').hidden = true;
    $('retry').onclick = () => location.reload();
    fail();
  }
}
boot();
