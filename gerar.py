#!/usr/bin/env python3
"""FaceBuy — gerador do site estático de achados e guias de compra.

Uso (na pasta do projeto):
  python -X utf8 gerar.py build            # gera a pasta publicar/
  python -X utf8 gerar.py verificar        # confere regras de conteúdo e da Amazon
  python -X utf8 gerar.py servir [porta]   # prévia em http://127.0.0.1:8790
  python -X utf8 gerar.py publicar [-m msg] # gera, confere e envia ao GitHub Pages
  python -X utf8 gerar.py pauta [proximo]   # pauta editorial / próximo tema
  python -X utf8 gerar.py verificar-rascunho|avisar-rascunho|aprovar|descartar|canal <slug>
  python -X utf8 gerar.py amazon "termo" | conferir-asin B0... | diagnostico [--push]
  python -X utf8 gerar.py achado --asin B0... --titulo "..." --categoria "..." --comentario "..." [--guia slug] [--cupom COD --cupom-regra "..."] [--expira AAAA-MM-DD]

Só biblioteca padrão. Configuração em site.json; conteúdo em conteudo/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
CONTEUDO = RAIZ / "conteudo"
POSTS = CONTEUDO / "posts"
RASCUNHOS = CONTEUDO / "rascunhos"
PAUTA = CONTEUDO / "pauta.json"
# Hermes desta máquina: F:/IA/Hermes no PC de casa, ~/.hermes no servidor (ou HERMES_HOME).
HERMES = Path(os.environ.get("HERMES_HOME") or (r"F:/IA/Hermes" if os.name == "nt" else "~/.hermes")).expanduser()
LOCAL = RAIZ / "local.json"  # ajustes desta máquina, fora do Git (ex.: {"telegram": "direto"})
ACHADOS = CONTEUDO / "achados.json"
ESTATICO = RAIZ / "estatico"
SAIDA = RAIZ / "publicar"

CATEGORIAS = {
    "Dicas de compra": {"slug": "dicas-de-compra", "icone": "tag", "cor": "#4f46e5"},
    "PC e Hardware": {"slug": "pc-e-hardware", "icone": "chip", "cor": "#0e7490"},
    "Casa e Rede": {"slug": "casa-e-rede", "icone": "wifi", "cor": "#15803d"},
    "Áudio e TV": {"slug": "audio-e-tv", "icone": "som", "cor": "#c2410c"},
    "Dispositivos Amazon": {"slug": "dispositivos", "icone": "leitor", "cor": "#7c3aed"},
    "Games": {"slug": "games", "icone": "controle", "cor": "#be123c"},
    "Casa e Cozinha": {"slug": "casa-e-cozinha", "icone": "panela", "cor": "#a16207"},
}
TIPOS = {"guia": "Guia", "comparativo": "Comparativo"}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

ICONES = {
    "tag": '<path d="M3 12V4a1 1 0 0 1 1-1h8l9 9-9 9z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5"/>'
            '<path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "wifi": '<path d="M2 8.5a15 15 0 0 1 20 0"/><path d="M5 12a10 10 0 0 1 14 0"/>'
            '<path d="M8.5 15.5a5 5 0 0 1 7 0"/><circle cx="12" cy="19" r="1"/>',
    "som": '<rect x="2" y="9" width="20" height="6" rx="2"/><circle cx="7" cy="12" r="1"/>'
           '<circle cx="12" cy="12" r="1"/><circle cx="17" cy="12" r="1"/><path d="M6 19h12"/>',
    "leitor": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 9.5h8M8 13h5"/>'
              '<circle cx="12" cy="18" r="1"/>',
    "controle": '<path d="M6 8h12a4 4 0 0 1 4 4v1a4 4 0 0 1-7 2.6L14 14h-4l-1 1.6A4 4 0 0 1 2 13v-1a4 4 0 0 1 4-4z"/>'
                '<path d="M7 10.5v3M5.5 12h3"/><circle cx="16" cy="11" r=".6"/><circle cx="18" cy="13" r=".6"/>',
    "panela": '<path d="M4 11h16v4a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M2 11h20"/>'
              '<path d="M9 4c-1 1 1 2 0 3M13 4c-1 1 1 2 0 3"/>',
    "fogo": '<path d="M12 22a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-1-1-2-2-2-4-3 3-5 5-5 8a7 7 0 0 0 7 7z"/>',
    "busca": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "externo": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "copiar": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
    "livro": '<path d="M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z"/>',
}


def icone(nome: str, classe: str = "ico") -> str:
    return (f'<svg class="{classe}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONES[nome]}</svg>')


def esc(texto) -> str:
    return html.escape(str(texto), quote=True)


def slugify(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def data_br(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def hoje() -> dt.date:
    return dt.date.today()


# --------------------------------------------------------------------------- configuração

def carregar_config() -> dict:
    cfg = json.loads((RAIZ / "site.json").read_text(encoding="utf-8"))
    cfg["url"] = (cfg.get("url") or "").rstrip("/")
    cfg["amazon_tag"] = (cfg.get("amazon_tag") or "").strip()
    return cfg


def link_amazon(asin: str, cfg: dict) -> str:
    url = f"https://www.amazon.com.br/dp/{quote(asin)}"
    if cfg["amazon_tag"]:
        url += f"?tag={quote(cfg['amazon_tag'])}"
    return url


# --------------------------------------------------------------------------- Markdown mínimo

class Markdown:
    """Conversor do subconjunto descrito em conteudo/REGRAS-DE-CONTEUDO.md."""

    def __init__(self, cfg: dict, produtos: dict[str, dict]):
        self.cfg = cfg
        self.produtos = produtos
        self.toc: list[tuple[int, str, str]] = []
        self.ids: set[str] = set()
        self.asins_usados: set[str] = set()

    def inline(self, texto: str) -> str:
        partes = re.split(r"(`[^`]+`)", texto)
        saida = []
        for p in partes:
            if p.startswith("`") and p.endswith("`") and len(p) > 1:
                saida.append(f"<code>{esc(p[1:-1])}</code>")
                continue
            links: list[str] = []

            def guarda_link(m: re.Match) -> str:
                rotulo, alvo = m.group(1), m.group(2).strip()
                if alvo.lower().startswith("amazon:"):
                    asin = alvo.split(":", 1)[1].strip()
                    self.asins_usados.add(asin)
                    a = (f'<a class="afiliado" href="{esc(link_amazon(asin, self.cfg))}" target="_blank" '
                         f'rel="sponsored nofollow noopener">{self.enfase(esc(rotulo))}</a>'
                         f'<span class="publi" title="Link de afiliado: o FaceBuy pode ganhar comissão">publi</span>')
                else:
                    externo = alvo.startswith("http")
                    extra = ' target="_blank" rel="noopener"' if externo else ""
                    a = f'<a href="{esc(alvo)}"{extra}>{self.enfase(esc(rotulo))}</a>'
                links.append(a)
                return f"\x00{len(links) - 1}\x00"

            p = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", guarda_link, p)
            p = self.enfase(esc(p))
            p = re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], p)
            saida.append(p)
        return "".join(saida)

    @staticmethod
    def enfase(t: str) -> str:
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        return t

    def id_para(self, texto: str) -> str:
        base = slugify(html.unescape(re.sub(r"<[^>]+>", "", texto))) or "secao"
        cand, n = base, 2
        while cand in self.ids:
            cand, n = f"{base}-{n}", n + 1
        self.ids.add(cand)
        return cand

    def caixa_produto(self, asin: str) -> str:
        p = self.produtos.get(asin)
        if not p:
            raise ValueError(f"[[produto:{asin}]] sem item correspondente em 'produtos'")
        self.asins_usados.add(asin)
        return (
            '<aside class="produto">'
            f'<div class="produto-info"><span class="produto-loja">Amazon</span>'
            f'<strong class="produto-nome">{esc(p["nome"])}</strong>'
            f'<p>{self.inline(p.get("para_quem", ""))}</p></div>'
            f'<div class="produto-acao"><a class="btn btn-loja" href="{esc(link_amazon(asin, self.cfg))}" '
            f'target="_blank" rel="sponsored nofollow noopener">Ver preço na Amazon {icone("externo")}</a>'
            '<span class="publi-bloco">publi · link de afiliado</span></div></aside>'
        )

    def converter(self, md: str) -> str:
        linhas = md.replace("\r\n", "\n").split("\n")
        out: list[str] = []
        i = 0
        while i < len(linhas):
            linha = linhas[i]
            s = linha.strip()
            if not s:
                i += 1
                continue
            m = re.fullmatch(r"\[\[produto:([A-Z0-9]{10})\]\]", s)
            if m:
                out.append(self.caixa_produto(m.group(1)))
                i += 1
                continue
            m = re.match(r"^(#{2,4})\s+(.*)$", s)
            if m:
                nivel = len(m.group(1))
                conteudo = self.inline(m.group(2).strip())
                hid = self.id_para(conteudo)
                if nivel <= 3:
                    self.toc.append((nivel, hid, html.unescape(re.sub(r"<[^>]+>", "", conteudo))))
                out.append(f'<h{nivel} id="{hid}">{conteudo}</h{nivel}>')
                i += 1
                continue
            if s.startswith("|") and i + 1 < len(linhas) and re.fullmatch(r"\|?[\s:\-|]+\|?", linhas[i + 1].strip()):
                cab = [c.strip() for c in s.strip("|").split("|")]
                i += 2
                corpo = []
                while i < len(linhas) and linhas[i].strip().startswith("|"):
                    corpo.append([c.strip() for c in linhas[i].strip().strip("|").split("|")])
                    i += 1
                th = "".join(f"<th>{self.inline(c)}</th>" for c in cab)
                trs = "".join("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>" for r in corpo)
                out.append(f'<div class="tabela"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
                continue
            if s.startswith(">"):
                bloco = []
                while i < len(linhas) and linhas[i].strip().startswith(">"):
                    bloco.append(linhas[i].strip()[1:].strip())
                    i += 1
                out.append(f"<blockquote><p>{self.inline(' '.join(bloco))}</p></blockquote>")
                continue
            if re.match(r"^([-*]|\d+[.)])\s+", s):
                ordenada = bool(re.match(r"^\d+[.)]\s+", s))
                itens: list[str] = []
                while i < len(linhas):
                    t = linhas[i].strip()
                    mm = re.match(r"^([-*]|\d+[.)])\s+(.*)$", t)
                    if mm and (mm.group(1)[0].isdigit()) != ordenada:
                        break
                    if mm:
                        itens.append(mm.group(2))
                    elif t and itens and linhas[i].startswith((" ", "\t")):
                        itens[-1] += " " + t
                    else:
                        break
                    i += 1
                tag = "ol" if ordenada else "ul"
                out.append(f"<{tag}>" + "".join(f"<li>{self.inline(x)}</li>" for x in itens) + f"</{tag}>")
                continue
            para = [s]
            i += 1
            while i < len(linhas):
                t = linhas[i].strip()
                if (not t or t.startswith(("#", ">", "|", "[[")) or re.match(r"^([-*]|\d+[.)])\s+", t)):
                    break
                para.append(t)
                i += 1
            out.append(f"<p>{self.inline(' '.join(para))}</p>")
        return "\n".join(out)


# --------------------------------------------------------------------------- conteúdo

def ler_post(caminho: Path) -> dict:
    bruto = caminho.read_text(encoding="utf-8").lstrip("\ufeff")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", bruto, re.S)
    if not m:
        raise ValueError(f"{caminho.name}: falta o bloco JSON entre linhas ---")
    meta = json.loads(m.group(1))
    meta["corpo_md"] = m.group(2)
    meta["arquivo"] = caminho.name
    meta.setdefault("produtos", [])
    meta.setdefault("tipo", "guia")
    meta["palavras"] = len(re.findall(r"\w+", re.sub(r"\(amazon:[^)]+\)|\[\[produto:[^\]]+\]\]", "", m.group(2))))
    meta["leitura"] = max(1, round(meta["palavras"] / 200))
    return meta


def carregar_posts() -> list[dict]:
    posts = [ler_post(p) for p in sorted(POSTS.glob("*.md"))]
    posts.sort(key=lambda p: (p["data"], p["titulo"]), reverse=True)
    return posts


def carregar_achados(incluir_expirados: bool = False) -> list[dict]:
    if not ACHADOS.exists():
        return []
    itens = json.loads(ACHADOS.read_text(encoding="utf-8"))
    if not incluir_expirados:
        itens = [a for a in itens if not a.get("expira") or dt.date.fromisoformat(a["expira"]) >= hoje()]
    itens.sort(key=lambda a: (a.get("destaque", False), a["data"]), reverse=True)
    return itens


# --------------------------------------------------------------------------- páginas

class Pagina:
    def __init__(self, cfg: dict, caminho: str):
        """caminho: relativo à raiz do site, ex.: 'index.html' ou 'p/slug/index.html'."""
        self.cfg = cfg
        self.caminho = caminho
        self.prof = caminho.count("/")

    def r(self, alvo: str) -> str:
        """Link relativo para um caminho a partir da raiz ('' = home)."""
        return "../" * self.prof + alvo if (self.prof or alvo) else "./"

    def url_absoluta(self) -> str:
        if not self.cfg["url"]:
            return ""
        c = self.caminho[:-10] if self.caminho.endswith("index.html") else self.caminho
        return f"{self.cfg['url']}/{c}"

    def render(self, titulo: str, corpo: str, descricao: str = "", ativo: str = "", tipo_og: str = "website") -> str:
        cfg = self.cfg
        titulo_comp = f"{titulo} · {cfg['nome']}" if titulo != cfg["nome"] else f"{cfg['nome']} — {cfg['slogan']}"
        desc = esc(descricao or cfg["descricao"])
        canon = self.url_absoluta()
        canon_tag = f'<link rel="canonical" href="{esc(canon)}">\n<meta property="og:url" content="{esc(canon)}">' if canon else ""
        nav = [("", "Início", "inicio"), ("achados/", "Achados", "achados"), ("guias/", "Guias", "guias"),
               ("como-funciona/", "Como funciona", "como")]
        nav_html = "".join(
            f'<a href="{self.r(h)}"{" aria-current=\"page\"" if k == ativo else ""}>{t}</a>' for h, t, k in nav)
        cats = "".join(
            f'<a href="{self.r("categoria/" + c["slug"] + "/")}">{esc(n)}</a>' for n, c in CATEGORIAS.items())
        ano = hoje().year
        return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo_comp)}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="{tipo_og}">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{desc}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{esc(cfg['nome'])}">
{canon_tag}
<meta name="theme-color" content="#4f46e5">
{('<meta name="google-site-verification" content="' + esc(cfg['google_verificacao']) + '">') if cfg.get('google_verificacao') else ''}
<link rel="icon" href="{self.r('assets/favicon.svg')}" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(cfg['nome'])}" href="{self.r('feed.xml')}">
<link rel="stylesheet" href="{self.r('assets/site.css')}">
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo">
  <div class="topo-in">
    <a class="marca" href="{self.r('')}" aria-label="{esc(cfg['nome'])} — página inicial">
      <img src="{self.r('assets/logo.svg')}" alt="" width="34" height="34"><span>Face<b>Buy</b></span>
    </a>
    <form class="busca" action="{self.r('busca/')}" method="get" role="search">
      {icone('busca')}<input type="search" name="q" placeholder="Buscar achados e guias" aria-label="Buscar">
    </form>
    <nav class="menu" aria-label="Principal">{nav_html}</nav>
  </div>
  <nav class="cats" aria-label="Categorias"><div class="cats-in">{cats}</div></nav>
</header>
<main id="conteudo">
{corpo}
</main>
<footer class="rodape">
  <div class="rodape-in">
    <div>
      <p class="rodape-marca">Face<b>Buy</b></p>
      <p>{esc(cfg['descricao'])}</p>
      <p class="declaracao"><strong>Como participante do Programa de Associados da Amazon, sou remunerado pelas compras qualificadas efetuadas.</strong>
      Links marcados com <span class="publi">publi</span> são de afiliado: você não paga nada a mais e o FaceBuy pode receber uma comissão.</p>
    </div>
    <nav aria-label="Institucional">
      <a href="{self.r('sobre/')}">Sobre</a>
      <a href="{self.r('como-funciona/')}">Como escolhemos</a>
      <a href="{self.r('privacidade/')}">Privacidade</a>
      <a href="{self.r('contato/')}">Contato</a>
      <a href="{self.r('feed.xml')}">RSS</a>
      {f'<a href="https://t.me/{esc(cfg["telegram_canal"])}" rel="noopener">Telegram</a>' if cfg.get("telegram_canal") else ""}
    </nav>
  </div>
  <p class="copy">© {ano} {esc(cfg['nome'])}. Preços e disponibilidade mudam a todo momento: confira sempre na página da loja antes de comprar.</p>
</footer>
<script src="{self.r('assets/site.js')}" defer></script>
</body>
</html>
"""


