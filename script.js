// Só a lógica do seletor de idioma. Os textos ficam em lang/<idioma>.json
// (para mudar um texto ou acrescentar um idioma, não precisa mexer aqui).
// Sem o arquivo de idioma, a página fica em inglês (o texto que já está no HTML).
var RTL = { ar: true, he: true, fa: true, ur: true };
var select = document.getElementById("lang");
var codes = [];
// Pasta do site (onde está este script), para a página /press/ achar lang/ também.
var BASE = (document.currentScript && document.currentScript.src) ? new URL(".", document.currentScript.src).href : "";

function getJSON(path) {
  return fetch(path).then(function (r) {
    if (!r.ok) throw new Error(path);
    return r.json();
  });
}

function pickLang() {
  var q = /[?&]lang=([a-z]{2})/.exec(location.search);
  if (q && codes.indexOf(q[1]) >= 0) return q[1];
  try {
    var s = localStorage.getItem("lang");
    if (s && codes.indexOf(s) >= 0) return s;
  } catch (e) {}
  var list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"];
  for (var i = 0; i < list.length; i++) {
    var c = String(list[i]).slice(0, 2).toLowerCase();
    if (codes.indexOf(c) >= 0) return c;
  }
  return "en";
}

function apply(code) {
  return getJSON(BASE + "lang/" + code + ".json?v=20261211a").then(function (t) {
    var nodes = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < nodes.length; i++) {
      var v = t[nodes[i].getAttribute("data-i18n")];
      if (v) nodes[i].textContent = v;
    }
    // textos que só o leitor de tela ouve (botões do vídeo, seletor de idioma)
    var aria = document.querySelectorAll("[data-i18n-aria]");
    for (var j = 0; j < aria.length; j++) {
      var a = t[aria[j].getAttribute("data-i18n-aria")];
      if (a) aria[j].setAttribute("aria-label", a);
    }
    document.documentElement.lang = code === "pt" ? "pt-BR" : code === "zh" ? "zh-Hans" : code;
    document.documentElement.dir = RTL[code] ? "rtl" : "ltr";
    select.value = code;
    try { localStorage.setItem("lang", code); } catch (e) {}
  }).catch(function () { /* fica em inglês */ });
}

