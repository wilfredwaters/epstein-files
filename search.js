// Type-ahead search for the Places and People lists: the same file in every story app.
// A box at the top of each list hides what does not match. Matching forgives spelling: each word typed must
// appear in the entry, or be within a few edits (Levenshtein distance) of the start of one of its words.
(function(){
'use strict';

function norm(s){ return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9 ]+/g, ' '); }

function lev(a, b){   // edits (insert, delete, change) from a to b
  var prev = [], cur, i, j;
  for(j = 0; j <= b.length; j++){ prev[j] = j; }
  for(i = 1; i <= a.length; i++){
    cur = [i];
    for(j = 1; j <= b.length; j++){ cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); }
    prev = cur;
  }
  return prev[b.length];
}

// Edits forgiven: none for 1–3 letters, one for 4–5, two for longer words.
function tol(t){ return t.length <= 3 ? 0 : t.length <= 5 ? 1 : 2; }

function matches(query, text){
  var words = text.split(' ').filter(Boolean);
  return query.split(' ').filter(Boolean).every(function(t){
    if(text.indexOf(t) >= 0){ return true; }
    var k = tol(t);
    return k > 0 && words.some(function(w){ return lev(t, w.slice(0, t.length)) <= k || lev(t, w) <= k; });
  });
}

// box: where the input goes (before this element); items(): the entries; head(): the section titles, each with
// the entries under it (hidden when none of them match).
function attach(o){
  var list = document.getElementById(o.list);
  if(!list){ return; }
  var box = document.createElement('input');
  box.type = 'search';
  box.className = 'finder';
  box.placeholder = o.placeholder;
  box.setAttribute('aria-label', o.placeholder);
  box.autocomplete = 'off';
  list.parentNode.insertBefore(box, list);
  var none = document.createElement('p');
  none.className = 'lbl finder-none';
  none.hidden = true;
  list.parentNode.insertBefore(none, list.nextSibling);
  function run(){
    var q = norm(box.value).trim(), shown = 0, gs = o.groups(list);
    // Names first: if any entry's name matches, only those show; else entries whose text mentions it.
    var byName = !!q && gs.some(function(g){ return g.items.some(function(el){ return matches(q, norm(o.name(el))); }); });
    gs.forEach(function(g){
      var any = false;
      g.items.forEach(function(el){
        var ok = !q || matches(q, norm(byName ? o.name(el) : o.text(el)));
        el.hidden = !ok;
        if(ok){ any = true; shown++; }
      });
      if(g.head){ g.head.hidden = !!q && !any; }
    });
    none.hidden = !q || shown > 0;
    none.textContent = 'Nothing matches "' + box.value.trim() + '".';
  }
  box.addEventListener('input', run);
  box.addEventListener('keydown', function(ev){ if(ev.key === 'Escape'){ box.value = ''; run(); } ev.stopPropagation(); });
  new MutationObserver(function(){ if(box.value){ run(); } }).observe(list, {childList:true});
}

// Places: <li class="sec"> titles, then <li> entries.
function placeGroups(list){
  var out = [], g = null;
  Array.prototype.forEach.call(list.children, function(li){
    if(li.classList.contains('sec')){ g = {head:li, items:[]}; out.push(g); }
    else { if(!g){ g = {head:null, items:[]}; out.push(g); } g.items.push(li); }
  });
  return out;
}
// People: <h3> titles, then <button class="who"> entries.
function peopleGroups(list){
  var out = [], g = null;
  Array.prototype.forEach.call(list.children, function(el){
    if(el.tagName === 'H3'){ g = {head:el, items:[]}; out.push(g); }
    else if(el.classList.contains('who')){ if(!g){ g = {head:null, items:[]}; out.push(g); } g.items.push(el); }
  });
  return out;
}

function start(){
  attach({list:'placeList', placeholder:'Find a place', groups:placeGroups, text:function(el){ return el.textContent; }, name:function(el){ var s = el.querySelector('span'); return s ? s.textContent : el.textContent; }});
  attach({list:'who', placeholder:'Find a person', groups:peopleGroups, text:function(el){ return el.textContent; }, name:function(el){ var b = el.querySelector('b'), s = el.querySelector('.lbl'); return (b ? b.textContent : '') + ' ' + (s ? s.textContent : ''); }});
  var css = document.createElement('style');
  css.textContent = '.finder{display:block;width:100%;box-sizing:border-box;margin:6px 0 8px;padding:6px 8px;font:14px -apple-system,"Segoe UI",Tahoma,Arial,sans-serif;'
    + 'color:#e8eaed;background:#0f1114;border:1px solid #5f6368;border-radius:4px}.finder:focus{outline:none;border-color:#ffb020}.finder-none{margin:4px 0}';
  document.head.appendChild(css);
}
if(document.readyState === 'loading'){ document.addEventListener('DOMContentLoaded', start); } else { start(); }
window.finder = {matches:function(q, t){ return matches(norm(q).trim(), norm(t)); }, lev:lev};
})();