def tile(categoria: str, grande: bool = False) -> str:
    c = CATEGORIAS[categoria]
    return (f'<div class="tile{" tile-g" if grande else ""}" style="--c:{c["cor"]}">'
            f'{icone(c["icone"], "tile-ico")}</div>')


def card_post(pg: Pagina, p: dict) -> str:
    cat = CATEGORIAS[p["categoria"]]
    return f"""<article class="card card-post" data-cat="{cat['slug']}" data-tipo="guia">
  {tile(p['categoria'])}
  <div class="card-corpo">
    <div class="card-meta"><a class="chip" href="{pg.r('categoria/' + cat['slug'] + '/')}" style="--c:{cat['cor']}">{esc(p['categoria'])}</a>
      <span class="badge">{icone('livro')}{TIPOS.get(p['tipo'], 'Guia')}</span><time datetime="{p['data']}">{data_br(p['data'])}</time></div>
    <h3><a href="{pg.r('p/' + p['slug'] + '/')}">{esc(p['titulo'])}</a></h3>
    <p>{esc(p['resumo'])}</p>
    <div class="card-pe"><span class="leitura">{p['leitura']} min de leitura</span>
      <a class="btn btn-sec" href="{pg.r('p/' + p['slug'] + '/')}">Ler guia</a></div>
  </div>
</article>"""


