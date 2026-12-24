/* Assistant client (chat) de MultiProShop et des boutiques : bulle en bas à droite.
   Réglages sur la balise <script> : data-endpoint (POST message), data-history (GET), data-name, data-color,
   data-greeting, data-suggestions (séparées par « | »). La conversation est gardée dans localStorage.
   Le texte des réponses est échappé ; seuls **gras**, liens http(s) et adresses e-mail sont mis en forme. */
(function () {
  var me = document.currentScript;
  if (!me || window.__mpsAssistant) return;
  window.__mpsAssistant = true;
  var cfg = {
    endpoint: me.dataset.endpoint || '/assistant/message',
    history: me.dataset.history || '/assistant/history',
    name: me.dataset.name || 'Assistant',
    color: me.dataset.color || '#1f2a44',
    ink: me.dataset.ink || '#fff',
    accent: me.dataset.accent || me.dataset.color || '#1f2a44',  // texte coloré sur fond blanc (prix, suggestions)  // couleur du texte posé sur la couleur (foncé sur un orange clair)
    greeting: me.dataset.greeting || 'Bonjour ! Une question sur un produit, une compatibilité, la livraison ou votre commande ? Je vous réponds tout de suite.',
    suggestions: (me.dataset.suggestions || 'Quel est le délai de livraison ?|Où en est ma commande ?|Comment retourner un produit ?').split('|')
  };
  var KEY = 'mps-assistant:' + location.host;
  var token = null;
  try { token = localStorage.getItem(KEY); } catch (e) {}

  var css = '' +
    '.mpsa-btn{position:fixed;right:20px;bottom:20px;z-index:2147483000;width:60px;height:60px;border-radius:50%;border:0;cursor:pointer;background:' + cfg.color + ';color:' + cfg.ink + ';box-shadow:0 10px 28px -8px rgba(0,0,0,.45);display:grid;place-items:center;transition:transform .15s}' +
    '.mpsa-btn:hover{transform:scale(1.06)}.mpsa-btn svg{width:28px;height:28px}' +
    '.mpsa-hint{position:fixed;right:90px;bottom:32px;z-index:2147483000;background:#fff;color:#222;font:500 14px/1.3 system-ui,sans-serif;padding:10px 14px;border-radius:14px;box-shadow:0 8px 24px -10px rgba(0,0,0,.35);cursor:pointer;max-width:230px}' +
    '.mpsa-box{position:fixed;right:20px;bottom:92px;z-index:2147483001;width:380px;max-width:calc(100vw - 24px);height:560px;max-height:calc(100vh - 120px);background:#fff;border-radius:18px;box-shadow:0 24px 60px -18px rgba(0,0,0,.45);display:none;flex-direction:column;overflow:hidden;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1d1d1f}' +
    '.mpsa-box.open{display:flex}' +
    '@media (max-width:520px){.mpsa-box{right:0;bottom:0;width:100vw;max-width:100vw;height:100%;max-height:100%;border-radius:0}.mpsa-box.open~.mpsa-btn{display:none}}' +
    '.mpsa-head{background:' + cfg.color + ';color:' + cfg.ink + ';padding:14px 16px;display:flex;align-items:center;gap:10px}' +
    '.mpsa-head strong{display:block;font-size:15px}.mpsa-head span{font-size:12px;opacity:.85}' +
    '.mpsa-dot{width:9px;height:9px;border-radius:50%;background:#3ddc84;display:inline-block;margin-right:5px}' +
    '.mpsa-x{margin-left:auto;background:transparent;border:0;color:inherit;font-size:24px;line-height:1;cursor:pointer;padding:4px 8px}' +
    '.mpsa-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;background:#f6f7f9}' +
    '.mpsa-m{max-width:86%;padding:10px 13px;border-radius:16px;white-space:pre-wrap;word-wrap:break-word}' +
    '.mpsa-m a{color:inherit;text-decoration:underline}' +
    '.mpsa-u{align-self:flex-end;background:' + cfg.color + ';color:' + cfg.ink + ';border-bottom-right-radius:4px}' +
    '.mpsa-a{align-self:flex-start;background:#fff;border:1px solid #e6e8eb;border-bottom-left-radius:4px}' +
    '.mpsa-cards{display:flex;flex-direction:column;gap:8px;align-self:stretch}' +
    '.mpsa-card{display:flex;gap:10px;align-items:center;background:#fff;border:1px solid #e6e8eb;border-radius:12px;padding:8px;text-decoration:none;color:inherit}' +
    '.mpsa-card:hover{border-color:' + cfg.accent + '}.mpsa-card img{width:56px;height:56px;object-fit:cover;border-radius:8px;flex:none;background:#eee}' +
    '.mpsa-card b{display:block;font-size:13.5px;font-weight:600;line-height:1.3}.mpsa-card em{font-style:normal;font-size:13px;color:' + cfg.accent + ';font-weight:600}' +
    '.mpsa-sugg{display:flex;flex-wrap:wrap;gap:6px}.mpsa-sugg button{border:1px solid ' + cfg.accent + ';background:#fff;color:' + cfg.accent + ';border-radius:99px;padding:6px 11px;font:13px system-ui,sans-serif;cursor:pointer}' +
    '.mpsa-typing{align-self:flex-start;color:#888;font-size:13px;padding:4px 6px}' +
    '.mpsa-form{display:flex;gap:8px;padding:10px;border-top:1px solid #eceef1;background:#fff}' +
    '.mpsa-form textarea{flex:1;resize:none;border:1px solid #d9dce1;border-radius:12px;padding:10px 12px;font:16px/1.35 system-ui,sans-serif;max-height:110px;min-height:42px}' +
    '.mpsa-form textarea:focus{outline:none;border-color:' + cfg.accent + '}' +
    '.mpsa-form button{border:0;border-radius:12px;background:' + cfg.color + ';color:' + cfg.ink + ';padding:0 14px;cursor:pointer;font-weight:600}' +
    '.mpsa-form button[disabled]{opacity:.5}' +
    '.mpsa-foot{font-size:11px;color:#999;text-align:center;padding:0 10px 8px;background:#fff}';
  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var chatIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';
  var box = document.createElement('div');
  box.className = 'mpsa-box';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', cfg.name);
  box.innerHTML = '<div class="mpsa-head"><div><strong></strong><span><i class="mpsa-dot"></i>Répond en quelques secondes, 24 h/24</span></div>' +
    '<button class="mpsa-x" type="button" aria-label="Fermer">×</button></div>' +
    '<div class="mpsa-log" aria-live="polite"></div>' +
    '<form class="mpsa-form"><textarea rows="1" maxlength="1000" placeholder="Écrivez votre question…" aria-label="Votre message"></textarea>' +
    '<button type="submit" aria-label="Envoyer">➤</button></form>' +
    '<div class="mpsa-foot">Assistant IA : vérifiez les informations importantes sur la fiche produit.</div>';
  box.querySelector('strong').textContent = cfg.name;
  var btn = document.createElement('button');
  btn.className = 'mpsa-btn';
  btn.type = 'button';
  btn.setAttribute('aria-label', 'Ouvrir le chat : ' + cfg.name);
  btn.innerHTML = chatIcon;
  document.body.appendChild(box);
  document.body.appendChild(btn);

  var log = box.querySelector('.mpsa-log');
  var form = box.querySelector('form');
  var input = form.querySelector('textarea');
  var send = form.querySelector('button');
  var loaded = false;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c];
    });
  }
  function format(text) {
    var html = esc(text);
    html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/(https?:\/\/[^\s<]+[^\s<.,;:!?)])/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
    html = html.replace(/(^|[\s(])([\w.+-]+@[\w-]+(?:\.[\w-]+)+)/g, '$1<a href="mailto:$2">$2</a>');
    return html;
  }
  function price(p) {
    return (p.price_from ? 'dès ' : '') + p.price.toFixed(2).replace('.', ',') + ' €';
  }
  function add(role, text, products) {
    var m = document.createElement('div');
    m.className = 'mpsa-m ' + (role === 'user' ? 'mpsa-u' : 'mpsa-a');
    m.innerHTML = role === 'user' ? esc(text) : format(text);
    log.appendChild(m);
    if (products && products.length) {
      var wrap = document.createElement('div');
      wrap.className = 'mpsa-cards';
      products.forEach(function (p) {
        if (!/^\/[\w\/-]*$/.test(p.url)) return;
        var a = document.createElement('a');
        a.className = 'mpsa-card';
        a.href = p.url;
        var img = document.createElement('img');
        img.alt = '';
        img.loading = 'lazy';
        if (/^https?:\/\//.test(p.image_url || '')) img.src = p.image_url;
        var t = document.createElement('div');
        var b = document.createElement('b');
        b.textContent = p.name;
        var e = document.createElement('em');
        e.textContent = price(p);
        t.appendChild(b); t.appendChild(e);
        a.appendChild(img); a.appendChild(t);
        wrap.appendChild(a);
      });
      log.appendChild(wrap);
    }
    log.scrollTop = log.scrollHeight;
  }
  function suggestions() {
    var s = document.createElement('div');
    s.className = 'mpsa-sugg';
    var list = cfg.suggestions.slice();
    if (productId()) list.unshift('Ce produit est-il compatible avec mon appareil ?');
    list.slice(0, 4).forEach(function (q) {
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = q;
      b.addEventListener('click', function () { s.remove(); ask(q); });
      s.appendChild(b);
    });
    log.appendChild(s);
  }
  function productId() {
    var m = location.pathname.match(/\/(?:products|produit)\/(\d+)/);
    return m ? parseInt(m[1], 10) : null;
  }
  function load() {
    if (loaded) return;
    loaded = true;
    if (!token) { add('assistant', cfg.greeting); suggestions(); return; }
    fetch(cfg.history + '?conversation=' + encodeURIComponent(token), {credentials: 'same-origin'})
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var msgs = (d && d.messages) || [];
        if (!msgs.length) { add('assistant', cfg.greeting); suggestions(); return; }
        msgs.forEach(function (m) { add(m.role, m.content, m.products); });
      })
      .catch(function () { add('assistant', cfg.greeting); suggestions(); });
  }
  function ask(text) {
    text = (text || '').trim();
    if (!text || send.disabled) return;
    var sugg = log.querySelector('.mpsa-sugg');
    if (sugg) sugg.remove();
    add('user', text);
    input.value = '';
    send.disabled = true;
    var typing = document.createElement('div');
    typing.className = 'mpsa-typing';
    typing.textContent = cfg.name + ' écrit…';
    log.appendChild(typing);
    log.scrollTop = log.scrollHeight;
    fetch(cfg.endpoint, {
      method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text, conversation: token, product_id: productId(), page: location.pathname})
    }).then(function (r) { return r.json(); })
      .then(function (d) {
        typing.remove();
        if (d.error) { add('assistant', d.error); return; }
        if (d.conversation) { token = d.conversation; try { localStorage.setItem(KEY, token); } catch (e) {} }
        add('assistant', d.reply, d.products);
      })
      .catch(function () { typing.remove(); add('assistant', 'Connexion perdue : réessayez dans un instant.'); })
      .then(function () { send.disabled = false; input.focus(); });
  }
  function open() {
    box.classList.add('open');
    var h = document.querySelector('.mpsa-hint');
    if (h) h.remove();
    load();
    setTimeout(function () { input.focus(); }, 50);
  }
  btn.addEventListener('click', function () { box.classList.contains('open') ? box.classList.remove('open') : open(); });
  box.querySelector('.mpsa-x').addEventListener('click', function () { box.classList.remove('open'); });
  form.addEventListener('submit', function (e) { e.preventDefault(); ask(input.value); });
  input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask(input.value); }
  });
  // Petite invitation sur une fiche produit, une fois par session
  if (productId()) {
    try { if (sessionStorage.getItem(KEY + ':hint')) return; sessionStorage.setItem(KEY + ':hint', '1'); } catch (e) { return; }
    setTimeout(function () {
      if (box.classList.contains('open')) return;
      var h = document.createElement('div');
      h.className = 'mpsa-hint';
      h.textContent = 'Une question sur ce produit ? Compatibilité, taille, délai…';
      h.addEventListener('click', open);
      document.body.appendChild(h);
      setTimeout(function () { h.remove(); }, 9000);
    }, 6000);
  }
})();
