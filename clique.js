// Conta quantas vezes cada botão de loja é apertado (painel.lippestudios.com). Sem cookies.
// Botão novo: pôr data-clique="jogo:loja" no link. Lojas: play, appstore, steam, epic.
// Também conta as visitas e, quando dá para saber, de qual rede social: pelo link com ?de=tiktok ou pelo endereço de onde veio.
// O link vai direto para a loja; se a contagem falhar, a loja abre do mesmo jeito.
(function () {
  var pagina = document.currentScript.getAttribute("data-pagina") || "home";
  var destino = /^(localhost|127\.0\.0\.1)$/.test(location.hostname)
    ? "http://localhost:8790" : "https://painel.lippestudios.com";
  var FONTES = ["instagram", "tiktok", "youtube", "x", "facebook", "twitch", "kick", "reddit", "whatsapp"];

  function fonteDaVisita() {
    var q = new URLSearchParams(location.search), de = (q.get("de") || "").toLowerCase();
    if (q.has("de") && history.replaceState) { // tira do endereço, para o link copiado daqui não contar errado
      q.delete("de");
      history.replaceState(history.state, "", location.pathname + (q.toString() ? "?" + q : "") + location.hash);
    }
    if (FONTES.indexOf(de) >= 0) return de;
    var casa = "";
    try { casa = new URL(document.referrer).hostname; } catch (e) { return ""; }
    var outros = { "t.co": "x", "twitter.com": "x", "youtu.be": "youtube", "fb.com": "facebook",
      "com.instagram.android": "instagram", "com.reddit.frontpage": "reddit", "com.twitter.android": "x", "com.facebook.katana": "facebook" };
    if (outros.hasOwnProperty(casa)) return outros[casa];
    var m = casa.match(/(?:^|\.)(instagram|tiktok|youtube|x|facebook|twitch|kick|reddit|whatsapp)\.(?:com|tv)$/);
    return m ? m[1] : "";
  }
  var de = "";
  try { de = fonteDaVisita(); } catch (e) { /* navegador antigo: segue sem a rede */ }
  function mandar(rota, dados) {
    if (!navigator.sendBeacon) return;
    dados.toque = navigator.maxTouchPoints || 0;
    try { navigator.sendBeacon(destino + rota, JSON.stringify(dados)); } catch (e) { /* bloqueador: segue sem contar */ }
  }
  if (de || pagina !== "milim") mandar("/v", { de: de }); // o convite do Milim abre a loja sozinho: não é visita

  function contar(a) {
    var c = (a.getAttribute("data-clique") || "").split(":");
    if (c.length === 2) mandar("/c", { jogo: c[0], loja: c[1], pagina: pagina, de: de });
  }
  function aoClicar(e) {
    if (e.type === "auxclick" && e.button !== 1) return; // só o botão do meio, que abre outra aba
    var a = e.target.closest && e.target.closest("a[data-clique]");
    if (a) contar(a);
  }
  document.addEventListener("click", aoClicar);
  document.addEventListener("auxclick", aoClicar);
  window.contarClique = contar; // a página /milim/ abre a loja sozinha no celular
})();
