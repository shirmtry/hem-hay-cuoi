'use strict';
const $ = id => document.getElementById(id);
const player = $('film');
const key = 'hem-hay-cuoi-v1';
const load = name => { try { return localStorage.getItem(key + name); } catch { return null; } };
function store(name, value) { try { localStorage.setItem(key + name, value); } catch {} }
let catalog = [], index = -1, lastWrite = 0, loadTimer;
const duration = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2,'0');
const num = n => String(n).padStart(2, '0');
const hash = ep => '#tap-' + num(ep.n);
const normalize = v => v.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').trim();
const active = () => catalog[index];
const startIndex = () => Math.max(0, catalog.findIndex(ep => hash(ep) === (location.hash.startsWith('#tap-') ? location.hash : load('last'))));
$('auto').checked = load('advance') !== 'off';
$('auto').onchange = () => store('advance', $('auto').checked ? 'on' : 'off');
function drawList(scroll = false) {
  const q = normalize($('filter').value);
  const frag = document.createDocumentFragment();
  for (const [i, ep] of catalog.entries()) {
    if (q && !normalize('Tập ' + num(ep.n) + ' ' + ep.title).includes(q)) continue;
    const link = document.createElement('a');
    link.href = hash(ep); link.className = 'item';
    if (index === i) link.setAttribute('aria-current', 'true');
    link.innerHTML = '<span class="thumbnail"><img alt="" loading="lazy"><small></small></span><span><span class="episode"></span><strong></strong></span>';
    link.querySelector('img').src = ep.poster;
    link.querySelector('small').textContent = duration(Math.round(ep.seconds));
    link.querySelector('.episode').textContent = 'Tập ' + num(ep.n) + (index === i ? '  •  Đang chọn' : load('done'+ep.n) ? '  ✓ Đã xem' : '');
    link.querySelector('strong').textContent = ep.title;
    link.onclick = e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); choose(i, true, true); $('xem').scrollIntoView({block:'start'}); };
    frag.append(link);
  }
  $('list').replaceChildren(frag);
  $('empty').hidden = !!$('list').childElementCount;
  const item = $('list').querySelector('[aria-current]');
  if (item && scroll) {
    const a = item.getBoundingClientRect(), b = $('list').getBoundingClientRect();
    if (a.top < b.top || a.bottom > b.bottom) $('list').scrollTop += a.top - b.top - b.height / 3;
  }
}
function loading(on) {
  clearTimeout(loadTimer); $('load').hidden = true;
  if (on) loadTimer = setTimeout(() => { if ($('error').hidden && !player.paused) $('load').hidden = false; }, 450);
}
function fail() {
  loading(false); $('error').hidden = false; $('start').hidden = true;
}
function play() {
  $('error').hidden = true; $('start').hidden = true; player.controls = true;
  loading(true);
  player.play().catch(err => {
    if (err.name === 'AbortError') return;
    if (err.name === 'NotAllowedError') { loading(false); $('start').hidden = false; player.controls = false; }
    else fail();
  });
}
function choose(i, run = false, push = false) {
  if (!catalog[i]) return;
  if (push && location.hash !== hash(catalog[i])) history.pushState(null,'',hash(catalog[i]));
  if (i === index) { if (run) play(); return; }
  player.pause(); loading(false); index = i;
  const ep = active();
  $('title').textContent = ep.title;
  document.title = ep.title + ' · Tập ' + num(ep.n) + ' · Hẻm Hay Cười';
  $('number').textContent = 'TẬP ' + num(ep.n);
  $('runtime').textContent = duration(Math.round(ep.seconds));
  $('description').textContent = ep.description;
  $('previous').disabled = index === 0; $('next').disabled = i+1 === catalog.length;
  $('direct').href = $('backup').href = ep.video;
  $('sub').href = ep.vtt;
  $('error').hidden = true; $('start').hidden = false;
  player.controls = false; player.poster = ep.poster;
  player.setAttribute('aria-label',document.title);
  // The browser fetches just the selected MP4 in byte ranges. Avoid a full blob download.
  player.src = ep.video; player.load();
  store('last', hash(ep)); drawList(true);
  if (run) play();
}
$('filter').oninput = () => drawList();
$('start').onclick = play;
$('previous').onclick = () => choose(index-1,true,true);
$('next').onclick = () => choose(index+1,true,true);
$('retry').onclick = () => { player.load(); play(); };
player.onloadedmetadata = () => {
  const pos = Number(load('pos'+active().n));
  if (pos > 2 && pos < player.duration - 2) player.currentTime = pos;
};
player.ontimeupdate = () => {
  if (index >= 0 && !player.paused && Date.now() - lastWrite > 1200) {
    lastWrite = Date.now(); store('pos'+active().n,player.currentTime);
  }
};
player.onwaiting = () => loading(true);
player.onplaying = player.onpause = () => loading(false);
player.onerror = fail;
player.onended = () => {
  store('pos'+active().n,0); store('done'+active().n,'1');
  if ($('auto').checked && catalog[index+1]) choose(index+1,true,true);
  else drawList();
};
$('share').onclick = async () => {
  const url = new URL(hash(active()), location.href).href;
  try { await navigator.clipboard.writeText(url); $('toast').textContent = 'Đã sao chép đường dẫn tập ' + num(active().n); }
  catch { $('toast').textContent = url; }
  setTimeout(() => { $('toast').textContent = ''; }, 4000);
};
window.addEventListener('popstate', () => { if (catalog.length && location.hash.startsWith('#tap-')) choose(startIndex()); });
async function boot() {
  try {
    const response = await fetch('episodes.json', {cache:'no-cache'});
    if (!response.ok) throw new Error('catalog');
    catalog = await response.json();
    if (!catalog.length) throw new Error('empty');
    $('total').textContent = catalog.length + ' tập'; choose(startIndex());
  } catch {
    $('errorText').textContent = 'Chưa tải được danh sách tập.';
    $('backup').href = 'https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi/tree/main/videos';
    $('backup').textContent = 'Kho phim'; $('retry').onclick = () => location.reload(); fail();
  }
}
boot();