def card_achado(pg: Pagina, a: dict, posts_por_slug: dict, cfg: dict) -> str:
    cat = CATEGORIAS[a["categoria"]]
    cupom = ""
    if a.get("cupom"):
        regra = f'<small>{esc(a.get("cupom_regra", ""))}</small>' if a.get("cupom_regra") else ""
        cupom = (f'<div class="cupom"><span>Cupom</span><code>{esc(a["cupom"])}</code>'
                 f'<button type="button" class="copiar" data-copiar="{esc(a["cupom"])}">{icone("copiar")}Copiar</button>{regra}</div>')
    guia = ""
    if a.get("guia") and a["guia"] in posts_por_slug:
        g = posts_por_slug[a["guia"]]
        guia = f'<a class="link-guia" href="{pg.r("p/" + g["slug"] + "/")}">Entenda no guia: {esc(g["titulo"])}</a>'
    validade = f' · vale até {data_br(a["expira"])}' if a.get("expira") else ""
    fogo = f'<span class="quente">{icone("fogo")}Destaque</span>' if a.get("destaque") else ""
    return f"""<article class="card card-achado" data-cat="{cat['slug']}" data-tipo="achado">
  {tile(a['categoria'])}
  <div class="card-corpo">
    <div class="card-meta"><a class="chip" href="{pg.r('categoria/' + cat['slug'] + '/')}" style="--c:{cat['cor']}">{esc(a['categoria'])}</a>
      {fogo}<time datetime="{a['data']}">{data_br(a['data'])}{validade}</time></div>
    <h3>{esc(a['titulo'])}</h3>
    <p>{esc(a['comentario'])}</p>
    {cupom}
    {guia}
    <div class="card-pe"><span class="loja">Amazon</span>
      <span class="acao"><span class="publi" title="Link de afiliado">publi</span>
      <a class="btn btn-loja" href="{esc(link_amazon(a['asin'], cfg))}" target="_blank" rel="sponsored nofollow noopener">Ver preço na Amazon {icone('externo')}</a></span></div>
  </div>
</article>"""


def lado_direito(pg: Pagina, posts: list[dict]) -> str:
    populares = "".join(
        f'<li><a href="{pg.r("p/" + p["slug"] + "/")}">{esc(p["titulo"])}</a></li>' for p in posts[:6])
    return f"""<aside class="lateral">
  <section class="caixa">
    <h2>Como escolhemos</h2>
    <p>Cada achado vem com o motivo da indicação e, quando faz sentido, um guia explicando o que olhar antes de comprar.
    Não mostramos preço: ele muda a toda hora, então o botão leva direto à página da loja.</p>
    <a href="{pg.r('como-funciona/')}">Ler os critérios</a>
  </section>
  <section class="caixa">
    <h2>Guias recentes</h2>
    <ul class="lista-links">{populares}</ul>
  </section>
  <section class="caixa caixa-aviso">
    <p><span class="publi">publi</span> marca links de afiliado. Você paga o mesmo preço e o FaceBuy pode receber comissão da loja.</p>
  </section>
</aside>"""


def pagina_inicial(cfg, posts, achados, posts_por_slug) -> tuple[str, str]:
    pg = Pagina(cfg, "index.html")
    # Intercala como num feed de promoções: dois achados, um guia.
    feed = []
    fila_a, fila_p = list(achados), list(posts)
    while fila_a or fila_p:
        for _ in range(2):
            if fila_a:
                feed.append(card_achado(pg, fila_a.pop(0), posts_por_slug, cfg))
        if fila_p:
            feed.append(card_post(pg, fila_p.pop(0)))
    abas = ('<div class="abas" role="tablist" aria-label="Filtrar">'
            '<button type="button" role="tab" aria-selected="true" data-filtro="todos">Tudo</button>'
            '<button type="button" role="tab" aria-selected="false" data-filtro="achado">Achados</button>'
            '<button type="button" role="tab" aria-selected="false" data-filtro="guia">Guias</button></div>')
    corpo = f"""<div class="faixa">
  <div class="faixa-in">
    <h1>Achados que valem o clique, com o porquê explicado</h1>
    <p>Selecionamos produtos e escrevemos guias curtos para você comprar sabendo o que está levando.
    Sem preço inflado na vitrine e sem pressa fabricada.</p>
  </div>
</div>
<div class="grade">
  <section class="feed" aria-label="Achados e guias">
    {abas}
    <div class="lista" id="lista">
{chr(10).join(feed)}
    </div>
  </section>
  {lado_direito(pg, posts)}
</div>"""
    return pg.caminho, pg.render(cfg["nome"], corpo, ativo="inicio")


def pagina_lista(cfg, caminho, titulo, intro, cards_fn, itens, posts, ativo="", descricao="") -> tuple[str, str]:
    pg = Pagina(cfg, caminho)
    cards = "\n".join(cards_fn(pg, x) for x in itens) or '<p class="vazio">Nada por aqui ainda.</p>'
    corpo = f"""<div class="grade">
  <section class="feed">
    <header class="cabeca"><h1>{esc(titulo)}</h1><p>{intro}</p></header>
    <div class="lista">
{cards}
    </div>
  </section>
  {lado_direito(pg, posts)}
</div>"""
    return caminho, pg.render(titulo, corpo, descricao=descricao, ativo=ativo)


def pagina_post(cfg, p, posts) -> tuple[str, str, set]:
    pg = Pagina(cfg, f"p/{p['slug']}/index.html")
    produtos = {x["asin"]: x for x in p["produtos"]}
    md = Markdown(cfg, produtos)
    corpo_html = md.converter(p["corpo_md"])
    cat = CATEGORIAS[p["categoria"]]
    toc = ""
    itens_toc = [t for t in md.toc if t[0] == 2 and t[2].lower() != "fontes"]
    if len(itens_toc) >= 3:
        toc = ('<nav class="indice" aria-label="Neste guia"><strong>Neste guia</strong><ol>'
               + "".join(f'<li><a href="#{h}">{esc(t)}</a></li>' for _, h, t in itens_toc) + "</ol></nav>")
    aviso = ""
    if p["produtos"] or md.asins_usados:
        aviso = ('<p class="aviso-publi"><span class="publi">publi</span> Este guia tem links de afiliado da Amazon. '
                 'Se você comprar por eles, o preço é o mesmo e o FaceBuy pode receber uma comissão. '
                 'Isso não muda o que recomendamos.</p>')
    relacionados = [x for x in posts if x["slug"] != p["slug"] and x["categoria"] == p["categoria"]]
    relacionados += [x for x in posts if x["slug"] != p["slug"] and x not in relacionados]
    rel_html = "".join(card_post(pg, x) for x in relacionados[:3])
    jsonld = {
        "@context": "https://schema.org", "@type": "Article", "headline": p["titulo"],
        "description": p["resumo"], "datePublished": p["data"], "inLanguage": "pt-BR",
        "author": {"@type": "Organization", "name": cfg["nome"]},
        "publisher": {"@type": "Organization", "name": cfg["nome"]},
    }
    if pg.url_absoluta():
        jsonld["mainEntityOfPage"] = pg.url_absoluta()
    corpo = f"""<article class="post">
  <nav class="trilha" aria-label="Você está em"><a href="{pg.r('')}">Início</a> › <a href="{pg.r('categoria/' + cat['slug'] + '/')}">{esc(p['categoria'])}</a></nav>
  <header class="post-cabeca">
    {tile(p['categoria'], grande=True)}
    <div>
      <p class="card-meta"><span class="badge">{icone('livro')}{TIPOS.get(p['tipo'], 'Guia')}</span>
      <time datetime="{p['data']}">{data_br(p['data'])}</time> · {p['leitura']} min de leitura</p>
      <h1>{esc(p['titulo'])}</h1>
      <p class="lead">{esc(p['resumo'])}</p>
    </div>
  </header>
  {aviso}
  {toc}
  <div class="texto">
{corpo_html}
  </div>
</article>
<section class="relacionados">
  <h2>Leia também</h2>
  <div class="lista lista-3">{rel_html}</div>
</section>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>"""
    return pg.caminho, pg.render(p["titulo"], corpo, descricao=p["resumo"], tipo_og="article"), md.asins_usados


def pagina_texto(cfg, caminho, titulo, html_corpo, descricao="", ativo="") -> tuple[str, str]:
    pg = Pagina(cfg, caminho)
    corpo = f"""<article class="post post-simples">
  <header class="post-cabeca"><div><h1>{esc(titulo)}</h1></div></header>
  <div class="texto">{html_corpo.replace('{{raiz}}', pg.r(''))}</div>
</article>"""
    return caminho, pg.render(titulo, corpo, descricao=descricao, ativo=ativo)


