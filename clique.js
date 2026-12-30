// Conta quantas vezes cada botão de loja é apertado (painel.lippestudios.com). Sem cookies.
// Botão novo: pôr data-clique="jogo:loja" no link. Lojas: play, appstore, steam, epic.
// O link vai direto para a loja; se a contagem falhar, a loja abre do mesmo jeito.
(function () {
  var pagina = document.currentScript.getAttribute("data-pagina") || "home";
  var destino = /^(localhost|127\.0\.0\.1)$/.test(location.hostname)
    ? "http://localhost:8790/c" : "https://painel.lippestudios.com/c";

  function contar(a) {
    var c = (a.getAttribute("data-clique") || "").split(":");
    if (c.length !== 2 || !navigator.sendBeacon) return;
    try {
      navigator.sendBeacon(destino, JSON.stringify({ jogo: c[0], loja: c[1], pagina: pagina, toque: navigator.maxTouchPoints || 0 }));
    } catch (e) { /* bloqueador: segue sem contar */ }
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
