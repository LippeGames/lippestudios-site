"""Poe data-clique="jogo:loja" em todo link de loja do site e avisa se aparecer um que nao conhece.
Uso: python -X utf8 ferramentas/marcar_cliques.py      (pode rodar quantas vezes quiser)"""
import pathlib, re, sys
SITE = pathlib.Path(__file__).resolve().parent.parent
JOGOS = {
    "com.lippegames.milim": "milim", "id6843498791": "milim",
    "com.lippegames.sarrafo": "sarrafo", "id6843527155": "sarrafo",
    "com.lippestudios.crav": "crav", "id6845815905": "crav",
    "com.lippegames.jellumble": "jellumble", "id6851795622": "jellumble",
    "com.lippestudios.domiboom": "domiboom", "id6852508081": "domiboom",
    "com.lippestudios.gulpaburp": "gulpaburp", "id6852638680": "gulpaburp",
    "br.com.fazay.trucodeboteco": "truco", "id6817984451": "truco",
    "app/5601240": "overspray", "p/overspray": "overspray", "app/5631610": "poo-tycoon",
    "com.lippegames.sunhalt": "sunhalt",
}
LOJAS = {"play.google.com": "play", "apps.apple.com": "appstore", "store.steampowered.com": "steam", "store.epicgames.com": "epic"}
LINK = re.compile(r'<a\b[^>]*href="https://(play\.google\.com|apps\.apple\.com|store\.steampowered\.com|store\.epicgames\.com)([^"]*)"[^>]*>')
falta = 0
def marcar(m):
    global falta
    jogo = next((j for k, j in JOGOS.items() if re.search(re.escape(k) + r"(?![\w.])", m[2])), None)
    if not jogo:
        falta += 1; print("NAO CONHECO:", m[1] + m[2]); return m[0]
    limpo = re.sub(r' data-clique="[^"]*"', "", m[0])
    return limpo.replace("<a", f'<a data-clique="{jogo}:{LOJAS[m[1]]}"', 1)
for nome in ("index.html", "press/index.html", "milim/index.html"):
    arq = SITE / nome
    antes = arq.read_bytes().decode("utf-8")
    depois, n = LINK.subn(marcar, antes)
    if depois != antes: arq.write_bytes(depois.encode("utf-8"))
    print(f"{nome}: {n} links de loja")
sys.exit(1 if falta else 0)