def paginas_institucionais(cfg) -> list[tuple[str, str]]:
    email = cfg.get("contato_email") or ""
    contato_html = (f'<p>Escreva para <a href="mailto:{esc(email)}">{esc(email)}</a>. Respondemos em até 3 dias úteis.</p>'
                    if email else "<p>O endereço de contato será publicado aqui em breve.</p>")
    sobre = f"""
<p>O <strong>{esc(cfg['nome'])}</strong> é um site independente de achados e guias de compra, criado por {esc(cfg['responsavel'])},
que trabalha com tecnologia da informação e vive comparando especificações antes de comprar qualquer coisa.</p>
<p>A ideia é simples: juntar num lugar só os produtos que valem a atenção e explicar, em português direto,
o que observar antes de gastar. Os guias cobrem PC e hardware, rede doméstica, áudio e TV, games, dispositivos de leitura e casa conectada,
e também o lado prático das compras online, como reconhecer uma promoção de verdade.</p>
<h2>O que você encontra aqui</h2>
<ul>
<li><strong>Achados:</strong> produtos selecionados com o motivo da indicação e para quem eles fazem sentido.</li>
<li><strong>Guias:</strong> textos que explicam termos técnicos, armadilhas comuns e como escolher por perfil de uso.</li>
<li><strong>Comparativos:</strong> quando dois modelos parecidos confundem, mostramos a diferença que importa.</li>
</ul>
<h2>Independência</h2>
<p>Nenhuma marca paga para aparecer. Parte dos links é de afiliado (marcados com <span class="publi">publi</span>):
se você comprar por eles, o preço é o mesmo e o site pode receber uma comissão, o que ajuda a manter o projeto no ar.
Os critérios de escolha estão em <a href="{{{{raiz}}}}como-funciona/">Como escolhemos</a>.</p>
"""
    como = """
<p>Toda indicação do FaceBuy segue os mesmos critérios, escritos aqui para você poder cobrar.</p>
<h2>Critérios de seleção</h2>
<ol>
<li><strong>Especificação conferida:</strong> dados técnicos vêm do fabricante ou de documentação oficial, citados no fim de cada guia.</li>
<li><strong>Produto novo e com garantia no Brasil:</strong> evitamos usados, recondicionados e importados sem garantia local.</li>
<li><strong>Para quem é:</strong> cada achado diz em que situação ele faz sentido e quando é melhor outra opção.</li>
<li><strong>Sem urgência fabricada:</strong> não usamos contagem regressiva nem "últimas unidades".</li>
<li><strong>Promoções com prazo:</strong> quando um achado depende de cupom ou campanha, mostramos a validade e ele sai do site quando a campanha termina.</li>
</ol>
<h2>Por que não mostramos preço</h2>
<p>Preço muda várias vezes ao dia e varia entre vendedores, Pix e parcelado. Em vez de exibir um número que pode estar velho,
o botão <em>Ver preço na Amazon</em> leva direto à página do produto, onde o valor é o atual.</p>
<h2>Links de afiliado</h2>
<p><strong>Como participante do Programa de Associados da Amazon, sou remunerado pelas compras qualificadas efetuadas.</strong>
Os links de afiliado aparecem com o selo <span class="publi">publi</span>, perto do próprio link, como recomenda o Guia de Publicidade por Influenciadores do CONAR.
Você não paga nada a mais por comprar por eles.</p>
"""
    privacidade = """
<p>Esta política explica como o FaceBuy trata dados de quem visita o site. Última atualização: 19 de dezembro de 2026.</p>
<h2>O que coletamos</h2>
<p>O FaceBuy não tem cadastro, comentários, formulários nem ferramentas de análise de audiência, e não grava cookies próprios.
O serviço de hospedagem pode registrar dados técnicos de acesso (como endereço IP e navegador) para segurança e funcionamento, conforme a política dele.</p>
<h2>Links para lojas</h2>
<p>Alguns links levam à Amazon e são links de afiliado. Ao clicar, você passa a navegar no site da loja, que pode usar cookies
e tecnologias semelhantes para registrar que a visita veio do FaceBuy e para outras finalidades descritas na política de privacidade dela.
Terceiros, inclusive a Amazon, podem exibir conteúdo, coletar informações diretamente dos visitantes e usar cookies nos navegadores.
Você pode gerenciar ou apagar cookies nas configurações do seu navegador.</p>
<h2>Seus direitos (LGPD)</h2>
<p>Como não coletamos dados pessoais diretamente, normalmente não há o que consultar ou apagar. Se você nos escreveu por e-mail,
pode pedir a exclusão da mensagem pelo mesmo canal, na página de <a href="{{raiz}}contato/">contato</a>.</p>
<h2>Menores de idade</h2>
<p>O conteúdo é voltado ao público adulto e não coletamos dados de crianças.</p>
"""
    return [
        pagina_texto(cfg, "sobre/index.html", "Sobre o FaceBuy", sobre, "Quem faz o FaceBuy e como o site funciona."),
        pagina_texto(cfg, "como-funciona/index.html", "Como escolhemos os achados", como,
                     "Critérios de seleção, links de afiliado e por que o FaceBuy não exibe preços.", ativo="como"),
        pagina_texto(cfg, "privacidade/index.html", "Política de privacidade", privacidade,
                     "Como o FaceBuy trata dados de visitantes e cookies de lojas parceiras."),
        pagina_texto(cfg, "contato/index.html", "Contato",
                     contato_html + "<p>Sugestões de guias, correções e pedidos de produto são bem-vindos.</p>",
                     "Fale com o FaceBuy."),
    ]


def pagina_busca(cfg, posts) -> tuple[str, str]:
    pg = Pagina(cfg, "busca/index.html")
    corpo = f"""<div class="grade">
  <section class="feed">
    <header class="cabeca"><h1>Buscar</h1><p id="busca-status">Digite um termo na busca acima.</p></header>
    <div class="lista" id="resultados"></div>
  </section>
  {lado_direito(pg, posts)}
</div>"""
    return pg.caminho, pg.render("Buscar", corpo, descricao="Busca nos achados e guias do FaceBuy.")


def pagina_404(cfg) -> tuple[str, str]:
    # 404.html é servido em qualquer profundidade: usa links absolutos pelo url configurado quando houver.
    pg = Pagina(cfg, "404.html")
    corpo = """<article class="post post-simples"><header class="post-cabeca"><div><h1>Página não encontrada</h1></div></header>
<div class="texto"><p>O endereço pode ter mudado ou o achado já saiu do ar porque a campanha terminou.</p>
<p><a class="btn btn-sec" href="./">Voltar ao início</a></p></div></article>"""
    out = pg.render("Página não encontrada", corpo)
    if cfg["url"]:
        out = out.replace('href="./', f'href="{cfg["url"]}/').replace('src="./', f'src="{cfg["url"]}/')
        out = re.sub(r'(href|src)="(assets/|busca/|achados/|guias/|como-funciona/|categoria/|sobre/|privacidade/|contato/|feed\.xml)',
                     lambda m: f'{m.group(1)}="{cfg["url"]}/{m.group(2)}', out)
    return pg.caminho, out


# --------------------------------------------------------------------------- feed, sitemap, busca