// Janela de vídeo: os botões com data-video abrem o vídeo por cima do site.
// Sem JavaScript, o link continua levando ao YouTube (href normal).
// Com data-playlist (a playlist do jogo no YouTube), as setinhas ‹ › passam
// pelos vídeos do mesmo jogo e, quando um acaba, o próximo começa sozinho.
// Vídeo novo entra na playlist do jogo no YouTube e aparece aqui sem mexer no site.
var modal = document.getElementById("video-modal");
if (modal) {
var frame = modal.querySelector(".vmodal-frame");
var lastBtn = null;
var player = null;
var apiPromise = null;

// O programa do YouTube que deixa as setinhas mandarem no vídeo.
// Só é baixado quando alguém abre um vídeo com playlist.
function loadYouTubeApi() {
  if (apiPromise) return apiPromise;
  apiPromise = new Promise(function (resolve, reject) {
    if (window.YT && window.YT.Player) { resolve(); return; }
    var prev = window.onYouTubeIframeAPIReady;
    var s = document.createElement("script");
    function fail() {
      window.onYouTubeIframeAPIReady = prev;
      if (s.parentNode) s.parentNode.removeChild(s);
      apiPromise = null; // tenta de novo no próximo vídeo
      reject();
    }
    var timer = setTimeout(fail, 10000);
    window.onYouTubeIframeAPIReady = function () { clearTimeout(timer); if (prev) prev(); resolve(); };
    s.onerror = function () { clearTimeout(timer); fail(); };
    s.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(s);
  });
  return apiPromise;
}

function dropPlayer() {
  if (player) { try { player.destroy(); } catch (e) {} }
  player = null;
}

function openVideo(id, vertical, list) {
  dropPlayer();
  frame.innerHTML = "";
  var src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0&playsinline=1";
  if (list) {
    // list + loop: o YouTube toca a playlist do jogo em sequência e recomeça no fim
    src += "&list=" + encodeURIComponent(list) + "&loop=1&enablejsapi=1";
    if (/^https?:/.test(location.origin)) src += "&origin=" + encodeURIComponent(location.origin);
  }
  var f = document.createElement("iframe");
  f.src = src;
  f.title = "YouTube";
  f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
  f.allowFullscreen = true;
  frame.appendChild(f);
  modal.classList.toggle("vertical", !!vertical);
  modal.classList.toggle("has-list", !!list);
  modal.hidden = false;
  document.body.classList.add("no-scroll");
  modal.querySelector(".vmodal-close").focus();
  if (list) {
    loadYouTubeApi().then(function () {
      if (f.parentNode !== frame) return; // a janela já foi fechada ou trocada
      player = new YT.Player(f);
    }, function () {
      // sem o programa do YouTube (bloqueador, rede): o vídeo e a playlist
      // continuam tocando sozinhos, só as setinhas somem
      if (f.parentNode === frame) modal.classList.remove("has-list");
    });
  }
}

function stepVideo(dir) {
  if (!player) return;
  try {
    if (dir > 0 && player.nextVideo) player.nextVideo();
    if (dir < 0 && player.previousVideo) player.previousVideo();
  } catch (e) { /* player ainda carregando */ }
}

// Celular em pé (tela de toque, estreita e mais alta que larga). Tela cheia automática NÃO:
// com ela o botão de tela cheia do próprio YouTube deixa de funcionar direito.
var emPe = window.matchMedia("(pointer: coarse) and (max-width: 760px) and (orientation: portrait)");

function closeVideo() {
  if (modal.hidden) return;
  modal.hidden = true;
  dropPlayer();
  frame.innerHTML = ""; // tira o player: o vídeo para de tocar
  document.body.classList.remove("no-scroll");
  if (lastBtn) lastBtn.focus();
}

document.addEventListener("click", function (e) {
  var b = e.target.closest ? e.target.closest("[data-video]") : null;
  if (b) {
    e.preventDefault();
    lastBtn = b;
    var id = b.getAttribute("data-video"), vertical = b.hasAttribute("data-vertical");
    // Celular em pé: abre a versão em pé do vídeo (o Short do mesmo jogo), que enche a tela.
    var celular = b.getAttribute("data-video-celular");
    if (celular && emPe.matches) { id = celular; vertical = true; }
    openVideo(id, vertical, b.getAttribute("data-playlist"));
  }
});
modal.addEventListener("click", function (e) {
  if (e.target.closest(".vmodal-prev")) { stepVideo(-1); return; }
  if (e.target.closest(".vmodal-next")) { stepVideo(1); return; }
  if (e.target.closest(".vmodal-close")) { closeVideo(); return; }
  if (e.target !== modal) return;
  // no celular as setinhas ficam embaixo do vídeo: um toque no vão entre elas não fecha a janela
  if (modal.classList.contains("has-list")) {
    var bx = modal.querySelector(".vmodal-box").getBoundingClientRect();
    if (e.clientY > bx.bottom && e.clientY < bx.bottom + 70 && e.clientX > bx.left && e.clientX < bx.right) return;
  }
  closeVideo();
});
document.addEventListener("keydown", function (e) {
  if (modal.hidden) return;
  if (e.key === "Escape") closeVideo();
  // setas do teclado = setinhas da tela (‹ à esquerda, › à direita).
  // Alt+seta é o "voltar" do navegador; segurar a tecla não pula vários vídeos.
  if (e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
  if (e.key === "ArrowRight") stepVideo(1);
  if (e.key === "ArrowLeft") stepVideo(-1);
});

// Tab não sai da janela do vídeo: as duas "guardas" invisíveis nas pontas
// devolvem o foco para dentro (vale também quando o foco está no player).
var guards = modal.querySelectorAll(".vmodal-guard");
function lastInside() {
  // a última coisa da janela é o player; sem ele, o botão de fechar
  return frame.querySelector("iframe") || modal.querySelector(".vmodal-close");
}
guards[0].addEventListener("focus", function () { lastInside().focus(); });
guards[1].addEventListener("focus", function () { modal.querySelector(".vmodal-close").focus(); });
}

getJSON(BASE + "lang/index.json?v=20261211a").then(function (idx) {
  select.innerHTML = "";
  idx.languages.forEach(function (l) {
    codes.push(l.code);
    var o = document.createElement("option");
    o.value = l.code;
    o.textContent = l.name;
    select.appendChild(o);
  });
  select.value = "en";
  var start = pickLang();
  if (start !== "en") apply(start);
  select.addEventListener("change", function () { apply(select.value); });
}).catch(function () { select.style.display = "none"; });

// Formulário de streamers/testadores. Desde 04/12 ele grava direto no Formulário Google
// "Testers e creators - site Lippe Studios" (conta lippestudios@gmail.com), do mesmo jeito
// que as sugestões do Milim: o site faz o mesmo pedido que o botão "Enviar" da página do
// formulário. As respostas ficam em Forms > Responses. Trocar o formulário = trocar estes
// endereços e os entry.* (lidos da página pública do formulário).
// ATENÇÃO: não desligar "Accepting responses" no formulário. O site não consegue ler a resposta
// do Google ("no-cors"), então com o formulário fechado ele mostraria "Obrigado" e a inscrição se perderia.
var JOIN_FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeP1l_ZL154eCHQNydKXmHc2AaMRwmtgdwdlTF5ygoYhzpdvg/formResponse";
var JOIN_CAMPOS = { tipo: "entry.455104028", jogo: "entry.395903119", email: "entry.141569634",
  canal: "entry.2092498134", idioma: "entry.1204465243" };
var joinForm = document.getElementById("join-form");
if (joinForm) {
  var tipoSel = joinForm.elements.tipo;
  var canalBox = joinForm.querySelector(".join-channel");
  var okMsg = joinForm.querySelector(".join-ok");
  var errMsg = joinForm.querySelector(".join-err");
  var sendBtn = joinForm.querySelector("button[type=submit]");
  // O canal só aparece (e só é obrigatório) para streamer/creator. Campo escondido não pode ser
  // obrigatório: o navegador travaria o envio sem mostrar onde.
  // Começo fixo do endereço de cada plataforma: a pessoa só digita o nome do canal.
  var PREFIXOS = { twitch: "twitch.tv/", youtube: "youtube.com/@", tiktok: "tiktok.com/@", outra: "" };
  var redeSel = joinForm.elements.rede, prefixo = joinForm.querySelector(".join-prefixo");
  // Tela estreita (menos de 380px): mostra só o "@" (Twitch, YouTube e TikTok), para sobrar espaço de digitar.
  // Num celular dobrado de 280px, "twitch.tv/" deixava uns 30px para o nome (04/12).
  // O que vai para o formulário continua com o endereço completo (canalCompleto usa PREFIXOS e tira o @).
  var CURTOS = { twitch: "@", youtube: "@", tiktok: "@" };
  var estreita = window.matchMedia("(max-width: 379.98px)");
  var syncRede = function () {
    var r = redeSel.value;
    prefixo.textContent = (estreita.matches && CURTOS[r]) || PREFIXOS[r] || "";
    joinForm.elements.canal.placeholder = redeSel.value === "outra" ? "https://…" : "";
  };
  redeSel.addEventListener("change", syncRede);
  if (estreita.addEventListener) estreita.addEventListener("change", syncRede);
  var syncCanal = function () {
    var streamer = tipoSel.value === "streamer";
    canalBox.style.display = streamer ? "" : "none";
    joinForm.elements.canal.required = streamer;
    joinForm.elements.canal.disabled = !streamer; // desligado = o navegador nem confere o que sobrou nele
    syncRede();
  };
  // O que vai para o formulário: começo fixo + nome. Se a pessoa colou o link inteiro, vai como colou.
  var canalCompleto = function () {
    var v = joinForm.elements.canal.value.trim(), pre = PREFIXOS[redeSel.value] || "";
    if (!pre || /^(https?:\/\/|www\.)|[a-z0-9-]+\.[a-z]{2,}\//i.test(v)) return v;
    return pre + v.replace(/^@+/, "");
  };
  tipoSel.addEventListener("change", syncCanal);
  syncCanal();
  // Enquanto envia, o botão fica "aria-disabled" em vez de "disabled": com "disabled" o navegador
  // tira o foco dele, e quem usa só o teclado perde o lugar na página.
  var enviando = false;
  joinForm.addEventListener("submit", function (e) {
    e.preventDefault();
    if (enviando) return;
    okMsg.hidden = true; errMsg.hidden = true;
    // Campo-isca preenchido: pode ser robô, mas o preenchimento automático do Chrome no celular
    // também preenche (04/12: a inscrição do Philippe sumia assim). Então manda sempre, só marcado.
    var suspeito = joinForm.elements.hp_x.value ? " (campo-isca preenchido)" : "";
    var streamer = tipoSel.value === "streamer";
    var dados = new URLSearchParams();
    // Quem marcou "quero aparecer em Criadores parceiros" fica registrado na planilha, com a versão das regras aceitas.
    var destaque = streamer && joinForm.elements.destaque && joinForm.elements.destaque.checked
      ? " + quer aparecer em Criadores parceiros (aceitou regras v1 de 05/12/2026)" : "";
    dados.append(JOIN_CAMPOS.tipo, (streamer ? "Creator / streamer" : "Tester") + destaque + suspeito);
    dados.append(JOIN_CAMPOS.jogo, joinForm.elements.jogo.value);
    dados.append(JOIN_CAMPOS.email, joinForm.elements.email.value.trim());
    dados.append(JOIN_CAMPOS.canal, streamer ? canalCompleto() : "");
    dados.append(JOIN_CAMPOS.idioma, document.documentElement.lang || "en");
    enviando = true;
    sendBtn.setAttribute("aria-disabled", "true");
    // rede parada: desiste em 15 s e mostra o erro, em vez de deixar o botão travado
    var ctrl = window.AbortController ? new AbortController() : null;
    var limite = ctrl ? setTimeout(function () { ctrl.abort(); }, 15000) : 0;
    // "no-cors": o Google não deixa o site ler a resposta; se a rede respondeu, a resposta foi gravada.
    fetch(JOIN_FORM, { method: "POST", mode: "no-cors", body: dados, signal: ctrl ? ctrl.signal : undefined }).then(function () {
      okMsg.hidden = false;
      joinForm.reset();
      syncCanal();
    }).catch(function () {
      errMsg.hidden = false;
    }).then(function () { clearTimeout(limite); enviando = false; sendBtn.removeAttribute("aria-disabled"); });
  });
}

// Pedido de retirada de "Criadores parceiros" (05/12): vai para o mesmo Formulário Google da inscrição,
// com "PEDIDO DE RETIRADA" no campo Tipo, para aparecer na mesma planilha. Prazo prometido no site: 7 dias.
var removeForm = document.getElementById("remove-form");
if (removeForm) {
  var remOk = removeForm.querySelector(".join-ok"), remErr = removeForm.querySelector(".join-err");
  var remBtn = removeForm.querySelector("button[type=submit]"), remEnviando = false;
  removeForm.addEventListener("submit", function (e) {
    e.preventDefault();
    if (remEnviando) return;
    remOk.hidden = true; remErr.hidden = true;
    if (removeForm.elements.hp_x.value) { remOk.hidden = false; removeForm.reset(); return; } // campo-isca: robô
    var dados = new URLSearchParams();
    dados.append(JOIN_CAMPOS.tipo, "PEDIDO DE RETIRADA - Criadores parceiros");
    dados.append(JOIN_CAMPOS.jogo, "-");
    dados.append(JOIN_CAMPOS.email, removeForm.elements.email.value.trim());
    dados.append(JOIN_CAMPOS.canal, removeForm.elements.canal.value.trim());
    dados.append(JOIN_CAMPOS.idioma, document.documentElement.lang || "en");
    remEnviando = true;
    remBtn.setAttribute("aria-disabled", "true");
    var ctrl = window.AbortController ? new AbortController() : null;
    var limite = ctrl ? setTimeout(function () { ctrl.abort(); }, 15000) : 0;
    fetch(JOIN_FORM, { method: "POST", mode: "no-cors", body: dados, signal: ctrl ? ctrl.signal : undefined }).then(function () {
      remOk.hidden = false;
      removeForm.reset();
    }).catch(function () {
      remErr.hidden = false;
    }).then(function () { clearTimeout(limite); remEnviando = false; remBtn.removeAttribute("aria-disabled"); });
  });
}

// Links "Ler as regras" (#creator-rules): abrem a caixa das regras antes de rolar até ela.
(function () {
  var regras = document.getElementById("creator-rules");
  if (!regras) return;
  function abrir() { if (location.hash === "#creator-rules") regras.open = true; }
  document.querySelectorAll('a[href="#creator-rules"]').forEach(function (a) {
    a.addEventListener("click", function () { regras.open = true; });
  });
  window.addEventListener("hashchange", abrir);
  abrir();
})();

// Criadores parceiros (prévia 05/12): lê criadores.json e monta um cartão por criador.
// Formato: [{"nome":"…","plataforma":"twitch|youtube|tiktok|outra","canal":"nome do canal ou https://… se outra","jogo":"Sordim"}]
// Lista vazia ou arquivo faltando = a seção continua escondida.
(function () {
  var box = document.getElementById("creators");
  if (!box) return;
  var URLS = { twitch: "https://www.twitch.tv/", youtube: "https://www.youtube.com/@", tiktok: "https://www.tiktok.com/@" };
  var NOMES = { twitch: "Twitch", youtube: "YouTube", tiktok: "TikTok" };
  // cache "no-cache": o navegador sempre confere se a lista mudou (criador novo aparece na hora, sem trocar o ?v=).
  fetch(BASE + "criadores.json", { cache: "no-cache" }).then(function (r) {
    if (!r.ok) throw new Error("criadores.json");
    return r.json();
  }).then(function (lista) {
    if (!Array.isArray(lista) || !lista.length) return;
    var grid = box.querySelector(".creators-grid");
    var jogou = box.querySelector(".creators-played");
    lista.forEach(function (c) {
      var plat = String(c.plataforma || "").toLowerCase();
      var canal = String(c.canal || "").trim().replace(/^@/, "");
      var conhecida = Object.prototype.hasOwnProperty.call(URLS, plat);
      // Endereço completo (https://…) vale para qualquer plataforma; senão, só o nome do canal numa plataforma conhecida.
      var href = /^https:\/\//.test(canal) ? canal : (conhecida && canal ? URLS[plat] + encodeURIComponent(canal) : "");
      if (!href || !c.nome) return;
      var a = document.createElement("a");
      a.className = "creator-card"; a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer";
      var p = document.createElement("span"); p.className = "creator-plat " + (conhecida ? plat : "");
      p.textContent = conhecida ? NOMES[plat] : "Link";
      var n = document.createElement("strong"); n.className = "creator-name"; n.textContent = c.nome;
      a.appendChild(p); a.appendChild(n);
      if (c.jogo) {
        var g = document.createElement("span"); g.className = "creator-game";
        var j = document.createElement("span"); j.setAttribute("data-i18n", "creators_played");
        j.textContent = jogou ? jogou.textContent : "Played";
        g.appendChild(j); g.appendChild(document.createTextNode(" " + c.jogo));
        a.appendChild(g);
      }
      grid.appendChild(a);
    });
    if (grid.children.length) box.hidden = false;
  }).catch(function () { /* sem lista: seção escondida */ });
})();