def gerar_extras(cfg, posts, achados, caminhos: list[str]) -> dict[str, str]:
    extras: dict[str, str] = {}
    base = cfg["url"]
    indice = [{"t": p["titulo"], "r": p["resumo"], "c": p["categoria"], "u": f"p/{p['slug']}/", "k": "guia"} for p in posts]
    indice += [{"t": a["titulo"], "r": a["comentario"], "c": a["categoria"],
                "u": f"p/{a['guia']}/" if a.get("guia") else "achados/", "k": "achado"} for a in achados]
    extras["busca.json"] = json.dumps(indice, ensure_ascii=False)
    extras["robots.txt"] = "User-agent: *\nAllow: /\n" + (f"Sitemap: {base}/sitemap.xml\n" if base else "")
    if base:
        urls = []
        for c in caminhos:
            if c == "404.html":
                continue
            loc = c[:-10] if c.endswith("index.html") else c
            m = re.fullmatch(r"p/([^/]+)/", loc)
            data = next((p["data"] for p in posts if m and p["slug"] == m.group(1)), "")
            lastmod = f"<lastmod>{data}</lastmod>" if data else ""
            urls.append(f"  <url><loc>{esc(base + '/' + loc)}</loc>{lastmod}</url>")
        extras["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                 + "\n".join(urls) + "\n</urlset>\n")
    itens = []
    for p in posts[:30]:
        link = f"{base}/p/{p['slug']}/" if base else f"p/{p['slug']}/"
        d = dt.datetime.fromisoformat(p["data"] + "T12:00:00-03:00")
        itens.append(f"<item><title>{esc(p['titulo'])}</title><link>{esc(link)}</link><guid>{esc(link)}</guid>"
                     f"<pubDate>{d.strftime('%a, %d %b %Y %H:%M:%S -0300')}</pubDate>"
                     f"<description>{esc(p['resumo'])}</description></item>")
    extras["feed.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
                          f"<title>{esc(cfg['nome'])}</title><link>{esc(base or '')}/</link>"
                          f"<description>{esc(cfg['descricao'])}</description><language>pt-BR</language>"
                          + "".join(itens) + "</channel></rss>\n")
    return extras


# --------------------------------------------------------------------------- build

def build(silencioso: bool = False) -> int:
    cfg = carregar_config()
    posts = carregar_posts()
    achados = carregar_achados()
    posts_por_slug = {p["slug"]: p for p in posts}
    erros = validar(cfg, posts, carregar_achados(incluir_expirados=True), apenas_bloqueantes=True)
    if erros:
        for e in erros:
            print("ERRO:", e)
        return 1

    paginas: list[tuple[str, str]] = [pagina_inicial(cfg, posts, achados, posts_por_slug)]
    for p in posts:
        caminho, out, _ = pagina_post(cfg, p, posts)
        paginas.append((caminho, out))
    paginas.append(pagina_lista(
        cfg, "guias/index.html", "Guias de compra",
        "Explicações diretas sobre o que olhar antes de comprar.", card_post, posts, posts, ativo="guias",
        descricao="Todos os guias de compra e comparativos do FaceBuy."))
    paginas.append(pagina_lista(
        cfg, "achados/index.html", "Achados",
        "Produtos selecionados, cada um com o motivo da indicação. O preço atual fica na página da loja.",
        lambda pg, a: card_achado(pg, a, posts_por_slug, cfg), achados, posts, ativo="achados",
        descricao="Achados selecionados com o motivo de cada indicação."))
    for nome, c in CATEGORIAS.items():
        ps = [p for p in posts if p["categoria"] == nome]
        ac = [a for a in achados if a["categoria"] == nome]
        pg_cat = f"categoria/{c['slug']}/index.html"

        def cards(pg, item, _ps=ps):
            return card_post(pg, item) if item in _ps else card_achado(pg, item, posts_por_slug, cfg)
        itens = sorted(ac + ps, key=lambda x: x["data"], reverse=True)
        paginas.append(pagina_lista(cfg, pg_cat, nome, f"Achados e guias de {nome.lower()}.", cards, itens, posts,
                                    descricao=f"Achados e guias de compra de {nome.lower()} no FaceBuy."))
    paginas += paginas_institucionais(cfg)
    paginas.append(pagina_busca(cfg, posts))
    paginas.append(pagina_404(cfg))

    # Limpa o conteúdo anterior, mas preserva a pasta (pode estar aberta no servidor de prévia),
    # o repositório Git de publicação e o CNAME do domínio.
    SAIDA.mkdir(parents=True, exist_ok=True)
    for item in SAIDA.iterdir():
        if item.name in (".git", "CNAME"):
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    shutil.copytree(ESTATICO, SAIDA / "assets")
    for caminho, conteudo in paginas:
        destino = SAIDA / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8", newline="\n")
    for nome, conteudo in gerar_extras(cfg, posts, achados, [c for c, _ in paginas]).items():
        (SAIDA / nome).write_text(conteudo, encoding="utf-8", newline="\n")
    (SAIDA / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    if cfg.get("indexnow_key"):
        (SAIDA / f"{cfg['indexnow_key']}.txt").write_text(cfg["indexnow_key"], encoding="utf-8", newline="\n")
    raiz_extra = RAIZ / "estatico-raiz"  # arquivos que precisam ficar na raiz do site (verificação do Google etc.)
    if raiz_extra.exists():
        for arq in raiz_extra.iterdir():
            if arq.is_file():
                shutil.copy2(arq, SAIDA / arq.name)
    if not silencioso:
        print(f"OK: {len(paginas)} páginas, {len(posts)} posts, {len(achados)} achados ativos -> {SAIDA}")
        if not cfg["amazon_tag"]:
            print("AVISO: site.json sem amazon_tag — os links da Amazon saem sem ID de associado.")
        if not cfg["url"]:
            print("AVISO: site.json sem url — sitemap.xml e links canônicos não foram gerados.")
    return 0


# --------------------------------------------------------------------------- verificação

PADROES_PROIBIDOS = [
    (r"R\$\s?\d", "preço em reais (a política da Amazon só permite preço vindo da API)"),
    (r"\d+\s?%\s?(de\s)?(off|desconto)", "percentual de desconto"),
    (r"(?<![a-z])amazon\.com\.br/(dp|gp|s\?)", "URL da Amazon escrita direto (use amazon:ASIN)"),
    (r"\b(testei|testamos|comprei|compramos|uso há|usei por)\b", "experiência pessoal inventada"),
    (r"(estrelas|avaliações de clientes|nota \d[,.]\d)", "nota/avaliação de clientes da Amazon"),
]


def validar(cfg, posts, achados, apenas_bloqueantes=False) -> list[str]:
    erros: list[str] = []
    avisos: list[str] = []
    slugs = set()
    for p in posts:
        nome = p["arquivo"]
        for campo in ("titulo", "slug", "data", "categoria", "resumo"):
            if not p.get(campo):
                erros.append(f"{nome}: falta '{campo}'")
        if p.get("categoria") not in CATEGORIAS:
            erros.append(f"{nome}: categoria inválida '{p.get('categoria')}'")
        if p.get("slug") in slugs:
            erros.append(f"{nome}: slug repetido")
        slugs.add(p.get("slug"))
        try:
            dt.date.fromisoformat(p.get("data", ""))
        except ValueError:
            erros.append(f"{nome}: data inválida")
        asins = {x.get("asin") for x in p["produtos"]}
        for x in p["produtos"]:
            if not re.fullmatch(r"[A-Z0-9]{10}", x.get("asin", "")):
                erros.append(f"{nome}: ASIN inválido {x.get('asin')}")
        for m in re.finditer(r"\[\[produto:([^\]]+)\]\]", p["corpo_md"]):
            if m.group(1) not in asins:
                erros.append(f"{nome}: [[produto:{m.group(1)}]] não está em 'produtos'")
        if apenas_bloqueantes:
            continue
        texto = p["corpo_md"] + " " + p["titulo"] + " " + p["resumo"]
        for padrao, motivo in PADROES_PROIBIDOS:
            for m in re.finditer(padrao, texto, re.I):
                trecho = texto[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
                avisos.append(f"{nome}: {motivo}: …{trecho}…")
        if p["palavras"] < 650:
            avisos.append(f"{nome}: só {p['palavras']} palavras (mínimo recomendado 700)")
        if "## Fontes" not in p["corpo_md"]:
            avisos.append(f"{nome}: sem seção '## Fontes'")
        if re.search(r"^#\s", p["corpo_md"], re.M):
            avisos.append(f"{nome}: usa '# ' (H1) no corpo")
        if len(p.get("resumo", "")) > 220:
            avisos.append(f"{nome}: resumo com {len(p['resumo'])} caracteres")
    for a in achados:
        for campo in ("titulo", "asin", "categoria", "comentario", "data"):
            if not a.get(campo):
                erros.append(f"achado {a.get('titulo', '?')}: falta '{campo}'")
        if a.get("categoria") not in CATEGORIAS:
            erros.append(f"achado {a.get('titulo')}: categoria inválida")
        if not apenas_bloqueantes:
            if a.get("guia") and a["guia"] not in slugs:
                avisos.append(f"achado {a['titulo']}: guia '{a['guia']}' não existe")
            if a.get("expira") and dt.date.fromisoformat(a["expira"]) < hoje():
                avisos.append(f"achado {a['titulo']}: expirado em {a['expira']} (fica fora do site)")
            if a.get("cupom") and not a.get("expira"):
                avisos.append(f"achado {a['titulo']}: cupom sem data de validade (a política exige tirar a promoção quando acabar)")
            for padrao, motivo in PADROES_PROIBIDOS:
                if re.search(padrao, a.get("comentario", "") + " " + a.get("titulo", ""), re.I):
                    avisos.append(f"achado {a['titulo']}: {motivo}")
    if apenas_bloqueantes:
        return erros
    if not cfg["amazon_tag"]:
        avisos.append("site.json: amazon_tag vazio (preencher com o novo ID de associado)")
    if not cfg.get("contato_email"):
        avisos.append("site.json: contato_email vazio")
    if len(posts) < 10:
        avisos.append(f"só {len(posts)} posts (a Amazon recomenda pelo menos 10)")
    return erros + [f"aviso: {x}" for x in avisos]


def cmd_verificar() -> int:
    cfg = carregar_config()
    posts = carregar_posts()
    problemas = validar(cfg, posts, carregar_achados(incluir_expirados=True))
    for x in problemas:
        print(x)
    print(f"{len(posts)} posts; {sum(p['palavras'] for p in posts)} palavras no total")
    for p in posts:
        print(f"  {p['palavras']:5d}  {p['categoria']:<20} {p['slug']}")
    return 1 if any(not x.startswith("aviso:") for x in problemas) else 0


def cmd_achado(args) -> int:
    if args.categoria not in CATEGORIAS:
        print("Categoria deve ser uma de:", ", ".join(CATEGORIAS))
        return 1
    itens = json.loads(ACHADOS.read_text(encoding="utf-8")) if ACHADOS.exists() else []
    novo = {"id": slugify(args.titulo)[:60], "titulo": args.titulo, "asin": args.asin, "categoria": args.categoria,
            "comentario": args.comentario, "data": hoje().isoformat()}
    for k in ("guia", "cupom", "cupom_regra", "expira"):
        v = getattr(args, k)
        if v:
            novo[k] = v
    if args.destaque:
        novo["destaque"] = True
    itens.append(novo)
    ACHADOS.write_text(json.dumps(itens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Achado incluído:", novo["id"])
    return build()


def sincronizar_git() -> str | None:
    """Traz o que outra máquina publicou antes de gerar (servidor e PC usam o mesmo repositório).
    main: pull --rebase guardando mudanças locais; gh-pages: volta para o do GitHub (o build regenera tudo).
    Devolve a mensagem de erro, ou None se deu certo."""
    import subprocess

    def g(pasta: Path, *a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(pasta), *a], capture_output=True, text=True, encoding="utf-8")
    f = g(RAIZ, "pull", "--rebase", "--autostash", "origin", "main")
    saida = (f.stdout or "") + (f.stderr or "")
    if f.returncode or "CONFLICT" in saida.upper() or "conflito" in saida.lower():
        g(RAIZ, "rebase", "--abort")
        return "não consegui trazer o main do GitHub: " + saida.strip()[-300:]
    if (SAIDA / ".git").exists():
        e = g(SAIDA, "fetch", "-q", "origin", "gh-pages")
        if e.returncode:
            return "não consegui buscar o gh-pages: " + (e.stderr or "").strip()[-300:]
        g(SAIDA, "reset", "-q", "--hard", "origin/gh-pages")
    return None


def cmd_publicar(mensagem: str | None) -> int:
    """Gera, confere e envia publicar/ (worktree do ramo gh-pages) para o GitHub."""
    import subprocess
    erro = sincronizar_git()
    if erro:
        print("Publicação cancelada:", erro)
        return 1
    if build():
        return 1
    problemas = [x for x in validar(carregar_config(), carregar_posts(), carregar_achados(incluir_expirados=True))
                 if not x.startswith("aviso:")]
    if problemas:
        print("Publicação cancelada:", *problemas, sep="\n  ")
        return 1
    if not (SAIDA / ".git").exists():
        print("publicar/ não é o worktree do ramo gh-pages; veja CONTINUIDADE.md.")
        return 1

    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(SAIDA), *args], capture_output=True, text=True, encoding="utf-8")

    git("add", "-A")
    if not git("status", "--porcelain").stdout.strip():
        print("Nada mudou no site desde a última publicação.")
        print(git_fonte(mensagem or "Atualiza a fonte"))
        return 0
    msg = mensagem or f"Atualiza o site ({dt.datetime.now():%Y-%m-%d %H:%M})"
    c = git("commit", "-m", msg)
    if c.returncode:
        print(c.stdout, c.stderr)
        return 1
    e = git("push", "origin", "gh-pages")
    print(e.stdout, e.stderr, sep="")
    print(git_fonte(msg))
    if e.returncode == 0:
        cfg = carregar_config()
        print("Publicado:", cfg["url"] or "(defina url em site.json)", "— o GitHub Pages leva 1 a 2 minutos para atualizar.")
    return e.returncode


# --------------------------------------------------------------------------- rotina editorial

def ler_pauta() -> list[dict]:
    return json.loads(PAUTA.read_text(encoding="utf-8")) if PAUTA.exists() else []


def gravar_pauta(itens: list[dict]) -> None:
    tmp = PAUTA.with_suffix(".tmp")
    tmp.write_text(json.dumps(itens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(PAUTA)


def marcar_pauta(slug: str, **campos) -> None:
    itens = ler_pauta()
    for i in itens:
        if i["slug"] == slug:
            i.update(campos)
            break
    else:
        itens.append({"slug": slug, **campos})
    gravar_pauta(itens)


def rascunhos_pendentes() -> list[Path]:
    RASCUNHOS.mkdir(parents=True, exist_ok=True)
    return sorted(RASCUNHOS.glob("*.md"), key=lambda x: x.stat().st_mtime)


def cmd_pauta(proximo: bool) -> int:
    itens = ler_pauta()
    if proximo:
        pend = [i for i in itens if i.get("status", "pendente") == "pendente"]
        print(json.dumps(pend[0] if pend else {}, ensure_ascii=False, indent=2))
        return 0
    for i in itens:
        print(f"{i.get('status', 'pendente'):<11} {i['slug']:<48} {i.get('categoria', ''):<20} {i.get('publicar_ate', '')}")
    print("rascunhos esperando aprovação:", [x.stem for x in rascunhos_pendentes()] or "nenhum")
    return 0


def problemas_rascunho(slug: str) -> tuple[dict | None, list[str]]:
    arq = RASCUNHOS / f"{slug}.md"
    if not arq.exists():
        return None, [f"rascunho não encontrado: {arq}"]
    try:
        r = ler_post(arq)
    except Exception as e:  # noqa: BLE001
        return None, [f"formato inválido: {e}"]
    cfg = carregar_config()
    posts = carregar_posts()
    probs = [x for x in validar(cfg, [r], []) if arq.name in x]
    if r.get("slug") != slug:
        probs.append(f"slug do JSON ({r.get('slug')}) diferente do nome do arquivo ({slug})")
    if slug in {p["slug"] for p in posts}:
        probs.append("já existe um post publicado com esse slug")
    existentes = {p["slug"] for p in posts}
    for alvo in re.findall(r"\]\(\.\./([a-z0-9-]+)/\)", r["corpo_md"]):
        if alvo not in existentes:
            probs.append(f"link interno para guia inexistente: ../{alvo}/")
    if r["palavras"] > 1450:
        probs.append(f"aviso: {arq.name}: {r['palavras']} palavras (máximo recomendado 1.400)")
    try:
        pagina_post(cfg, r, posts + [r])
    except Exception as e:  # noqa: BLE001
        probs.append(f"não renderiza: {e}")
    return r, probs


def cmd_verificar_rascunho(slug: str) -> int:
    r, probs = problemas_rascunho(slug)
    for x in probs:
        print(x)
    if r:
        print(f"{r['palavras']} palavras, {len(r['produtos'])} produtos, categoria {r['categoria']}")
    print("OK: rascunho sem problemas" if not probs else f"{len(probs)} problema(s)")
    return 1 if probs else 0


def _caixa_telegram():
    import importlib.util
    spec = importlib.util.spec_from_file_location("nio_caixa", HERMES / "plugins" / "avisos-sessoes" / "caixa.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Caixa(HERMES / "ponte" / "estado" / "telegram-outbox.db",
                     transmitir=lambda m, p: (_ for _ in ()).throw(RuntimeError("somente fila")))


def config_local() -> dict:
    try:
        return json.loads(LOCAL.read_text(encoding="utf-8")) if LOCAL.exists() else {}
    except ValueError:
        return {}


def modo_telegram() -> str:
    """ponte = PC de casa (fila do NioTheBot com código 🔗 que volta para a conversa editorial);
    direto = servidor (Bot API para o chat do Antonio; a resposta cai no Hermes do servidor);
    desligado = não manda nada (testes)."""
    m = (os.environ.get("FACEBUY_TELEGRAM") or config_local().get("telegram") or "").strip().lower()
    if m in ("ponte", "direto", "desligado"):
        return m
    return "ponte" if os.name == "nt" else "direto"


def _env_telegram() -> dict:
    """TELEGRAM_BOT_TOKEN e TELEGRAM_HOME_CHANNEL: ambiente > arquivo de local.json > ponte/telegram.env > HERMES/.env."""
    chaves = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_HOME_CHANNEL")
    vals: dict[str, str] = {k: os.environ[k] for k in chaves if os.environ.get(k)}
    extra = config_local().get("telegram_env")
    arquivos = ([Path(extra).expanduser()] if extra else []) + [HERMES / "ponte" / "telegram.env", HERMES / ".env"]
    for arq in arquivos:
        if not arq.exists():
            continue
        for linha in arq.read_text(encoding="utf-8", errors="replace").splitlines():
            linha = linha.strip()
            if linha.startswith("#") or "=" not in linha:
                continue
            k, v = linha.split("=", 1)
            k = k.strip().removeprefix("export ").strip()
            v = v.strip().strip('"').strip("'")
            if k in chaves and v and k not in vals:
                vals[k] = v
    return vals


def enviar_direto(texto_html: str) -> str:
    env = _env_telegram()
    if not env.get("TELEGRAM_BOT_TOKEN") or not env.get("TELEGRAM_HOME_CHANNEL"):
        return "falhou (faltam TELEGRAM_BOT_TOKEN/TELEGRAM_HOME_CHANNEL)"
    try:
        r = telegram_api("sendMessage", chat_id=env["TELEGRAM_HOME_CHANNEL"], text=texto_html[:4000],
                         parse_mode="HTML", disable_web_page_preview="true")
    except Exception as e:  # noqa: BLE001  (a mensagem do urllib não traz o token)
        return f"falhou ({type(e).__name__})"
    return f"entregue (message_id={r['result']['message_id']})" if r.get("ok") else f"falhou ({r.get('description')})"


def rodape_servidor(ref: str) -> str:
    """Instrução para o Hermes do servidor, que recebe a resposta do Antonio a este aviso."""
    return (f"\n\n<i>🤖 {esc(ref)} · Hermes do servidor: siga "
            f"<code>{esc(RAIZ / 'ferramentas' / 'servidor' / 'RESPOSTAS.md')}</code></i>")


def enviar_telegram(texto_html: str, titulo_codigo: str, sessao: str, esperar: int = 90) -> tuple[str, str]:
    """Avisa o Antonio no Telegram. No PC: fila do NioTheBot com código de resposta ligado à conversa
    editorial. No servidor: Bot API direto, com rodapé que diz ao Hermes de lá o que fazer. Devolve (estado, código)."""
    modo = modo_telegram()
    if modo == "desligado":
        return "não enviado (FACEBUY_TELEGRAM=desligado)", ""
    if modo == "direto":
        return enviar_direto(texto_html + rodape_servidor(titulo_codigo)), ""
    import sqlite3
    import time
    sys.path.insert(0, str(HERMES / "ponte"))
    import codigos  # noqa: E402
    cod = codigos.novo(sessao, "fim", titulo_codigo) if sessao else ""
    if cod:
        texto_html += codigos.rodape(cod)
    ident = _caixa_telegram().incluir(texto_html[:4000])
    fim = time.time() + esperar
    db = HERMES / "ponte" / "estado" / "telegram-outbox.db"
    while time.time() < fim:
        con = sqlite3.connect(str(db), timeout=10)
        try:
            st, mid = con.execute("SELECT status, message_id FROM outbox WHERE id=?", (ident,)).fetchone()
        finally:
            con.close()
        if st == "sent":
            if cod and mid:
                codigos.vincular(cod, mid)
            return f"entregue (message_id={mid})", cod
        if st in ("blocked", "uncertain"):
            return f"falhou ({st})", cod
        time.sleep(3)
    return "na fila (o gateway entrega quando voltar)", cod


def texto_aviso_rascunho(r: dict, lembrete: bool = False, obs: str = "") -> str:
    secoes = [s for s in re.findall(r"^##\s+(.+)$", r["corpo_md"], re.M) if s.strip().lower() != "fontes"]
    fontes = len(re.findall(r"^- \[.+\]\(https?://", r["corpo_md"].split("## Fontes")[-1], re.M))
    prods = "; ".join(p["nome"] for p in r["produtos"]) or "nenhum"
    cab = "⏰ <b>FaceBuy — guia ainda esperando sua aprovação</b>" if lembrete else "📝 <b>FaceBuy — guia novo para aprovar</b>"
    return (f"{cab}\n\n<b>{esc(r['titulo'])}</b>\n{esc(r['resumo'])}\n\n"
            f"<b>Seções:</b> {esc(' · '.join(secoes))}\n<b>Produtos:</b> {esc(prods)}\n"
            f"{esc(r['categoria'])} · {r['palavras']} palavras · {fontes} fontes\n\n"
            + (f"⚠️ {esc(obs)}\n\n" if obs else "")
            + "Responda <b>ok</b> para publicar, ou escreva o que mudar (ou <b>descarta</b>).")


def cmd_avisar_rascunho(slug: str, lembrete: bool, seco: bool, obs: str = "") -> int:
    r, probs = problemas_rascunho(slug)
    if not r or [x for x in probs if not x.startswith("aviso:")]:
        print("Rascunho com problema; corrija antes de avisar:", *probs, sep="\n  ")
        return 1
    texto = texto_aviso_rascunho(r, lembrete, obs)
    if seco:
        print(texto)
        return 0
    cfg = carregar_config()
    estado, cod = enviar_telegram(texto, f"FaceBuy: aprovar {slug}", cfg.get("editorial_sessao", ""))
    marcar_pauta(slug, status="rascunho", titulo=r["titulo"], categoria=r["categoria"],
                 avisado_em=dt.datetime.now().isoformat(timespec="minutes"), codigo=cod)
    print(f"Telegram: {estado}; código {cod or '(sem conversa editorial)'}")
    return 0 if not estado.startswith("falhou") else 1


def git_fonte(mensagem: str) -> str:
    import subprocess

    def g(*a):
        return subprocess.run(["git", "-C", str(RAIZ), *a], capture_output=True, text=True, encoding="utf-8")
    g("add", "-A")
    if g("status", "--porcelain").stdout.strip():
        g("commit", "-m", mensagem)
    e = g("push", "-q", "origin", "main")  # também envia commits locais ainda não enviados
    return "fonte enviada" if e.returncode == 0 else f"fonte: push falhou ({e.stderr.strip()[:120]})"


def esperar_no_ar(url: str, timeout: int = 300) -> bool:
    import time
    import urllib.request
    fim = time.time() + timeout
    while time.time() < fim:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Cache-Control": "no-cache"}), timeout=20) as r:
                if r.status == 200:
                    return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(10)
    return False


def avisar_indexnow(cfg: dict, urls: list[str]) -> str:
    import urllib.error
    import urllib.parse
    import urllib.request
    key, base = cfg.get("indexnow_key"), cfg.get("url")
    if not key or not base or not urls:
        return "IndexNow: sem chave/url"
    corpo = json.dumps({"host": urllib.parse.urlparse(base).netloc, "key": key,
                        "keyLocation": f"{base}/{key}.txt", "urlList": urls[:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corpo,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return f"IndexNow: {r.status}"
    except urllib.error.HTTPError as e:
        return f"IndexNow: HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return f"IndexNow: falhou ({type(e).__name__})"


def urls_do_sitemap() -> list[str]:
    arq = SAIDA / "sitemap.xml"
    return re.findall(r"<loc>([^<]+)</loc>", arq.read_text(encoding="utf-8")) if arq.exists() else []


def _token_bot() -> str:
    """Token do NioTheBot, lido dos arquivos do Hermes desta máquina (fora do Git)."""
    tok = _env_telegram().get("TELEGRAM_BOT_TOKEN")
    if not tok:
        raise RuntimeError("TELEGRAM_BOT_TOKEN não encontrado (ponte/telegram.env, .env do Hermes ou ambiente)")
    return tok


def telegram_api(metodo: str, **params) -> dict:
    import urllib.parse
    import urllib.request
    req = urllib.request.Request(f"https://api.telegram.org/bot{_token_bot()}/{metodo}",
                                 data=urllib.parse.urlencode(params).encode())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def texto_canal(cfg: dict, p: dict) -> str:
    """Post do canal: título, resumo e link para o guia no site (nunca link direto da Amazon nem preço)."""
    url = f"{cfg['url']}/p/{p['slug']}/"
    return (f"🛍️ <b>{esc(p['titulo'])}</b>\n\n{esc(p['resumo'])}\n\n"
            f"👉 <a href=\"{url}\">Ler o guia completo</a>\n\n"
            f"<i>{esc(p['categoria'])} · links de afiliado no site são marcados como publi</i>")


def postar_canal(cfg: dict, p: dict) -> str:
    canal = cfg.get("telegram_canal")
    if not canal:
        return "Canal: não configurado"
    try:
        r = telegram_api("sendMessage", chat_id=f"@{canal}", text=texto_canal(cfg, p), parse_mode="HTML")
        return f"Canal: postado (message_id={r['result']['message_id']})" if r.get("ok") else f"Canal: falhou ({r})"
    except Exception as e:  # noqa: BLE001
        return f"Canal: falhou ({type(e).__name__}: {e})"


def cmd_canal(slug: str) -> int:
    cfg = carregar_config()
    post = next((p for p in carregar_posts() if p["slug"] == slug), None)
    if not post:
        print("Guia publicado não encontrado:", slug)
        return 1
    res = postar_canal(cfg, post)
    print(res)
    return 0 if res.startswith("Canal: postado") else 1


def cmd_aprovar(slug: str) -> int:
    r, probs = problemas_rascunho(slug)
    bloqueantes = [x for x in probs if not x.startswith("aviso:")]
    if not r or bloqueantes:
        print("Não publiquei; rascunho com problema:", *probs, sep="\n  ")
        return 1
    origem = RASCUNHOS / f"{slug}.md"
    destino = POSTS / f"{slug}.md"
    hoje_iso = hoje().isoformat()
    texto = re.sub(r'("data"\s*:\s*")\d{4}-\d{2}-\d{2}(")', rf"\g<1>{hoje_iso}\g<2>", origem.read_text(encoding="utf-8"), count=1)
    destino.write_text(texto, encoding="utf-8", newline="\n")
    origem.unlink()
    marcar_pauta(slug, status="publicado", publicado_em=hoje_iso)
    rc = cmd_publicar(f"Publica: {r['titulo']}")
    if rc:
        return rc
    cfg = carregar_config()
    url = f"{cfg['url']}/p/{slug}/"
    no_ar = esperar_no_ar(url)
    print(("No ar: " if no_ar else "Ainda não respondeu (confira em alguns minutos): ") + url)
    if no_ar:
        print(avisar_indexnow(cfg, [url, f"{cfg['url']}/"]))
        post = next((p for p in carregar_posts() if p["slug"] == slug), None)
        if post:
            print(postar_canal(cfg, post))
    return 0 if no_ar else 2


def cmd_descartar(slug: str) -> int:
    origem = RASCUNHOS / f"{slug}.md"
    if not origem.exists():
        print("Rascunho não encontrado:", slug)
        return 1
    pasta = CONTEUDO / "descartados"
    pasta.mkdir(exist_ok=True)
    origem.replace(pasta / origem.name)
    marcar_pauta(slug, status="descartado")
    print("Descartado:", slug)
    return 0


def _baixar_amazon(url: str) -> tuple[int, str]:
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    import checar_produtos  # noqa: E402
    return checar_produtos.baixar(url)


def cmd_amazon(termo: str) -> int:
    """Acha o ASIN de um produto na busca da Amazon (para os redatores; não mostra preço)."""
    import urllib.parse
    try:
        status, t = _baixar_amazon("https://www.amazon.com.br/s?k=" + urllib.parse.quote_plus(termo))
    except Exception as e:  # noqa: BLE001
        print(f"Busca falhou ({type(e).__name__}).")
        return 1
    vistos: list[str] = []
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', t, re.S):
        titulo = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        j = t.rfind('data-asin="', 0, m.start())
        asin = t[j + 11:j + 21] if j >= 0 else ""
        if not re.fullmatch(r"B0[A-Z0-9]{8}", asin) or asin in vistos or not titulo:
            continue
        vistos.append(asin)
        print(f"{asin}  {titulo[:100]}")
        if len(vistos) >= 12:
            break
    if not vistos:
        print(f"Nenhum resultado (HTTP {status}). A Amazon pode ter pedido verificação anti-robô; "
              "confirme o ASIN com `gerar.py conferir-asin` ou deixe o produto de fora.")
        return 1
    return 0


def cmd_conferir_asin(asins: list[str]) -> int:
    """Abre /dp/ASIN e diz se existe, o título e se tem oferta nova (mesma regra do robô semanal)."""
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    import checar_produtos  # noqa: E402
    ruim = 0
    for a in asins:
        r = checar_produtos.conferir(a.strip().upper())
        ruim += r["estado"] != "ok"
        print(f"{a}: {r['estado']}" + (f" — {r.get('titulo')}" if r.get("titulo") else "")
              + (f" ({r['detalhe']})" if r.get("detalhe") else ""))
    return 1 if ruim else 0


def cmd_diagnostico(testar_push: bool) -> int:
    """Confere se esta máquina consegue rodar o FaceBuy sozinha. Não publica nem manda mensagem."""
    import platform
    import subprocess

    def g(pasta: Path, *a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(pasta), *a], capture_output=True, text=True, encoding="utf-8")
    d: dict = {"maquina": platform.node(), "sistema": f"{platform.system()} {platform.machine()}",
               "python": sys.version.split()[0], "pasta": str(RAIZ), "hermes": str(HERMES),
               "telegram_modo": modo_telegram()}
    gv = subprocess.run(["git", "--version"], capture_output=True, text=True)
    d["git"] = gv.stdout.strip()
    d["origin_fetch"] = g(RAIZ, "remote", "get-url", "origin").stdout.strip()
    d["origin_push"] = g(RAIZ, "remote", "get-url", "--push", "origin").stdout.strip()
    d["main_limpo"] = not g(RAIZ, "status", "--porcelain", "--untracked-files=no").stdout.strip()
    d["gh_pages_worktree"] = (SAIDA / ".git").exists() and g(SAIDA, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if testar_push:
        for nome, pasta, ramo in (("push_main", RAIZ, "main"), ("push_gh_pages", SAIDA, "gh-pages")):
            r = g(pasta, "push", "--dry-run", "origin", ramo)
            d[nome] = "ok" if r.returncode == 0 else ("falhou: " + (r.stderr or r.stdout).strip()[-200:])
    env = _env_telegram()
    d["telegram_token"] = bool(env.get("TELEGRAM_BOT_TOKEN"))
    d["telegram_chat_antonio"] = bool(env.get("TELEGRAM_HOME_CHANNEL"))
    cfg = carregar_config()
    if env.get("TELEGRAM_BOT_TOKEN"):
        try:
            me = telegram_api("getMe")["result"]
            d["bot"] = "@" + me["username"]
            if cfg.get("telegram_canal"):
                m = telegram_api("getChatMember", chat_id=f"@{cfg['telegram_canal']}", user_id=me["id"])["result"]
                d["canal"] = f"@{cfg['telegram_canal']}: {m['status']}, pode postar={m.get('can_post_messages')}"
        except Exception as e:  # noqa: BLE001
            d["bot"] = f"falhou ({type(e).__name__})"
    sys.path.insert(0, str(RAIZ / "ferramentas"))
    import checar_produtos  # noqa: E402
    d["amazon_produto"] = {a: checar_produtos.conferir(a)["estado"] for a in ("B0G4SL3W21", "B09B8VGCR8")}
    try:
        st, t = _baixar_amazon("https://www.amazon.com.br/s?k=kindle")
        n = len(set(re.findall(r'data-asin="(B0[A-Z0-9]{8})"', t)))
        d["amazon_busca"] = f"HTTP {st}, {n} ASINs"
    except Exception as e:  # noqa: BLE001
        d["amazon_busca"] = f"falhou ({type(e).__name__})"
    d["build"] = "ok" if build() == 0 else "falhou"
    probs = validar(cfg, carregar_posts(), carregar_achados(incluir_expirados=True))
    d["verificar_erros"] = [x for x in probs if not x.startswith("aviso:")]
    d["guias"] = len(carregar_posts())
    d["rascunhos"] = [x.stem for x in RASCUNHOS.glob("*.md")] if RASCUNHOS.exists() else []
    print(json.dumps(d, ensure_ascii=False, indent=2))
    return 0


def cmd_servir(porta: int) -> int:
    import functools
    import http.server
    if build():
        return 1
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SAIDA))
    with http.server.ThreadingHTTPServer(("127.0.0.1", porta), handler) as srv:
        print(f"Prévia em http://127.0.0.1:{porta}/  (Ctrl+C para parar)")
        srv.serve_forever()
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Gerador do site FaceBuy")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    sub.add_parser("verificar")
    pa = sub.add_parser("pauta")
    pa.add_argument("proximo", nargs="?", choices=["proximo"])
    for nome in ("verificar-rascunho", "aprovar", "descartar", "canal"):
        sub.add_parser(nome).add_argument("slug")
    av = sub.add_parser("avisar-rascunho")
    av.add_argument("slug")
    av.add_argument("--lembrete", action="store_true")
    av.add_argument("--seco", action="store_true", help="só mostra o texto, não envia")
    av.add_argument("--obs", default="", help="observação para o Antonio (ex.: oferta não conferida)")
    sub.add_parser("indexnow")
    sub.add_parser("amazon").add_argument("termo")
    sub.add_parser("conferir-asin").add_argument("asins", nargs="+")
    sub.add_parser("diagnostico").add_argument("--push", action="store_true", help="testa permissão de envio (dry-run)")
    pb = sub.add_parser("publicar")
    pb.add_argument("-m", "--mensagem")
    s = sub.add_parser("servir")
    s.add_argument("porta", nargs="?", type=int, default=8790)
    a = sub.add_parser("achado")
    a.add_argument("--asin", required=True)
    a.add_argument("--titulo", required=True)
    a.add_argument("--categoria", required=True)
    a.add_argument("--comentario", required=True)
    a.add_argument("--guia")
    a.add_argument("--cupom")
    a.add_argument("--cupom-regra", dest="cupom_regra")
    a.add_argument("--expira")
    a.add_argument("--destaque", action="store_true")
    args = ap.parse_args()
    if args.cmd == "build":
        return build()
    if args.cmd == "verificar":
        return cmd_verificar()
    if args.cmd == "servir":
        return cmd_servir(args.porta)
    if args.cmd == "publicar":
        return cmd_publicar(args.mensagem)
    if args.cmd == "pauta":
        return cmd_pauta(args.proximo == "proximo")
    if args.cmd == "verificar-rascunho":
        return cmd_verificar_rascunho(args.slug)
    if args.cmd == "avisar-rascunho":
        return cmd_avisar_rascunho(args.slug, args.lembrete, args.seco, args.obs)
    if args.cmd == "aprovar":
        return cmd_aprovar(args.slug)
    if args.cmd == "descartar":
        return cmd_descartar(args.slug)
    if args.cmd == "canal":
        return cmd_canal(args.slug)
    if args.cmd == "indexnow":
        print(avisar_indexnow(carregar_config(), urls_do_sitemap()))
        return 0
    if args.cmd == "achado":
        return cmd_achado(args)
    if args.cmd == "amazon":
        return cmd_amazon(args.termo)
    if args.cmd == "conferir-asin":
        return cmd_conferir_asin(args.asins)
    if args.cmd == "diagnostico":
        return cmd_diagnostico(args.push)
    return 1


if __name__ == "__main__":
    sys.exit(main())
