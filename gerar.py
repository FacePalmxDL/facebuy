#!/usr/bin/env python3
"""FaceBuy — gerador do site estático de achados e guias de compra.

Uso (na pasta do projeto):
  python -X utf8 gerar.py build            # gera a pasta publicar/
  python -X utf8 gerar.py verificar        # confere regras de conteúdo e da Amazon
  python -X utf8 gerar.py servir [porta]   # prévia em http://127.0.0.1:8790
  python -X utf8 gerar.py publicar [-m msg] # gera, confere e envia ao GitHub
  python -X utf8 gerar.py passagem          # páginas que levam do endereço antigo ao novo (só gera a pasta)
  python -X utf8 gerar.py pauta [proximo]   # pauta editorial / próximo tema
  python -X utf8 gerar.py verificar-rascunho|avisar-rascunho|aprovar|descartar|canal <slug>
  python -X utf8 gerar.py link <slug> [--onde telegram|whatsapp|instagram] [--campanha nome]  # link para divulgar
  python -X utf8 gerar.py amazon "termo" | conferir-asin B0... | diagnostico [--push]
  python -X utf8 gerar.py achado --asin B0... --titulo "..." --categoria "..." --comentario "..." [--guia slug] [--cupom COD --cupom-regra "..."] [--expira AAAA-MM-DD]

Só biblioteca padrão. Configuração em site.json; conteúdo em conteudo/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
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
# Hermes desta máquina: HERMES_HOME; sem ela, a pasta "Hermes" duas acima do projeto (computador) ou ~/.hermes (servidor).
HERMES = Path(os.environ.get("HERMES_HOME") or next((p / "Hermes" for p in RAIZ.parents[1:2] if (p / "Hermes").is_dir()), "~/.hermes")).expanduser()
LOCAL = RAIZ / "local.json"  # ajustes desta máquina, fora do Git (ex.: {"telegram": "direto"})
ACHADOS = CONTEUDO / "achados.json"
ESTATICO = RAIZ / "estatico"
SAIDA = RAIZ / "publicar"
PASSAGEM = RAIZ / "passagem"  # páginas curtas que levam do endereço antigo ao novo (gerar.py passagem)
VITRINE = CONTEUDO / "vitrine.json"      # destaques da página inicial, com data de início e fim
SINONIMOS = CONTEUDO / "sinonimos.json"  # palavras que a busca trata como iguais
CONFERIDOS = CONTEUDO / "conferidos.json"  # ASIN -> último dia em que o produto foi visto à venda
FOTOS = CONTEUDO / "fotos.json"          # fotos de produto que podemos usar, uma por ASIN, com autor e licença

# "rotulo" é o nome que o visitante vê (sem ele, vale o nome da categoria); "intro" abre a página da categoria.
# "rotulo_com_mais" passa a valer quando o assunto tiver dois guias ou mais. O "slug" é o endereço: não mudar.
# Um guia mora em um assunto e pode aparecer também em outro, com "tambem_em" no bloco JSON dele.
CATEGORIAS = {
    "Dicas de compra": {"slug": "dicas-de-compra", "icone": "tag", "cor": "#4f46e5",
                        "intro": "Desconto de verdade ou de mentira, a melhor época para comprar e o que olhar antes de pagar."},
    "PC e Hardware": {"slug": "pc-e-hardware", "icone": "chip", "cor": "#0e7490",
                      "intro": "Peças e acessórios para computador e notebook: o que muda no uso e o que é só número na caixa."},
    "Casa e Rede": {"slug": "casa-e-rede", "icone": "wifi", "cor": "#15803d",
                    "intro": "Internet que chega em todos os cômodos, casa conectada e proteção para quando a luz cai."},
    "Celular e Energia": {"slug": "celular-e-energia", "rotulo": "Celular e energia", "icone": "powerbank", "cor": "#b45309",
                          "intro": "Power bank e carregador que dão conta do seu celular, e o que manter ligado quando a luz cai."},
    "Áudio e TV": {"slug": "audio-e-tv", "icone": "som", "cor": "#c2410c",
                   "intro": "Som para a sala, do tamanho do ambiente e com a entrada que a sua TV tem."},
    "Dispositivos Amazon": {"slug": "dispositivos", "rotulo": "Kindle e Alexa", "icone": "leitor", "cor": "#7c3aed",
                            "intro": "A diferença entre um Kindle e outro, entre um Echo e outro, e para quem é cada um."},
    "Games": {"slug": "games", "icone": "controle", "cor": "#be123c",
              "intro": "Controles e acessórios para jogar no PC e no console, e o que muda de um para o outro."},
    "Casa e Cozinha": {"slug": "casa-e-cozinha", "rotulo": "Casa e clima", "rotulo_com_mais": "Casa, clima e cozinha",
                       "icone": "ar", "cor": "#a16207",
                       "intro": "Aparelhos para a casa: o tamanho certo, quanto gastam, a instalação e o que evitar."},
}
TIPOS = {"guia": "Guia", "comparativo": "Comparativo"}
MINIMO_GOOGLE = 500  # palavras nossas para uma página de guia ou de produto entrar no Google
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
    # Ícones por assunto: o guia escolhe com "icone" no bloco JSON; sem ele, vale o da categoria.
    "ar": '<rect x="2" y="4" width="20" height="8" rx="2"/><path d="M6 9h12"/>'
          '<path d="M7 16c0 2-2 2-2 4M12 16c0 2-1 2-1 4M17 16c0 2 2 2 2 4"/>',
    "ssd": '<rect x="2" y="7" width="20" height="10" rx="1.5"/><path d="M5 17v2M8 17v2M11 17v2"/>'
           '<rect x="6" y="10" width="5" height="4"/><rect x="14" y="10" width="4" height="4"/>',
    "tomada": '<circle cx="12" cy="12" r="9"/><circle cx="8.5" cy="11" r=".8"/><circle cx="15.5" cy="11" r=".8"/>'
              '<circle cx="12" cy="14.5" r=".8"/>',
    "fonte": '<rect x="2.500" y="5" width="19" height="14" rx="2"/><circle cx="9.500" cy="12" r="4"/><circle cx="9.500" cy="12" r=".6"/>'
             '<path d="M17.500 9v.01M17.500 12v.01M17.500 15v.01"/>',
    "powerbank": '<rect x="6.500" y="4.500" width="11" height="17" rx="2.500"/><path d="M10 4.500v-2h4v2"/><path d="m12.700 8.500-2.700 4.300h4l-2.700 4.200"/>',
    "roteador": '<rect x="2.500" y="13" width="19" height="6.500" rx="2"/><path d="M6.500 13V5M17.500 13V5M6.500 16.300v.01M10 16.300v.01"/><path d="M10 7.500a3 3 0 0 1 4 0"/>',
    "torre": '<rect x="6" y="2.500" width="12" height="19" rx="2"/><path d="M9.500 6h5"/><path d="m12.800 9.500-2.600 4h3.600l-2.600 4"/>',
    "caixas": '<rect x="3" y="5" width="7" height="14" rx="1.500"/><rect x="14" y="5" width="7" height="14" rx="1.500"/>'
              '<circle cx="6.500" cy="14.500" r="1.800"/><circle cx="17.500" cy="14.500" r="1.800"/><path d="M6.500 8.500v.01M17.500 8.500v.01"/>',
    "raio": '<path d="M13 2 5 13h6l-1 9 9-12h-6z"/>',
    "bateria": '<rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 10.5v3"/><path d="m11 9-2.5 3.5h4L10 16"/>',
    "alexa": '<path d="M7.800 19.500a9 9 0 1 1 8.400 0z"/><path d="M4 15c2 1.400 4.800 2.200 8 2.200s6-.8 8-2.200"/>',
    "tela": '<rect x="2.500" y="4.500" width="19" height="12.500" rx="2"/><path d="M7 17l-1.500 3h13L17 17"/>',
    "calendario": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="m9 15 2 2 4-4"/>',
    "lupa": '<circle cx="10.500" cy="10.500" r="7"/><path d="m20.500 20.500-5-5"/><path d="M8 13l5-5"/>'
            '<circle cx="8.500" cy="8.500" r=".6"/><circle cx="12.500" cy="12.500" r=".6"/>',
    "caixa": '<path d="M3 8l9-5 9 5v8l-9 5-9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/><path d="m7.500 5.500 9 5"/>',
    "lampada": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.500c.8.800 1 1.500 1 2.500h6c0-1 .2-1.700 1-2.500A6 6 0 0 0 12 3z"/>',
    "cartao": '<path d="M7 3h8l4 4v14H7z"/><path d="M10 6v3M13 6v3M16 7.500V9"/><path d="M10 15h6"/>',
    "abre": '<path d="m6 9 6 6 6-6"/>',
    "seta": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "certo": '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
    "livro": '<path d="M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z"/>',
}


def icone(nome: str, classe: str = "ico") -> str:
    return (f'<svg class="{classe}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONES[nome]}</svg>')


def rotulo_cat(nome: str) -> str:
    """Nome da categoria como o visitante lê."""
    return CATEGORIAS[nome].get("rotulo", nome)


def esc(texto) -> str:
    return html.escape(str(texto), quote=True)


def esc_titulo(texto) -> str:
    """Título na tela: palavra de uma letra só não fica sozinha no fim da linha ("mesh: o / que comprar"), e o que se lê junto
    ("Switch 2", "faz falta") não se separa."""
    t = re.sub(r"(?<=\s)([aeoéàAEOÉÀ]) (?=\S)", "\\1\u00a0", esc(texto))
    return re.sub(r"(?<=\w) (?=\d+\b)", "\u00a0", t).replace("faz falta", "faz\u00a0falta")


def junta_medida(html_: str) -> str:
    """O número não se separa da unidade no fim da linha ("6,5 / ms")."""
    return re.sub(r"(?<=\d) (?=(ms|W|Wh|kWh|VA|V|A|dB|Hz|GB|TB|TBW|MB/s|Gbps|Mbps|mAh|cm|mm|m²|m|metros|L|kg|g|ppi|h|min|BTU/h|BTUs|semanas|anos|polegadas)\b)", "\u00a0", html_)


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
    cfg["enderecos_antigos"] = [x.rstrip("/") for x in cfg.get("enderecos_antigos", []) if x.rstrip("/") != cfg["url"]]
    return cfg


def amazon_robo_pausado() -> bool:
    """site.json → "amazon_robo": false pausa tudo que abre a Amazon por robô (busca, conferência de ASIN,
    robô de domingo, diagnóstico), desde 22/12/2026: a política do programa de associados não permite. Para religar: "amazon_robo": true (ou apagar a chave)."""
    return json.loads((RAIZ / "site.json").read_text(encoding="utf-8")).get("amazon_robo", True) is False


AVISO_PAUSA_AMAZON = ("Conferência na Amazon por robô pausada (site.json → amazon_robo=false). "
                      "Ache o ASIN pela busca web; o produto vai marcado \"conferir à mão\" no aviso de aprovação.")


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
        self.linkados: set[str] = set()  # produtos que já têm link no texto
        self.cartao = False  # True: [[produto:ASIN]] vira cartão com botão (guia em que a Resposta rápida não tem os botões)
        self.comparar = ""  # HTML que entra no lugar de [[comparar]]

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
                    self.linkados.add(asin)
                    a = self.link_afiliado(asin, self.enfase(esc(rotulo)), rotulo)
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
        return junta_medida("".join(saida))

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

    def link_afiliado(self, asin: str, conteudo: str, nome: str) -> str:
        nome = nome_curto(self.produtos[asin]) if asin in self.produtos else nome.replace("*", "")
        return (f'<a class="afiliado" href="{esc(link_amazon(asin, self.cfg))}" target="_blank" rel="sponsored nofollow noopener" '
                f'data-loja="Amazon" data-produto="{esc(nome)}">{conteudo}</a>'
                f'<span class="publi" title="Link de afiliado que abre a página do produto na Amazon">publi · Amazon</span>')

    def caixa_produto(self, asin: str) -> str:
        """O botão da loja já está na Resposta rápida: aqui basta o link, e só se o texto ainda não tiver um."""
        p = self.produtos.get(asin)
        if not p:
            raise ValueError(f"[[produto:{asin}]] sem item correspondente em 'produtos'")
        self.asins_usados.add(asin)
        if not self.cartao:
            return "" if asin in self.linkados else f'<p>{self.link_afiliado(asin, esc(p["nome"]), p["nome"])}</p>'
        return (f'<aside class="produto" id="p-{asin}"><div><strong>{esc(p["nome"])}</strong>'
                f'<p>{self.inline(p.get("para_quem", ""))}</p></div>{botao_loja(asin, p["nome"], self.cfg, medida=nome_curto(p))}</aside>')

    def converter(self, md: str) -> str:
        linhas = md.replace("\r\n", "\n").split("\n")
        out: list[str] = []
        i = 0
        perguntas = False  # dentro de "Perguntas rápidas", cada pergunta abre no clique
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
            if s == "[[comparar]]":
                out.append(self.comparar)
                i += 1
                continue
            m = re.match(r"^(#{2,4})\s+(.*)$", s)
            if m:
                nivel = len(m.group(1))
                conteudo = self.inline(m.group(2).strip())
                hid = self.id_para(conteudo)
                perguntas = hid.startswith("perguntas")
                if nivel <= 3:
                    self.toc.append((nivel, hid, html.unescape(re.sub(r"<[^>]+>", "", conteudo))))
                conteudo = re.sub(r"(?<=\s)([aeoéà]) (?=\S)", "\\1\u00a0", conteudo)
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
                cel = self.inline
                th = "".join(f'<th scope="col">{cel(c)}</th>' for c in cab)
                trs = "".join("<tr>" + "".join(f'<th scope="row">{cel(c)}</th>' if n == 0 else f"<td>{cel(c)}</td>"
                                               for n, c in enumerate(r)) + "</tr>" for r in corpo)
                out.append('<div class="tabela" tabindex="0" role="group" aria-label="Tabela">'
                           f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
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
            texto = " ".join(para)
            m = re.fullmatch(r"\*\*(.+?\?)\*\*\s+(.+)", texto) if perguntas else None
            if m:
                out.append(f'<details class="pergunta"><summary>{self.inline(m.group(1))}{icone("abre")}</summary>'
                           f"<p>{self.inline(m.group(2))}</p></details>")
            else:
                out.append(f"<p>{self.inline(texto)}</p>")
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
    meta.setdefault("busca", [])  # palavras que as pessoas digitam e que não aparecem no título
    meta.setdefault("principais", meta["busca"])  # do que o guia trata: na busca, valem mais que o título
    if meta.get("icone") not in ICONES:
        meta["icone"] = CATEGORIAS.get(meta.get("categoria"), {}).get("icone", "tag")
    meta["palavras"] = len(re.findall(r"\w+", re.sub(r"\(amazon:[^)]+\)|\[\[produto:[^\]]+\]\]|\[\[comparar\]\]", "", m.group(2))))
    # [[comparar]] faz o papel de uma tabela do texto: conta as palavras das fichas.
    if "[[comparar]]" in meta["corpo_md"]:
        meta["palavras"] += len(re.findall(r"\w+", " ".join(f"{k} {v}" for x in modelos_comparados(meta) for k, v in x["ficha"].items())))
    meta["leitura"] = max(1, round(meta["palavras"] / 200))
    return meta


def carregar_posts() -> list[dict]:
    posts = [ler_post(p) for p in sorted(POSTS.glob("*.md"))]
    posts.sort(key=lambda p: (p["data"], p["titulo"]), reverse=True)
    for nome, c in CATEGORIAS.items():
        if c.get("rotulo_com_mais") and sum(p.get("categoria") == nome for p in posts) >= 2:
            c["rotulo"] = c["rotulo_com_mais"]
    return posts


def carregar_achados(incluir_expirados: bool = False) -> list[dict]:
    if not ACHADOS.exists():
        return []
    itens = json.loads(ACHADOS.read_text(encoding="utf-8"))
    if not incluir_expirados:
        itens = [a for a in itens if not a.get("expira") or dt.date.fromisoformat(a["expira"]) >= hoje()]
    itens.sort(key=lambda a: (a.get("destaque", False), a["data"]), reverse=True)
    return itens


def do_assunto(p: dict, nome: str) -> bool:
    return nome == p["categoria"] or nome in p.get("tambem_em", [])


def visto_na_loja(p: dict) -> str:
    """Último dia em que todos os produtos do guia foram vistos à venda: o de conferidos.json ou o do campo 'conferido'.
    Vazio depois de 30 dias: data velha de estoque não ajuda ninguém."""
    vistos = json.loads(CONFERIDOS.read_text(encoding="utf-8")) if CONFERIDOS.exists() else {}
    dias = [vistos.get(x["asin"], "") for x in p["produtos"]]
    dia = max(p.get("conferido", ""), min(dias, default=""))
    return dia if dia and (hoje() - dt.date.fromisoformat(dia)).days <= 30 else ""


def carregar_vitrine(posts_por_slug: dict) -> dict | None:
    """Destaque da página inicial em vigor hoje: o primeiro de vitrine.json com data válida e 2+ guias publicados."""
    if not VITRINE.exists():
        return None
    for v in json.loads(VITRINE.read_text(encoding="utf-8")):
        if v.get("de") and dt.date.fromisoformat(v["de"]) > hoje():
            continue
        if v.get("ate") and dt.date.fromisoformat(v["ate"]) < hoje():
            continue
        itens = [(posts_por_slug[i["guia"]], i.get("motivo", ""), i.get("foto", "")) for i in v["guias"] if i["guia"] in posts_por_slug]
        if len(itens) >= 2:
            return {**v, "itens": itens[:3]}
    return None


def links_internos(p: dict) -> set[str]:
    return set(re.findall(r"\]\(\.\./([a-z0-9-]+)/\)", p["corpo_md"]))


def guias_relacionados(p: dict, posts: list[dict], n: int = 3) -> list[dict]:
    """Os mais próximos do assunto: citados no texto, que citam este, mesma categoria, produtos e palavras em comum."""
    daqui, asins, palavras = links_internos(p), {x["asin"] for x in p["produtos"]}, set(p["busca"])

    def nota(x: dict) -> int:
        return (4 * (x["slug"] in daqui) + 3 * (p["slug"] in links_internos(x)) + 2 * (x["categoria"] == p["categoria"])
                + 2 * bool(asins & {y["asin"] for y in x["produtos"]}) + min(2, len(palavras & set(x["busca"]))))
    outros = [x for x in posts if x["slug"] != p["slug"]]
    return sorted(outros, key=nota, reverse=True)[:n]  # empate: mais recente primeiro (ordem de posts)


# --------------------------------------------------------------------------- páginas

class Pagina:
    def __init__(self, cfg: dict, caminho: str, absoluta: bool = False):
        """caminho: relativo à raiz do site, ex.: 'index.html' ou 'p/slug/index.html'.
        absoluta: links com o endereço completo (página de erro, servida em qualquer pasta)."""
        self.cfg = cfg
        self.caminho = caminho
        self.prof = caminho.count("/")
        self.absoluta = absoluta and bool(cfg["url"])

    def r(self, alvo: str) -> str:
        """Link relativo para um caminho a partir da raiz ('' = home)."""
        if self.absoluta:
            return f"{self.cfg['url']}/{alvo}"
        return "../" * self.prof + alvo if (self.prof or alvo) else "./"

    def guia(self, slug: str) -> str:
        return self.r(f"p/{slug}/")

    def categoria(self, nome: str) -> str:
        return self.r(f"categoria/{CATEGORIAS[nome]['slug']}/")

    def url_absoluta(self) -> str:
        if not self.cfg["url"]:
            return ""
        c = self.caminho[:-10] if self.caminho.endswith("index.html") else self.caminho
        return f"{self.cfg['url']}/{c}"

    def nome_medicao(self) -> str:
        """Nome da página nos contadores: igual nos dois endereços e sem nada do que a pessoa digitou."""
        return "/" + (self.caminho[:-10] if self.caminho.endswith("index.html") else self.caminho.removesuffix(".html"))

    def desvio(self) -> str:
        """Com "enderecos_antigos" em site.json, quem abre um endereço antigo vai para a mesma página no novo. O GitHub Pages não
        faz esse desvio no servidor, então é aqui. Se o navegador não obedecer, aparece um aviso com o link."""
        if not self.cfg["enderecos_antigos"] or not self.cfg["url"]:
            return ""
        return ("<script>(function(novo,antigos){var aqui=location.origin+location.pathname;antigos.forEach(function(a){"
                "if((aqui+'/').indexOf(a+'/')!==0)return;"
                "var para=novo+(aqui.slice(a.length)||'/')+location.search+location.hash;"
                "document.documentElement.setAttribute('data-mudou','');location.replace(para);"
                "addEventListener('DOMContentLoaded',function(){var p=document.createElement('p'),l=document.createElement('a');"
                "p.className='mudou';p.textContent='O FaceBuy mudou de endereço. ';l.href=para;l.textContent='Abrir esta página no endereço novo';"
                "p.appendChild(l);document.body.prepend(p)})})})"
                f"({json.dumps(self.cfg['url'])},{json.dumps(self.cfg['enderecos_antigos'])})</script>")

    def cabecalho(self, ativo: str, busca: bool) -> str:
        """Uma linha só: marca, assuntos (abre no clique), três páginas e a busca. No celular, marca, lupa e Menu."""
        atual = ' aria-current="page"'
        paginas = [("comparar/", "Comparar", "comparar"), ("achados/", "Achados", "achados"),
                   ("como-funciona/", "Como escolhemos", "como")]
        links = [f'<a href="{self.r(h)}"{atual if k == ativo else ""}>{t}</a>' for h, t, k in paginas]
        assuntos = "".join(f'<li><a href="{self.categoria(n)}"{atual if n == ativo else ""}>{esc(rotulo_cat(n))}</a></li>'
                           for n in self.cfg.get("assuntos", CATEGORIAS))
        form = f'<div class="busca-topo">{campo_busca(self)}</div>' if busca else ""
        lupa = f'<a class="lupa" href="{self.r("busca/")}" aria-label="Buscar">{icone("busca")}</a>' if busca else ""
        return f"""<header class="topo">
  <div class="topo-in">
    <a class="marca" href="{self.r('')}" aria-label="{esc(self.cfg['nome'])}, página inicial">
      <img src="{self.r('assets/logo.svg')}" alt="" width="30" height="30"><span>FaceBuy</span>
    </a>
    <nav class="nav" aria-label="Principal">
      <details class="menu">
        <summary><span class="so-largo">Assuntos</span><span class="so-estreito">Menu</span>{icone('abre')}</summary>
        <div class="painel">
          <ul>{assuntos}<li><a href="{self.r('guias/')}"{atual if ativo == 'guias' else ''}>Todos os guias</a></li></ul>
          <ul class="so-estreito">{"".join(f"<li>{x}</li>" for x in links)}</ul>
        </div>
      </details>
      <span class="so-largo nav-links">{"".join(links)}</span>
    </nav>
    {form}{lupa}
  </div>
</header>"""

    def render(self, titulo: str, corpo: str, descricao: str = "", ativo: str = "", tipo_og: str = "website",
               titulo_google: str = "", imagem: str = "facebuy", dados: list[dict] | None = None,
               indexar: bool = True, busca: bool = True, meta: str = "") -> str:
        """ativo: item do menu em destaque ('comparar', 'achados', 'como', 'guias' ou o nome da categoria).
        indexar: False põe noindex, e a página fica fora do mapa do site. meta: linhas a mais no <head>.
        busca: False nas páginas que já têm o campo de busca no corpo."""
        cfg = self.cfg
        if titulo == cfg["nome"]:
            titulo_comp = f"{cfg['nome']}: {cfg['slogan']}"
        else:
            base = titulo_google or titulo  # o Google mostra perto de 60 letras: a marca só entra se couber
            cabe = cfg["nome"] not in base and len(base) + len(cfg["nome"]) + 3 <= 60
            titulo_comp = f"{base} · {cfg['nome']}" if cabe else base
        desc = esc(descricao or cfg["descricao"])
        canon = self.url_absoluta() if indexar else ""
        canon_tag = f'<link rel="canonical" href="{esc(canon)}">\n<meta property="og:url" content="{esc(canon)}">' if canon else ""
        robos = "" if indexar else '<meta name="robots" content="noindex,follow">'
        google = (f'<meta name="google-site-verification" content="{esc(cfg["google_verificacao"])}">'
                  if cfg.get("google_verificacao") else "")
        og_img = ""
        if cfg["url"]:
            u = esc(f"{cfg['url']}/assets/og/{imagem}.png")
            og_img = (f'<meta property="og:image" content="{u}">\n<meta property="og:image:width" content="1200">\n'
                      f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{esc(titulo)}">\n'
                      '<meta name="twitter:card" content="summary_large_image">')
        ld = "".join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
                     for d in dados or [])
        telegram = (f'<a href="https://t.me/{esc(cfg["telegram_canal"])}" rel="noopener">Canal no Telegram</a>'
                    if cfg.get("telegram_canal") else "")
        cabeca = "\n".join(x for x in (robos, og_img, canon_tag, google, meta) if x)
        v = versao_estatico()
        contato = f'<a href="{self.r("contato/")}">Avisar um erro</a>' if cfg.get("contato_email") else ""  # o único campo que liga o contato
        # GoatCounter ("goatcounter_codigo") conta todas as visitas, sem cookies. O Google ("analytics_id") só carrega depois do "Aceitar".
        google_id, contador = cfg.get("analytics_id", ""), cfg.get("goatcounter_codigo", "")
        medir_corpo = ((f' data-ga="{esc(google_id)}"' if google_id else "") + (f' data-gc="{esc(contador)}"' if contador else "")
                       + (f' data-pagina="{esc(self.nome_medicao())}"' if google_id or contador else ""))
        medir_js = f'<script src="{self.r("assets/medicao.js")}?v={v}" defer></script>\n' if google_id or contador else ""
        # foto fora do guia dela (início, listas, Achados): o crédito vai no rodapé da própria página, como a licença pede
        credito = texto_credito([f for f in carregar_fotos().values() if f"assets/fotos/{f['arquivo']}" in corpo and f["origem"] not in corpo])
        credito = f'<p class="credito">{credito}</p>' if credito else ""
        medir_rodape = '<button type="button" class="mudar-cookies" hidden>Mudar a escolha dos cookies</button>' if google_id else ""
        return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">{self.desvio()}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo_comp)}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="{tipo_og}">
<meta property="og:title" content="{esc(titulo if titulo != cfg['nome'] else titulo_comp)}">
<meta property="og:description" content="{desc}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{esc(cfg['nome'])}">
{cabeca}
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111319" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{self.r('assets/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{self.r('assets/icone-192.png')}" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{self.r('assets/icone-192.png')}">
<link rel="alternate" type="application/rss+xml" title="{esc(cfg['nome'])}" href="{self.r('feed.xml')}">
<script>document.documentElement.className='js'</script>
<link rel="stylesheet" href="{self.r('assets/site.css')}?v={v}">
{ld}</head>
<body data-raiz="{self.r('')}"{medir_corpo}>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
{self.cabecalho(ativo, busca)}
<main id="conteudo" tabindex="-1">
{corpo}
</main>
<footer class="rodape">
  <div class="rodape-in">
    <nav aria-label="Rodapé">
      <a href="{self.r('sobre/')}">Sobre</a>
      <a href="{self.r('como-funciona/')}">Como escolhemos</a>
      <a href="{self.r('privacidade/')}">Privacidade</a>
      {contato}
      {telegram}
      <a href="{self.r('feed.xml')}">RSS</a>
      {medir_rodape}
    </nav>
    <p><strong>Como participante do Programa de Associados da Amazon, sou remunerado pelas compras qualificadas efetuadas.</strong>
    Links marcados com <span class="publi">publi</span> são de afiliado: o preço para você é o mesmo.</p>
    {credito}
    <p>Preço e estoque mudam a toda hora. Confira na página da loja antes de comprar. © {hoje().year} {esc(cfg['nome'])}</p>
  </div>
</footer>
{medir_js}<script src="{self.r('assets/site.js')}?v={v}" defer></script>
</body>
</html>
"""


def versao_estatico() -> str:
    """Muda quando o CSS ou o JS mudam, para o navegador do visitante não usar a versão antiga guardada."""
    h = hashlib.sha256()
    for nome in ("site.css", "site.js", "medicao.js"):
        h.update((ESTATICO / nome).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:8]


def imagem_post(p: dict) -> str:
    """Imagem que aparece ao compartilhar: a do guia, se existir em estatico/og/; senão, a da categoria."""
    return p["slug"] if (ESTATICO / "og" / f"{p['slug']}.png").exists() else CATEGORIAS[p["categoria"]]["slug"]


def data_curta(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MESES[d.month - 1][:3]} {d.year}"


# ---- peças que se repetem

CAMPOS_FOTO = ("arquivo", "largura", "altura", "alt", "nome", "autor", "licenca", "licenca_url", "origem", "mudancas")


def carregar_fotos() -> dict[str, dict]:
    """As fotos que podem ir ao ar. Sem arquivo, autor ou licença a foto fica de fora, e o produto mostra o desenho."""
    if not FOTOS.exists():
        return {}
    return {asin: f for asin, f in json.loads(FOTOS.read_text(encoding="utf-8")).items()
            if all(f.get(c) for c in CAMPOS_FOTO) and (ESTATICO / "fotos" / f["arquivo"]).exists()}


def quadro_foto(pg: Pagina, asin: str, nome_icone: str, fotos: dict, logo: bool = False) -> str:
    """A foto do modelo ou, sem foto permitida, o desenho do assunto no mesmo quadro. 'logo' carrega sem esperar a rolagem."""
    f = fotos.get(asin)
    if not f:
        return f'<span class="quadro">{icone(nome_icone)}</span>'
    espera = "" if logo else ' loading="lazy"'
    return (f'<span class="quadro com-foto"><img src="{pg.r("assets/fotos/" + f["arquivo"])}" width="{f["largura"]}" height="{f["altura"]}" '
            f'alt="{esc(f["alt"])}"{espera} decoding="async"></span>')


def credito_fotos(p: dict) -> str:
    """Autor, licença e o que mudou em cada foto do guia, como a licença pede."""
    fotos = carregar_fotos()
    usadas = [fotos[x["asin"]] for x in p["produtos"] + p.get("comparar_tambem", []) if x["asin"] in fotos]
    return texto_credito(usadas)


def texto_credito(usadas: list[dict]) -> str:
    if not usadas:
        return ""
    cada = "; ".join(f'<a href="{esc(f["origem"])}" rel="noopener">{esc(f["nome"])}</a>, de {esc(f["autor"])} '
                     f'(<a href="{esc(f["licenca_url"])}" rel="license noopener">{esc(f["licenca"])}</a>), {esc(f["mudancas"])}' for f in usadas)
    return f'{"Fotos" if len(usadas) > 1 else "Foto"}: {cada}. A versão recortada segue a mesma licença.'


def campo_busca(pg: Pagina, grande: bool = False) -> str:
    botao = '<button class="btn" type="submit">Buscar</button>' if grande else ""
    return (f'<form class="busca{" busca-grande" if grande else ""}" action="{pg.r("busca/")}" method="get" role="search">'
            f'{icone("busca")}<input type="search" name="q" placeholder="{"Ex.: roteador, Kindle" if grande else "Buscar"}" '
            f'aria-label="Buscar um guia" autocomplete="off" enterkeyhint="search">{botao}</form>')


def desenho(nome_icone: str, classe: str = "") -> str:
    return f'<span class="desenho{" " + classe if classe else ""}">{icone(nome_icone)}</span>'


def botao_oferta(url: str, loja: str, nome: str, texto: str, classe: str = "", medida: str = "") -> str:
    """Botão para a página do produto numa loja. O selo 'publi' vai sempre junto (CONAR e contrato da Amazon).
    medida: o nome curto do produto, para o clique ter o mesmo nome na medição em qualquer parte do site."""
    return (f'<span class="loja"><a class="btn{" " + classe if classe else ""}" href="{esc(url)}" target="_blank" '
            f'rel="sponsored nofollow noopener" aria-label="{esc(texto)}: {esc(nome)}" data-loja="{esc(loja)}" data-produto="{esc(medida or nome)}">'
            f'{esc(texto)} {icone("externo")}</a><span class="publi">publi</span></span>')


def botao_loja(asin: str, nome: str, cfg: dict, texto: str = "Ver preço na Amazon", classe: str = "", medida: str = "") -> str:
    return botao_oferta(link_amazon(asin, cfg), "Amazon", nome, texto, classe, medida)


def botao_mercado_livre(a: dict, medida: str) -> str:
    """Link comum, sem comissão (por isso sem 'publi') e sem preço. Só na página Achados, onde cada cartão fala de um produto só."""
    if not a.get("mercado_livre"):
        return ""
    return (f'<span class="loja"><a class="btn btn-linha" href="{esc(a["mercado_livre"])}" target="_blank" rel="nofollow noopener" '
            f'aria-label="Ver no Mercado Livre: {esc(a["titulo"])}" data-loja="Mercado Livre" data-produto="{esc(medida)}">'
            f'Ver no Mercado Livre {icone("externo")}</a></span>')


def item_guia(pg: Pagina, p: dict, motivo: str = "", nivel: int = 3) -> str:
    """Um guia numa lista: foto do campo 'foto' (ou desenho), título e uma frase. A linha inteira leva ao guia."""
    d, fotos = p.get("atualizado") or p["data"], carregar_fotos()
    return f"""<li class="item" data-cat="{CATEGORIAS[p['categoria']]['slug']}">
  {quadro_foto(pg, p["foto"], p["icone"], fotos) if p.get("foto") in fotos else desenho(p['icone'])}
  <div>
    <h{nivel}><a class="item-link" href="{pg.guia(p['slug'])}">{esc_titulo(p['titulo'])}</a></h{nivel}>
    <p>{esc(motivo or p['resumo'])}</p>
    <p class="item-info">{p['leitura']} min de leitura · <time datetime="{d}">{data_curta(d)}</time></p>
  </div>
</li>"""


def ancora_achado(a: dict) -> str:
    return f"achado-{a['id']}"


def item_achado(pg: Pagina, a: dict, posts_por_slug: dict, cfg: dict, outras_lojas: bool = False) -> str:
    """outras_lojas: True só na página Achados."""
    cupom = ""
    if a.get("cupom"):
        regra = f'<small>{esc(a["cupom_regra"])}</small>' if a.get("cupom_regra") else ""
        cupom = (f'<p class="cupom">Cupom <code>{esc(a["cupom"])}</code> '
                 f'<button type="button" class="copiar" data-copiar="{esc(a["cupom"])}">Copiar cupom</button>{regra}</p>')
    g = posts_por_slug.get(a.get("guia", ""))
    medida = next((nome_curto(x) for x in (g["produtos"] if g else []) if x["asin"] == a["asin"]), a["titulo"])
    guia = f'<a class="ler-guia" href="{pg.guia(g["slug"])}" data-produto="{esc(medida)}">Ler o guia</a>' if g else ""
    # data-ate: no dia seguinte ao fim, o site.js tira a promoção da tela mesmo que o site ainda não tenha sido gerado de novo
    validade = f'<p class="validade">Vale até {data_br(a["expira"])}</p>' if a.get("expira") else ""
    prazo = f' data-ate="{a["expira"]}"' if a.get("expira") else ""
    fotos = carregar_fotos()
    ic = a.get("icone") if a.get("icone") in ICONES else (g["icone"] if g else CATEGORIAS[a["categoria"]]["icone"])
    ancora = f' id="{ancora_achado(a)}"' if outras_lojas else ""
    return f"""<li class="item item-achado"{ancora} data-cat="{CATEGORIAS[a['categoria']]['slug']}"{prazo}>
  {quadro_foto(pg, a["asin"], ic, fotos) if a["asin"] in fotos else desenho(ic)}
  <div>
    <h3>{esc_titulo(a['titulo'])}</h3>
    <p>{esc(a['comentario'])}</p>
    {validade}{cupom}
    <div class="item-pe">{botao_loja(a['asin'], a['titulo'], cfg, classe="btn-linha", medida=medida)}{botao_mercado_livre(a, medida) if outras_lojas else ""}{guia}</div>
  </div>
</li>"""


def convite_avisos(cfg: dict, avisar_de: str = "") -> str:
    """O botão do robô de avisos (pasta robo/). Só existe com "robo_telegram" em site.json, que o `ligar-robo` preenche.
    avisar_de: o que o guia tem a oferecer; sem ele, a pessoa escolhe os assuntos na conversa. O limite de 2 está em robo/src/regras.js."""
    if not cfg.get("robo_telegram"):
        return ""
    if avisar_de:
        texto = f"<strong>Ainda não vai comprar?</strong> A gente avisa no Telegram quando sair achado ou guia novo de {esc(avisar_de)}."
        botao, comeco = "Avisar no meu Telegram", f"?start={slugify(avisar_de)}"
    else:
        texto = "<strong>Quer saber quando sair novidade?</strong> Escolha os assuntos, e a gente avisa no Telegram."
        botao, comeco = "Escolher assuntos no Telegram", ""
    return (f'<aside class="avisar"><p>{texto} No máximo 2 por semana, sem pedir telefone nem e-mail.</p>'
            f'<a class="btn btn-linha" href="https://t.me/{esc(cfg["robo_telegram"])}{comeco}" rel="noopener">{botao}</a></aside>')


def assuntos_com_guia(posts: list[dict]) -> list[str]:
    return [n for n in CATEGORIAS if any(p["categoria"] == n for p in posts)]


def lista_assuntos(pg: Pagina, posts: list[dict], fora: str = "") -> str:
    """Os assuntos que já têm guia. 'Todos os guias' completa a última fileira quando a conta é ímpar; sozinho numa fileira, não entra
    (ele também está no menu)."""
    itens = [(rotulo_cat(n), pg.categoria(n), c["icone"]) for n, c in CATEGORIAS.items()
             if n != fora and n in assuntos_com_guia(posts)]
    if len(itens) % 2:
        itens.append(("Todos os guias", pg.r("guias/"), "livro"))
    return '<ul class="assuntos">' + "".join(
        f'<li><a href="{h}">{icone(ic)}<span>{esc(t)}</span></a></li>' for t, h, ic in itens) + "</ul>"


def abre_pagina(titulo: str, intro: str = "", extra: str = "") -> str:
    p = f"<p>{intro}</p>" if intro else ""
    return f'<header class="abre"><h1>{esc(titulo)}</h1>{p}{extra}</header>'


def por_assunto(itens: list[dict]) -> list[tuple[str, list[dict]]]:
    grupos = [(n, [x for x in itens if x["categoria"] == n]) for n in CATEGORIAS]
    return [(n, g) for n, g in grupos if g]


def atalhos_assunto(grupos: list[tuple[str, list[dict]]]) -> str:
    """Pular direto para um assunto da própria página."""
    if len(grupos) < 2:
        return ""
    return ('<nav class="atalhos" aria-label="Ir para o assunto">'
            + "".join(f'<a href="#{CATEGORIAS[n]["slug"]}">{esc(rotulo_cat(n))}</a>' for n, _ in grupos) + "</nav>")


# ---- comparação lado a lado

def modelos_comparados(p: dict) -> list[dict]:
    """Produtos do guia que têm 'ficha', mais os de 'comparar_tambem'. Vazio se não der para comparar dois."""
    m = [x for x in p["produtos"] if x.get("ficha")] + [x for x in p.get("comparar_tambem", []) if x.get("ficha")]
    return m if len(m) >= 2 else []


def nome_curto(x: dict) -> str:
    return x.get("nome_curto") or x["nome"]


def quadro_comparar(pg: Pagina, p: dict, cfg: dict, titulo: bool = True) -> str:
    """Um modelo por coluna: em cima o que muda, embaixo o que é igual. Com JavaScript, o celular mostra dois por vez (e o
    computador, quatro), a pessoa troca os modelos no alto da coluna, a separação é refeita e as linhas iguais ficam
    recolhidas; sem ele, a tabela inteira rola de lado e tudo fica aberto."""
    modelos = modelos_comparados(p)
    if not modelos:
        return ""
    linhas: list[str] = []
    for m in modelos:
        linhas += [k for k in m["ficha"] if k not in linhas]
    n = len(modelos)
    opcoes = [f'<option value="{i}">{esc(nome_curto(m))}</option>' for i, m in enumerate(modelos)]

    def coluna(i: int, m: dict) -> str:
        escolha = ""
        if n > 2 and i < 4:
            marcadas = "".join(o.replace("<option", "<option selected") if j == i else o for j, o in enumerate(opcoes))
            escolha = f'<select aria-label="Modelo da coluna {i + 1}">{marcadas}</select>'
        return f'<th scope="col" role="columnheader" data-c="{i}">{escolha}<span class="comp-nome">{esc(nome_curto(m))}</span></th>'

    def fileira(nome: str, celulas: list[str], classe: str = "", extra: str = "") -> str:
        c = f' class="{classe}"' if classe else ""
        return (f'<tr role="row"{c}{extra}><th scope="row" role="rowheader">{esc(nome)}</th>'
                + "".join(f'<td role="cell" data-c="{i}">{x}</td>' for i, x in enumerate(celulas)) + "</tr>")
    cab = "".join(coluna(i, m) for i, m in enumerate(modelos))
    fotos, topo = carregar_fotos(), ""
    if any(m["asin"] in fotos for m in modelos):
        topo = fileira("Foto", [quadro_foto(pg, m["asin"], m.get("icone") or p["icone"], fotos) for m in modelos], "comp-foto")
    if all(m.get("perfil") for m in modelos) and "Para quem" not in linhas:  # a mesma frase da Resposta rápida
        topo += fileira("Para quem", [esc(m["perfil"]) for m in modelos], "comp-perfil")
    difs, iguais = "", ""
    n_iguais = 0
    for ordem, k in enumerate(linhas):
        valores = [junta_medida(esc(m["ficha"].get(k, "Confira na loja"))) for m in modelos]
        linha = fileira(k, valores, "comp-linha", f' data-o="{ordem}"')
        if len(set(valores)) == 1:
            iguais, n_iguais = iguais + linha, n_iguais + 1
        else:
            difs += linha
    esconde = "" if n_iguais else " hidden"
    abre = (f'<tr role="row" class="comp-abre"{esconde}><th scope="rowgroup" role="rowheader">'
            f'<span>Igual em {"nos dois" if n == 2 else "todos"} ({n_iguais})</span></th></tr>').replace("Igual em nos", "Igual nos")
    # Mais de uma loja por produto ("lojas": [{"nome", "url"}]): a Amazon fica numa linha à parte, sem dizer quem é mais barata.
    lojas = ""
    if any(m.get("lojas") for m in modelos):
        lojas = fileira("Lojas", ["".join(botao_oferta(x["url"], x["nome"], nome_curto(m), f"Ver na {x['nome']}", "btn-linha")
                                          for x in m.get("lojas", [])) or "Ainda sem outra loja" for m in modelos], "comp-loja")
    lojas += fileira("Ver também na Amazon" if lojas else "Preço",
                     [botao_loja(m["asin"], nome_curto(m), cfg, "Ver na Amazon", "btn-linha") for m in modelos], "comp-loja")
    h2 = "<h2>Compare lado a lado</h2>" if titulo else ""
    dica = f'<p class="comp-dica">São {n} modelos. Toque no nome para trocar.</p>' if n > 2 else ""
    classe = "comparar" + (" mais-de-2" if n > 2 else "") + (" mais-de-4" if n > 4 else "")
    return f"""<section class="{classe}" style="--n:{n}" id="comparar" aria-label="Comparação lado a lado">{h2}{dica}
<div class="comp-rolagem" tabindex="0" role="group" aria-label="Tabela de comparação">
<table role="table"><thead role="rowgroup"><tr role="row"><td role="cell"></td>{cab}</tr></thead>
<tbody role="rowgroup" class="comp-difs">{topo}{difs}</tbody>
<tbody role="rowgroup" class="comp-iguais">{abre}{iguais}</tbody>
<tbody role="rowgroup">{lojas}</tbody></table>
</div></section>"""


# ---- páginas

def pagina_inicial(cfg, posts, achados, posts_por_slug) -> tuple[str, str]:
    pg = Pagina(cfg, "index.html")
    procurados = "".join(f'<a href="{pg.guia(p["slug"])}">{esc(p["curto"])}</a>' for p in [p for p in posts if p.get("curto")][:6])
    vit = carregar_vitrine(posts_por_slug)
    vit_html, na_vitrine = "", set()
    if vit:
        na_vitrine = {p["slug"] for p, _, _ in vit["itens"]}
        fotos = carregar_fotos()
        cartoes = "".join(  # "foto" (ASIN) no item da vitrine troca o desenho pela foto, se ela existir em fotos.json
            f'<li class="cartao">{quadro_foto(pg, foto or p.get("foto"), p["icone"], fotos) if (foto or p.get("foto")) in fotos else desenho(p["icone"], "desenho-g")}'
            f'<h3><a class="item-link" href="{pg.guia(p["slug"])}">{esc_titulo(p["titulo"])}</a></h3><p>{esc(motivo or p["resumo"])}</p></li>'
            for p, motivo, foto in vit["itens"])
        vit_html = f"""<section class="bloco">
  <h2>{esc(vit['titulo'])}</h2>
  <ul class="cartoes">{cartoes}</ul>
</section>"""
    # Promoção é achado com data para acabar ("expira"). Sem nenhuma em vigor, o bloco não aparece.
    promocoes = sorted((a for a in achados if a.get("expira")), key=lambda a: a["expira"])[:3]
    promo_html = ""
    if promocoes:
        promo_html = f"""<section class="bloco promocoes">
  <h2>Promoções com data para acabar</h2>
  <ul class="itens">{"".join(item_achado(pg, a, posts_por_slug, cfg) for a in promocoes)}</ul>
  <a class="mais" href="{pg.r('achados/')}">Ver todos os achados</a>
</section>"""
    recentes = [p for p in posts if p["slug"] not in na_vitrine][:4]
    comparados = [p for p in posts if modelos_comparados(p)][:4]
    comparar = ""
    if comparados:
        comparar = f"""<section class="bloco">
  <h2>Em dúvida entre dois modelos?</h2>
  <p class="bloco-texto">Um ao lado do outro, com o que muda em cima e o que é igual embaixo.</p>
  <ul class="pares">{"".join(f'<li><a href="{pg.guia(p["slug"])}#comparar">{esc(titulo_comparacao(p))}{icone("seta")}</a></li>' for p in comparados)}</ul>
  <a class="mais" href="{pg.r('comparar/')}">Ver todas as comparações</a>
</section>"""
    corpo = f"""<div class="entrada">
  <h1>Saiba o que comprar antes de gastar</h1>
  <p>Guias com as fontes à vista: o que olhar, o que evitar e qual modelo combina com você.</p>
  {campo_busca(pg, grande=True)}
  <p class="procurados"><span>Comece por:</span> {procurados}</p>
</div>
<div class="largura">
<section class="bloco" aria-label="Assuntos">
  {lista_assuntos(pg, posts)}
</section>
{promo_html}
{vit_html}
<section class="bloco">
  <h2>Guias novos</h2>
  <ul class="itens itens-2">{"".join(item_guia(pg, p) for p in recentes)}</ul>
  <a class="mais" href="{pg.r('guias/')}">Ver todos os guias</a>
</section>
{comparar}
<section class="bloco confianca">
  <h2>De onde vem o que está escrito aqui</h2>
  <ul>
    <li><strong>Fontes abertas.</strong> No fim de cada guia estão os links do fabricante, do órgão oficial ou do site que mediu.</li>
    <li><strong>Marca nenhuma paga para aparecer.</strong> Se você compra pelo link marcado com <span class="publi">publi</span>, a loja paga uma comissão ao site. O seu preço não muda.</li>
    <li><strong>Ninguém aqui testou os aparelhos.</strong> A gente compara as fichas e diz para quem serve cada um. Por isso não há nota nem estrela.</li>
  </ul>
  <a class="mais" href="{pg.r('como-funciona/')}">Ver como escolhemos</a>
</section>
</div>"""
    dados = []
    if cfg["url"]:
        raiz = cfg["url"] + "/"
        dados = [{"@context": "https://schema.org", "@type": "WebSite", "name": cfg["nome"], "url": raiz,
                  "inLanguage": "pt-BR", "description": cfg["descricao"],
                  "publisher": {"@type": "Organization", "name": cfg["nome"], "url": raiz,
                                "logo": f"{raiz}assets/icone-192.png"}}]
    return pg.caminho, pg.render(cfg["nome"], corpo, dados=dados, busca=False)


def titulo_comparacao(p: dict) -> str:
    return p.get("comparar") or p.get("curto") or p["titulo"]


def pagina_guias(cfg, posts) -> tuple[str, str]:
    pg = Pagina(cfg, "guias/index.html")
    grupos = por_assunto(posts)
    blocos = "".join(f'<section class="bloco" id="{CATEGORIAS[n]["slug"]}"><h2><a href="{pg.categoria(n)}">{esc(rotulo_cat(n))}</a></h2>'
                     f'<ul class="itens">{"".join(item_guia(pg, p) for p in g)}</ul></section>' for n, g in grupos)
    corpo = f"""<div class="largura estreita">
{abre_pagina("Guias de compra", "Escolha o assunto. Cada guia começa pela resposta e depois explica o porquê.", atalhos_assunto(grupos))}
{blocos}
</div>"""
    return pg.caminho, pg.render("Guias de compra", corpo, ativo="guias", titulo_google="Guias de compra: o que olhar antes de comprar",
                                 descricao="Kindle, Alexa, ar-condicionado, SSD, nobreak, Wi-Fi, soundbar e outros: a resposta primeiro, a "
                                           "explicação depois, com as fontes no fim.")


def pagina_achados(cfg, achados, posts_por_slug) -> tuple[str, str]:
    pg = Pagina(cfg, "achados/index.html")
    com_prazo = sorted((a for a in achados if a.get("expira")), key=lambda a: a["expira"])
    promo = (f'<section class="bloco promocoes"><h2>Promoções com data para acabar</h2><ul class="itens">'
             f'{"".join(item_achado(pg, a, posts_por_slug, cfg, True) for a in com_prazo)}</ul></section>' if com_prazo else "")
    fotos = carregar_fotos()
    grupos = por_assunto(sorted((a for a in achados if not a.get("expira")), key=lambda a: a["asin"] not in fotos))
    grupos.sort(key=lambda g: g[1][0]["asin"] not in fotos)  # quem tem foto vem primeiro, no assunto e na página
    blocos = "".join(f'<section class="bloco" id="{CATEGORIAS[n]["slug"]}"><h2>{esc(rotulo_cat(n))}</h2>'
                     f'<ul class="itens">{"".join(item_achado(pg, a, posts_por_slug, cfg, True) for a in g)}</ul></section>' for n, g in grupos)
    corpo = f"""<div class="largura estreita">
{abre_pagina("Achados", "O que saiu dos guias e por que vale a pena. O preço de agora e o frete aparecem na página da loja.",
             atalhos_assunto(grupos))}{convite_avisos(cfg)}
{promo}{blocos or '<p class="vazio">Nenhum achado no momento.</p>'}
</div>"""
    return pg.caminho, pg.render("Achados", corpo, ativo="achados", titulo_google="Achados: o que vale a pena e por quê",
                                 descricao="Os produtos que saíram dos guias do FaceBuy, com o motivo de cada um e para quem ele serve.")


def pagina_comparar(cfg, posts) -> tuple[str, str]:
    """Lista das comparações. Cada uma mora no próprio guia, para não existir a mesma informação em dois lugares."""
    pg = Pagina(cfg, "comparar/index.html")
    itens = "".join(
        f'<li class="item">{desenho(p["icone"])}<div><h2><a class="item-link" href="{pg.guia(p["slug"])}#comparar">{esc(titulo_comparacao(p))}</a></h2>'
        f'<p>{", ".join(f"<span class=junto>{esc(nome_curto(m))}</span>" for m in modelos_comparados(p))}</p></div></li>'
        for _, g in por_assunto(posts) for p in g if modelos_comparados(p))
    corpo = f"""<div class="largura estreita">
{abre_pagina("Comparar", "Escolha o assunto e ponha dois modelos lado a lado. O que muda entre eles aparece primeiro.")}
{f'<ul class="itens">{itens}</ul>' if itens else '<p class="vazio">Ainda não há comparação pronta.</p>'}
</div>"""
    return pg.caminho, pg.render("Comparar", corpo, ativo="comparar", titulo_google="Comparar modelos lado a lado",
                                 descricao="Dois modelos lado a lado, com a diferença em cima: Kindle, Alexa, soundbar, SSD, nobreak, roteador "
                                           "e controle.")


def pagina_categoria(cfg, nome, posts, achados, posts_por_slug) -> tuple[str, str]:
    c = CATEGORIAS[nome]
    pg = Pagina(cfg, f"categoria/{c['slug']}/index.html")
    rot = rotulo_cat(nome)
    ps = sorted((p for p in posts if do_assunto(p, nome)), key=lambda p: p["categoria"] != nome)
    ac = [a for a in achados if a["categoria"] == nome or do_assunto(posts_por_slug.get(a.get("guia"), {"categoria": ""}), nome)]
    comps = [p for p in ps if modelos_comparados(p)]
    comparar = ""
    if comps:
        comparar = ('<nav class="atalhos" aria-label="Comparar lado a lado"><span>Comparar:</span>'
                    + "".join(f'<a href="{pg.guia(p["slug"])}#comparar">{esc(titulo_comparacao(p))}</a>' for p in comps) + "</nav>")
    guias = (f'<ul class="itens">{"".join(item_guia(pg, p, nivel=2) for p in ps)}</ul>' if ps
             else '<p class="vazio">Ainda não há guia neste assunto.</p>')
    ach = (f'<section class="bloco"><h2>Achados</h2><ul class="itens">'
           f'{"".join(item_achado(pg, a, posts_por_slug, cfg) for a in ac)}</ul></section>' if ac else "")
    corpo = f"""<div class="largura estreita">
{abre_pagina(rot, esc(c["intro"]), comparar)}
{guias}
{ach}
<section class="bloco"><h2>Outros assuntos</h2>{lista_assuntos(pg, posts, fora=nome)}</section>
</div>"""
    return pg.caminho, pg.render(rot, corpo, descricao=c["intro"], titulo_google=f"{rot}: guias e achados",
                                 imagem=c["slug"], ativo=nome, indexar=len(ps) + len(ac) > 1)  # assunto com um item só repete o guia


def quadro_resposta(pg: Pagina, p: dict, cfg: dict, duvida: str = "") -> str:
    """O começo do guia: a resposta em texto (campo 'resposta') ou os indicados, cada um com o uso, o motivo e o botão.
    duvida: a frase do campo 'na_duvida', que diz qual levar quando nenhum perfil se encaixa."""
    aviso = ('<p class="nota"><span class="publi">publi</span> quer dizer link de afiliado: se você comprar por ele, o FaceBuy pode '
             'receber uma comissão. O preço é o mesmo, e a indicação também.</p>')
    tem_link = bool(p["produtos"]) or "(amazon:" in p["corpo_md"]
    if p.get("resposta"):
        return (f'<section class="resposta" id="resposta"><h2>Resposta rápida</h2><p class="resposta-texto">{esc(p["resposta"])}</p>'
                f'{aviso if tem_link else ""}</section>')
    if not p["produtos"]:
        return aviso if tem_link else ""
    itens, fotos = [], carregar_fotos()
    com_foto = any(x["asin"] in fotos for x in p["produtos"])  # guia sem nenhuma foto fica só com o texto
    classe = "" if not com_foto else " class=\"com-quadro\""
    for n, x in enumerate(p["produtos"]):
        quadro = quadro_foto(pg, x["asin"], x.get("icone") or p["icone"], fotos, logo=n == 0) if com_foto else ""
        perfil = f'<p class="perfil">{esc(x["perfil"])}</p>' if x.get("perfil") else ""
        itens.append(f'<li{classe}>{quadro}<div>{perfil}<h3>{junta_medida(esc_titulo(x["nome"]))}</h3><p>{junta_medida(esc(x.get("porque") or x.get("para_quem", "")))}</p></div>'
                     f'{botao_loja(x["asin"], x["nome"], cfg, medida=nome_curto(x))}</li>')
    frase = f'<p class="na-duvida">{duvida}</p>' if duvida else ""
    return f'<section class="resposta" id="resposta"><h2>Resposta rápida</h2>{frase}<ul>{"".join(itens)}</ul>{aviso}</section>'


def como_foi_feito(pg: Pagina, p: dict) -> str:
    """No fim do guia: quando foi escrito, com que fontes, quando os produtos foram vistos e o que não foi feito."""
    n = len(re.findall(r"^- \[.+\]\(https?://", p["corpo_md"].split("## Fontes")[-1], re.M)) if "## Fontes" in p["corpo_md"] else 0
    fontes = f', com <a href="#fontes">{n} fontes</a> que você pode abrir' if n > 1 else ""
    itens = [f"Escrito em {data_br(p['data'])}{fontes}."]
    if p.get("atualizado") and p["atualizado"] != p["data"]:
        itens.append(f"Atualizado em {data_br(p['atualizado'])}.")
    if p["produtos"]:
        if p.get("fontes_conferidas"):
            itens.append(f"Dados de cada modelo conferidos nas fontes acima em {data_br(p['fontes_conferidas'])}.")
        if visto_na_loja(p):
            itens.append(f"Produtos vistos à venda na loja em {data_br(visto_na_loja(p))}.")
        itens.append("Comparamos as informações das fontes acima. Não testamos os aparelhos.")
        itens.append("Nenhuma marca pagou para aparecer. Os botões da loja são links de afiliado.")
    elif p.get("fontes_conferidas"):
        itens.append(f"Informações conferidas nas fontes em {data_br(p['fontes_conferidas'])}.")
    if p.get("conferencia_pendente") and not p.get("fontes_conferidas"):
        itens.append(esc(p["conferencia_pendente"]))
    if credito_fotos(p):
        itens.append(credito_fotos(p))
    erro = f'<a class="mais" href="{pg.r("contato/")}">Avisar um erro</a>' if pg.cfg.get("contato_email") else ""
    return (f'<section class="feito" id="como-foi-feito"><h2>Como este guia foi feito</h2><ul>{"".join(f"<li>{x}</li>" for x in itens)}</ul>'
            f'<a class="mais" href="{pg.r("como-funciona/")}">Ver como escolhemos</a>{erro}</section>')


def fraca(p: dict) -> bool:
    """Página de guia ou de produto com pouco texto nosso: continua no site, mas fica fora do Google e do mapa do site."""
    return p["palavras"] < MINIMO_GOOGLE


def pagina_post(cfg, p, posts) -> tuple[str, str, set]:
    pg = Pagina(cfg, f"p/{p['slug']}/index.html")
    md = Markdown(cfg, {x["asin"]: x for x in p["produtos"]})
    md.cartao = bool(p.get("resposta"))
    no_texto = "[[comparar]]" in p["corpo_md"]  # sem o marcador, a comparação vem logo depois da resposta
    md.comparar = quadro_comparar(pg, p, cfg, titulo=False)
    corpo_html = md.converter(p["corpo_md"])
    resposta = quadro_resposta(pg, p, cfg, md.inline(p.get("na_duvida", "")))
    comparar = "" if no_texto else quadro_comparar(pg, p, cfg)
    itens = ([("resposta", "Resposta rápida")] if 'id="resposta"' in resposta else [])
    itens += [("comparar", "Compare lado a lado")] if comparar else []
    itens += [(h, t) for n, h, t in md.toc if n == 2]
    indice = ""
    if len(itens) >= 3:
        indice = ('<details class="indice"><summary>Neste guia' + icone("abre") + '</summary><ol>'
                  + "".join(f'<li><a href="#{h}">{esc(t)}</a></li>' for h, t in itens) + "</ol></details>")
    atual = p.get("atualizado") or p["data"]
    rotulo_data = "Atualizado em " if p.get("atualizado") and p["atualizado"] != p["data"] else ""
    avisar = convite_avisos(cfg, p["avisar_de"]) if p.get("avisar_de") else ""
    canal = ""
    if cfg.get("telegram_canal") and not avisar:  # um convite para o Telegram por página basta
        canal = (f'<p class="convite">Guia novo sai toda segunda e quinta. <a href="https://t.me/{esc(cfg["telegram_canal"])}" rel="noopener">'
                 'Receber no Telegram</a></p>')
    dados = []
    if cfg["url"]:
        raiz = cfg["url"] + "/"
        cat = CATEGORIAS[p["categoria"]]
        org = {"@type": "Organization", "name": cfg["nome"], "url": raiz, "logo": f"{raiz}assets/icone-192.png"}
        dados = [
            {"@context": "https://schema.org", "@type": "Article", "headline": p["titulo"], "description": p["resumo"],
             "image": f"{raiz}assets/og/{imagem_post(p)}.png", "datePublished": p["data"], "dateModified": atual,
             "inLanguage": "pt-BR", "author": org, "publisher": org, "mainEntityOfPage": pg.url_absoluta()},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": raiz},
                {"@type": "ListItem", "position": 2, "name": rotulo_cat(p["categoria"]), "item": f"{raiz}categoria/{cat['slug']}/"},
                {"@type": "ListItem", "position": 3, "name": p["titulo"], "item": pg.url_absoluta()}]}]
    corpo = f"""<article class="guia">
<header class="guia-abre">
  <p class="trilha"><a href="{pg.categoria(p['categoria'])}">{esc(rotulo_cat(p['categoria']))}</a></p>
  <h1>{esc_titulo(p['titulo'])}</h1>
  <p class="lead">{esc(p['resumo'])}</p>
  <p class="item-info"><span>{rotulo_data}<time datetime="{atual}">{data_br(atual)}</time></span> <span>{p['leitura']} min de leitura</span> <span>Responsável: <a href="{pg.r('sobre/')}">{esc(cfg['responsavel'])}</a></span> <a href="#como-foi-feito">Como foi feito</a></p>
</header>
<div class="guia-corpo">
{resposta}{avisar}
{indice}
{comparar}
<div class="texto">
{corpo_html}
</div>
{como_foi_feito(pg, p)}
</div>
</article>
<section class="largura estreita relacionados">
  <h2>Leia também</h2>
  <ul class="itens">{"".join(item_guia(pg, x) for x in guias_relacionados(p, posts))}</ul>
  {canal}
</section>"""
    return pg.caminho, pg.render(p["titulo"], corpo, descricao=p.get("descricao_google") or p["resumo"], tipo_og="article",
                                 titulo_google=p.get("titulo_google", ""), imagem=imagem_post(p), dados=dados,
                                 ativo=p["categoria"], indexar=not fraca(p)), md.asins_usados


def pagina_texto(cfg, caminho, titulo, html_corpo, descricao="", ativo="", indexar=True) -> tuple[str, str]:
    pg = Pagina(cfg, caminho)
    corpo = f"""<article class="largura leitura">
{abre_pagina(titulo)}
<div class="texto">{html_corpo.replace('{{raiz}}', pg.r(''))}</div>
</article>"""
    return caminho, pg.render(titulo, corpo, descricao=descricao, ativo=ativo, indexar=indexar)


def paginas_institucionais(cfg) -> list[tuple[str, str]]:
    email = cfg.get("contato_email") or ""
    telegram = ""
    if cfg.get("telegram_canal"):
        telegram = (f'<p>Guia novo e correção importante também saem no canal do Telegram: '
                    f'<a href="https://t.me/{esc(cfg["telegram_canal"])}" rel="noopener">@{esc(cfg["telegram_canal"])}</a>.</p>')
    # "contato_email", em site.json, liga tudo de uma vez: esta página, o "Avisar um erro" do rodapé e dos guias e a frase da Privacidade.
    contato = (f'<p>Achou um dado errado, um link quebrado ou um produto que saiu de linha? Escreva para <a href="mailto:{esc(email)}">{esc(email)}</a>.</p>'
               '<p>Diga em que guia está e, se puder, mande o link de onde está o dado certo. A gente confere na fonte, corrige e muda a data no fim do guia.</p>'
               '<p>Também vale pedir um guia.</p>') + telegram
    sobre = f"""
<p class="lead">O {esc(cfg['nome'])} é um site de guias de compra. Cada guia diz o que olhar antes de gastar e termina em poucos modelos, com a situação em que cada um faz sentido.</p>
<p>Responsável: {esc(cfg['responsavel'])}, que trabalha com tecnologia da informação.</p>
<h2>O que tem aqui</h2>
<p>Os <a href="{{{{raiz}}}}guias/">guias</a> são o centro do site. Falam de computador, Wi-Fi e queda de luz, som para a TV, games, Kindle e Alexa,
ar-condicionado e outros aparelhos de casa, e também de promoção: como saber se o desconto é de verdade e quando vale esperar.</p>
<p>Quem já está entre dois modelos pode ir direto para <a href="{{{{raiz}}}}comparar/">Comparar</a>. E em <a href="{{{{raiz}}}}achados/">Achados</a>
ficam os produtos que saíram dos guias, com o motivo de cada um.</p>
<h2>Como o site ganha dinheiro</h2>
<p>Com comissão. Alguns links levam à Amazon e têm a marca <span class="publi">publi</span> do lado. Se você comprar por um deles, a loja pode pagar uma
parte ao site, e o preço para você não muda. Marca nenhuma paga para aparecer, e a comissão não decide o que entra no guia.
O passo a passo da escolha está em <a href="{{{{raiz}}}}como-funciona/">Como escolhemos</a>.</p>
"""
    como = """
<p class="lead">Toda indicação do site passa pelos mesmos cinco passos.</p>
<ol>
<li><strong>O uso vem primeiro.</strong> Onde o aparelho vai ficar, quem vai usar e o que a casa já tem. Só depois a gente olha modelo.</li>
<li><strong>Lemos a ficha.</strong> Os dados de cada modelo saem do fabricante: página, ficha técnica ou manual. Quando ele não informa, usamos órgão oficial ou imprensa especializada. Os links ficam todos no fim do guia.</li>
<li><strong>Indicamos no máximo cinco modelos por guia,</strong> cada um com a situação em que faz sentido e quando é melhor levar outro. A comparação pode mostrar mais.</li>
<li><strong>Damos preferência a produto novo, com garantia no Brasil.</strong> Evitamos usado, recondicionado e importado sem garantia aqui.</li>
<li><strong>A data fica à vista.</strong> No fim do guia está o dia em que os dados foram conferidos nas fontes. Quando o dia não aparece, o guia diz o que falta conferir.
Promoção com prazo sai quando acaba. Estoque e preço são com a loja: confira lá antes de comprar.</li>
</ol>
<h2>O que você não vai achar aqui</h2>
<p><strong>Teste de aparelho.</strong> Não testamos nada. Quando o guia cita uma medição, ela é de quem mediu, com o nome e o link.</p>
<p><strong>Nota ou estrela.</strong> Sem testar, qualquer nota seria chute. O guia diz para quem serve cada modelo.</p>
<p><strong>Contagem regressiva</strong> e "últimas unidades". Se uma promoção tem data para acabar, mostramos a data e pronto.</p>
<h2>Por que não mostramos preço</h2>
<p>Porque ele muda várias vezes por dia e não é o mesmo entre vendedores, no Pix e no parcelado. Um número parado aqui estaria velho quando você lesse.
O botão <em>Ver preço na Amazon</em> abre a página do produto com o valor de agora.</p>
<h2>Links de afiliado</h2>
<p><strong>Como participante do Programa de Associados da Amazon, sou remunerado pelas compras qualificadas efetuadas.</strong>
Esses links têm a marca <span class="publi">publi</span> do lado, como pede o Guia de Publicidade por Influenciadores do CONAR.
Você não paga nada a mais por comprar por eles.</p>
"""
    google_id, contador = cfg.get("analytics_id"), cfg.get("goatcounter_codigo")
    if google_id and contador:
        coleta = """<p>Não há cadastro, comentário nem formulário. O que existe são dois contadores de visita. O primeiro conta todo mundo e não usa cookies.
O segundo é o do Google, que usa cookies e só entra se você aceitar.</p>"""
    elif contador:
        coleta = "<p>Não há cadastro, comentário nem formulário. O que existe é um contador de visitas, sem cookies.</p>"
    elif google_id:
        coleta = "<p>Não há cadastro, comentário nem formulário. O que existe é o contador de visitas do Google, e só se você aceitar.</p>"
    else:
        coleta = "<p>Nada sobre você. O FaceBuy não tem cadastro, comentário, formulário nem contador de visitas, e não grava cookies.</p>"
    if contador:
        recusou = " E, por não identificar ninguém, conta também a visita de quem tocou em Recusar no aviso do Google." if google_id else ""
        coleta += f"""
<h3>O contador simples, em todas as visitas</h3>
<p>O GoatCounter soma quantas vezes cada página foi aberta e quantas vezes cada botão de loja foi tocado. Quando uma busca não acha nada, ele anota
só o tipo de produto procurado ("geladeira", por exemplo), nunca a frase digitada.{recusou}</p>
<p>Ele não usa cookies nem grava nada no seu aparelho. Com a visita vão o site de onde você veio, o navegador, o sistema, o idioma, o tamanho da tela e a
região aproximada. Tudo vira soma, sem ficha de cada pessoa. O endereço IP passa até 8 horas na memória do serviço, para ninguém ser contado duas vezes,
e não é guardado. Os números ficam em servidores na Finlândia e na Alemanha. Os detalhes estão na
<a href="https://www.goatcounter.com/help/privacy" rel="noopener">página de privacidade do GoatCounter</a>, em inglês.</p>
<p><button type="button" class="btn btn-linha parar-contador" hidden>Não contar as minhas visitas neste navegador</button></p>
"""
    if google_id:
        coleta += """
<h3>O Google Analytics, só se você aceitar</h3>
<p>Se você tocar em <strong>Aceitar</strong> no aviso que aparece no pé da página, o Google Analytics grava dois cookies no seu navegador: <code>_ga</code> e
outro que começa com <code>_ga_</code>. Eles guardam um número sorteado, que serve para saber que duas páginas foram abertas no mesmo navegador, e valem por
até 2 anos. Quem toca em Recusar, ou não toca em nada, usa o site do mesmo jeito, e nenhum código do Google é carregado.</p>
<p>O Google recebe as páginas abertas e até onde elas foram roladas, de onde veio a visita, o tipo de aparelho e a região aproximada, que sai do endereço IP.
Recebe também o toque num botão de loja (qual produto e em que parte da página) e a comparação usada. Depois soma tudo e monta os relatórios que ajudam a
decidir qual guia escrever e o que consertar. Os dados de cada visita ficam guardados lá por 14 meses.</p>
<p>O que você digita na busca não vai para o Google. Nome, e-mail e telefone também não: o site nem pede. E os recursos de propaganda estão desligados, sem
anúncio personalizado e sem juntar a visita com a sua conta Google.</p>
<p class="link-destaque"><a href="https://www.google.com/policies/privacy/partners/" rel="noopener">Como o Google usa informações de sites ou apps que usam nossos serviços</a></p>
<h3>Para voltar atrás</h3>
<p>Toque em <strong>Mudar a escolha dos cookies</strong>, no rodapé de qualquer página, e depois em Recusar. O Google para de contar e os cookies <code>_ga</code>
são apagados na hora. Apagar os cookies no navegador também resolve. E existe um
<a href="https://tools.google.com/dlpage/gaoptout?hl=pt-BR" rel="noopener">complemento do Google que desliga o Analytics</a> em todos os sites.</p>
"""
    if google_id or contador:
        botoes = "pelos botões acima" if google_id and contador else "pelo botão acima" if contador else "pelo caminho acima"
        coleta += "<p>As suas escolhas ficam guardadas só no seu navegador, para valer na próxima visita.</p>"
        direitos = f"""<p>Os contadores não guardam seu nome nem seu e-mail. Você pode mudar de ideia quando quiser, {botoes}"""
    else:
        direitos = """<p>Como o site não guarda dados pessoais, normalmente não há o que consultar ou apagar"""
    pedido = (f'. Para qualquer pedido sobre os seus dados, escreva para <a href="mailto:{esc(email)}">{esc(email)}</a>.</p>' if email else ".</p>")
    robo = esc(cfg.get("robo_telegram", ""))
    avisos = f"""
<h2 id="avisos">Os avisos no Telegram</h2>
<p>Se você pedir, o robô <a href="https://t.me/{robo}" rel="noopener">@{robo}</a> avisa no Telegram quando sai achado ou guia novo do assunto que você
escolheu. Ele é separado do canal do FaceBuy. Para avisar, guarda o código da sua conversa com ele, os assuntos que você segue e, por 8 dias, quais avisos já mandou, para não repetir nem passar de 2 por semana. O seu nome e o que você escreve na conversa
não ficam guardados. O telefone o Telegram nem mostra para ele.</p>
<p>Para apagar tudo, toque em <strong>Parar de avisar</strong> ou escreva <strong>parar</strong>. Some na hora, e bloquear o robô tem o mesmo efeito.
A cópia de segurança da Cloudflare, onde o robô roda, some em até 7 dias. As mensagens passam pelo Telegram e seguem a política dele.</p>
<p>Esses dados ficam na Cloudflare e servem só para mandar os avisos que você pediu. Não são vendidos nem passados a mais ninguém.</p>
""" if robo else ""
    if robo:
        pedido += "\n<p>Nos avisos do Telegram, <strong>Meus assuntos</strong> mostra o que você segue, e <strong>Parar de avisar</strong> apaga tudo.</p>"
    hospeda = "no GitHub Pages" if ".github.io" in cfg["url"] else "na Cloudflare"  # sai de "url", em site.json
    comum = (" Em Achados há também links comuns para o Mercado Livre, que não pagam comissão ao site."
             if any(a.get("mercado_livre") for a in carregar_achados()) else "")
    privacidade = f"""
<p>O que acontece com os seus dados quando você visita o FaceBuy. Última atualização: {data_br(cfg['privacidade_em'])}.</p>
<h2>O que o site grava</h2>
{coleta}{avisos}
<h2>Quem hospeda o site</h2>
<p>As páginas ficam {hospeda}, que pode registrar dados técnicos do acesso, como o endereço IP e o navegador, para segurança e funcionamento. Vale a política dessa empresa.</p>
<h2>Links para lojas</h2>
<p>Alguns links levam à Amazon e são de afiliado.{comum} Depois do clique você está no site da loja, que pode usar cookies para registrar que a visita veio do
FaceBuy e para o que mais estiver na política de privacidade dela. Terceiros, inclusive a Amazon, podem exibir conteúdo, coletar informações
diretamente dos visitantes e usar cookies nos navegadores. Você pode ver e apagar cookies nas configurações do seu navegador.</p>
<h2>Seus direitos (LGPD)</h2>
{direitos}{pedido}
<h2>Crianças</h2>
<p>O site é feito para adultos e não coleta dados de crianças.</p>
"""
    paginas = [
        pagina_texto(cfg, "sobre/index.html", "Sobre o FaceBuy", sobre, "Quem responde pelo FaceBuy, o que tem no site e como ele ganha dinheiro."),
        pagina_texto(cfg, "como-funciona/index.html", "Como escolhemos", como,
                     "Os cinco passos antes de indicar um produto, o que não fazemos e por que o FaceBuy não mostra preço.", ativo="como"),
        pagina_texto(cfg, "privacidade/index.html", "Política de privacidade", privacidade,
                     "O que o FaceBuy grava sobre a sua visita, o que acontece nos links de loja e como recusar."),
    ]
    if email:
        paginas.append(pagina_texto(cfg, "contato/index.html", "Avisar um erro", contato, "Achou um erro num guia do FaceBuy? Veja como avisar."))
    return paginas


def pagina_busca(cfg, posts) -> tuple[str, str]:
    pg = Pagina(cfg, "busca/index.html")
    corpo = f"""<div class="largura estreita">
<header class="abre"><h1>Buscar</h1>{campo_busca(pg, grande=True)}</header>
<p id="busca-status" role="status"></p>
<ul class="itens" id="resultados"></ul>
<section id="sem-busca"><h2>Escolha pelo assunto</h2>{lista_assuntos(pg, posts)}</section>
</div>"""
    return pg.caminho, pg.render("Buscar", corpo, descricao="Busca nos achados e guias do FaceBuy.", indexar=False, busca=False,
                                 meta='<meta name="referrer" content="origin">')  # a palavra buscada não vai junto no clique seguinte


def pagina_404(cfg, posts) -> tuple[str, str]:
    pg = Pagina(cfg, "404.html", absoluta=True)  # servida em qualquer pasta: usa o endereço completo
    corpo = f"""<div class="largura estreita">
<header class="abre"><h1>Página não encontrada</h1>
<p>O endereço mudou ou a promoção acabou e saiu do ar. Procure de novo aqui embaixo.</p>
{campo_busca(pg, grande=True)}</header>
<section><h2>Escolha pelo assunto</h2>{lista_assuntos(pg, posts)}</section>
</div>"""
    return pg.caminho, pg.render("Página não encontrada", corpo, descricao="Esta página não existe mais. Procure o guia pelo nome ou pelo assunto.",
                                 indexar=False, busca=False)


# --------------------------------------------------------------------------- feed, sitemap, busca, novidades

def novidades(cfg: dict, posts: list[dict], achados: list[dict]) -> dict:
    """O que o robô de avisos (pasta robo/) lê: os assuntos que dá para seguir e o que saiu nos últimos 10 dias.
    Tudo aponta para página do FaceBuy, sem preço nem link de loja."""
    iguais = json.loads(SINONIMOS.read_text(encoding="utf-8")) if SINONIMOS.exists() else {}
    outra_coisa = {"ps5", "xbox"}  # na busca acham o SSD e o controle; no robô, quem escreve isto procura o videogame
    com_aviso = {p["slug"]: p for p in posts if p.get("avisar_de")}
    assuntos: dict[str, dict] = {}
    for p in com_aviso.values():
        a = assuntos.setdefault(slugify(p["avisar_de"]), {"id": slugify(p["avisar_de"]), "nome": p["avisar_de"], "palavras": []})
        palavras = [x for k in p["principais"] for x in [k, *iguais.get(k, [])] if x not in outra_coisa]
        a["palavras"] = list(dict.fromkeys(a["palavras"] + palavras))

    def idade(x: dict) -> int:
        return (hoje() - dt.date.fromisoformat(x["data"])).days

    def item(tipo: str, chave: str, p: dict, x: dict, texto: str, caminho: str, ancora: str, imagem: str) -> dict:
        return {"id": f"{tipo}/{chave}", "tipo": tipo, "assunto": slugify(p["avisar_de"]), "titulo": x["titulo"], "texto": texto, "loja": "Amazon",
                "url": link_divulgacao(cfg, caminho, "telegram", "aviso") + ancora, "foto": f"{cfg['url']}/assets/og/{imagem}.png",
                "data": x["data"], "expira": x.get("expira", ""), "produto": tipo == "achado" or bool(p["produtos"]), "destaque": bool(x.get("destaque"))}
    itens = [item("guia", p["slug"], p, p, p["resumo"], f"p/{p['slug']}/", "", imagem_post(p)) for p in com_aviso.values() if 0 <= idade(p) <= 10]
    for a in achados:
        p = com_aviso.get(a.get("guia", ""))
        # achado que nasce junto com o guia não vira um segundo aviso, a não ser que seja promoção com prazo
        if p and 0 <= idade(a) <= 10 and (a.get("expira") or idade(p) - idade(a) >= 7):
            itens.append(item("achado", a["id"], p, a, a["comentario"], "achados/", f"#{ancora_achado(a)}", CATEGORIAS[a["categoria"]]["slug"]))
    return {"assuntos": sorted(assuntos.values(), key=lambda a: a["id"]), "novidades": sorted(itens, key=lambda x: (x["data"], x["id"]))}


def gerar_extras(cfg, posts, achados, paginas: list[tuple[str, str]]) -> dict[str, str]:
    extras: dict[str, str] = {}
    base = cfg["url"]
    por_slug = {p["slug"]: p for p in posts}

    # f: do que o guia trata (vale mais que o título); x: outras palavras e produtos; h: títulos das seções (só desempatam)
    def item(t, r, cat, u, k, ic, extra, principais=(), secoes=()) -> dict:
        return {"t": t, "r": r, "c": rotulo_cat(cat), "u": u, "k": k, "f": list(principais), "x": " ".join(extra),
                "h": " ".join(secoes), "i": ICONES[ic]}
    indice = [item(p["titulo"], p["resumo"], p["categoria"], f"p/{p['slug']}/", "Guia", p["icone"],
                   p["busca"] + [x["nome"] for x in p["produtos"]] + [nome_curto(x) for x in p.get("comparar_tambem", [])],
                   p["principais"], re.findall(r"^##+\s+(?!Fontes|Perguntas|Qual levar|Compare lado)(.+)$", p["corpo_md"], re.M)) for p in posts]
    indice += [item(a["titulo"], a["comentario"], a["categoria"], f"p/{a['guia']}/" if a.get("guia") else "achados/", "Achado",
                    por_slug[a["guia"]]["icone"] if a.get("guia") in por_slug else CATEGORIAS[a["categoria"]]["icone"], [])
               for a in achados]
    iguais = json.loads(SINONIMOS.read_text(encoding="utf-8")) if SINONIMOS.exists() else {}
    extras["novidades.json"] = json.dumps(novidades(cfg, posts, achados), ensure_ascii=False)
    extras["busca.json"] = json.dumps({"itens": indice, "iguais": iguais}, ensure_ascii=False)
    if carregar_fotos():  # o crédito acompanha os arquivos, mesmo para quem abrir a foto direto
        extras["assets/fotos/creditos.txt"] = "".join(f"{f['arquivo']}: {f['nome']}, foto de {f['autor']}, {f['licenca']} ({f['licenca_url']}), "
                                                      f"{f['mudancas']}. Original: {f['origem']}\n" for f in carregar_fotos().values())
    extras["robots.txt"] = "User-agent: *\nAllow: /\n" + (f"Sitemap: {base}/sitemap.xml\n" if base else "")
    if base:
        urls = []
        for c, conteudo in paginas:
            if '<meta name="robots" content="noindex' in conteudo:  # busca, erro, contato sem e-mail e página fraca
                continue
            loc = c[:-10] if c.endswith("index.html") else c
            m = re.fullmatch(r"p/([^/]+)/", loc)
            data = next((p.get("atualizado") or p["data"] for p in posts if m and p["slug"] == m.group(1)), "")
            if not m and re.match(r"(guias/|comparar/|categoria/|$)", loc):  # listas mudam quando entra guia novo
                dessa = [p.get("atualizado") or p["data"] for p in posts if not loc.startswith("categoria/")
                         or loc.split("/")[1] in [CATEGORIAS[n]["slug"] for n in CATEGORIAS if do_assunto(p, n)]]
                data = max(dessa, default="")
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

    cfg["assuntos"] = assuntos_com_guia(posts)
    paginas: list[tuple[str, str]] = [pagina_inicial(cfg, posts, achados, posts_por_slug)]
    for p in posts:
        caminho, out, _ = pagina_post(cfg, p, posts)
        paginas.append((caminho, out))
    paginas.append(pagina_guias(cfg, posts))
    paginas.append(pagina_comparar(cfg, posts))
    paginas.append(pagina_achados(cfg, achados, posts_por_slug))
    paginas += [pagina_categoria(cfg, nome, posts, achados, posts_por_slug) for nome in cfg["assuntos"]]
    paginas += paginas_institucionais(cfg)
    paginas.append(pagina_busca(cfg, posts))
    paginas.append(pagina_404(cfg, posts))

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
    for nome, conteudo in gerar_extras(cfg, posts, achados, paginas).items():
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

# Estes param a geração, a publicação e o "aprovar". "Não testamos" é verdade e passa.
PADROES_QUE_PARAM = [
    (r"R\$\s?\d|\b\d[\d.,]*\s?(mil\s)?reais\b", "preço escrito no texto (fica velho, e a Amazon só permite preço vindo da API dela)"),
    (r"(?<!não )(?<!nem )(?<!nunca )(?<!ninguém )\b(testei|testamos|comprei|compramos|uso há|usei por|usamos por)\b",
     "teste ou compra que não aconteceu (o site não testa nem compra os aparelhos)"),
]
# O robô do Telegram recusa novidade que fala de preço. É a mesma regra de robo/src/avisos.js.
FALA_DE_PRECO = r"r\$|\d\s*(?:mil\s+)?reais\b|\d\s*%\s*(?:off\b|de desconto)|\b(?:menor|melhor) preço|\b(?:caiu|baixou) (?:para|de) \d"
PADROES_PROIBIDOS = [
    (r"\d+\s?%\s?(de\s)?(off|desconto)", "percentual de desconto"),
    (r"(?<![a-z])amazon\.com\.br/(dp|gp|s\?)", "URL da Amazon escrita direto (use amazon:ASIN)"),
    (r"(estrelas|avaliações de clientes|nota \d[,.]\d)", "nota/avaliação de clientes da Amazon"),
    (r"(ajud\w+ (a manter )?o (site|projeto|facebuy)|apoi\w+ (o|este|nosso) (site|projeto|facebuy|trabalho)|compr\w+ pel[oa]s? (nosso|meu|minha|nossa)s? link)",
     "pedir compra ou apoio pelos links (a Amazon proíbe)"),
    (r"(mais barat[oa] na amazon|na amazon (é|está|sai) mais (barat|car)[oa])", "dizer que a Amazon é mais barata ou mais cara"),
]


def trechos_proibidos(texto: str, padroes: list[tuple[str, str]]) -> list[str]:
    achou = []
    for padrao, motivo in padroes:
        for m in re.finditer(padrao, texto, re.I):
            trecho = texto[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
            achou.append(f"{motivo}: …{trecho}…")
    return achou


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
        for x in p.get("comparar_tambem", []):
            if not re.fullmatch(r"[A-Z0-9]{10}", x.get("asin", "")):
                erros.append(f"{nome}: ASIN inválido em 'comparar_tambem': {x.get('asin')}")
        if "[[comparar]]" in p["corpo_md"] and not modelos_comparados(p):
            erros.append(f"{nome}: [[comparar]] precisa de 'ficha' em pelo menos dois produtos")
        fichas = " ".join(f"{k} {v}" for x in p["produtos"] + p.get("comparar_tambem", []) for k, v in x.get("ficha", {}).items())
        frases = " ".join(str(x.get(c, "")) for x in p["produtos"] for c in ("nome", "perfil", "porque", "para_quem"))
        texto = "\n".join([p["corpo_md"], frases, fichas] + [str(p.get(c, "")) for c in (
            "titulo", "titulo_google", "resumo", "descricao_google", "resposta", "na_duvida")])
        erros += [f"{nome}: {x}" for x in trechos_proibidos(texto, PADROES_QUE_PARAM)]
        if apenas_bloqueantes:
            continue
        avisos += [f"{nome}: {x}" for x in trechos_proibidos(texto, PADROES_PROIBIDOS)]
        if fraca(p):
            avisos.append(f"{nome}: só {p['palavras']} palavras. A página fica no site, mas fora do Google até ter {MINIMO_GOOGLE}")
        elif p["palavras"] < 650:
            avisos.append(f"{nome}: só {p['palavras']} palavras (mínimo recomendado 700)")
        if "## Fontes" not in p["corpo_md"]:
            avisos.append(f"{nome}: sem seção '## Fontes'")
        if re.search(r"^#\s", p["corpo_md"], re.M):
            avisos.append(f"{nome}: usa '# ' (H1) no corpo")
        if len(p.get("titulo_google") or p["titulo"]) > 60:
            avisos.append(f"{nome}: título com {len(p.get('titulo_google') or p['titulo'])} letras; "
                          "ponha 'titulo_google' com até 60 para o Google não cortar")
        if p.get("descricao_google") and len(p["descricao_google"]) > 160:
            avisos.append(f"{nome}: descricao_google com {len(p['descricao_google'])} letras (máximo 160)")
        if not p.get("fontes_conferidas"):
            avisos.append(f"{nome}: sem 'fontes_conferidas' (o dia em que os dados foram lidos nas fontes)")
        if p.get("curto") and len(p["curto"]) > 22:
            avisos.append(f"{nome}: 'curto' com {len(p['curto'])} letras (máximo 22)")
        if len(p.get("resumo", "")) > 220:
            avisos.append(f"{nome}: resumo com {len(p['resumo'])} caracteres")
        if len(p["produtos"]) >= 3 and not p.get("na_duvida") and not p.get("resposta"):
            avisos.append(f"{nome}: três produtos ou mais e nenhuma frase em 'na_duvida' (qual levar quando nenhum perfil se encaixa)")
        if len(p.get("na_duvida", "")) > 170:
            avisos.append(f"{nome}: 'na_duvida' com {len(p['na_duvida'])} letras (máximo 170)")
        if p["principais"] is p["busca"]:
            avisos.append(f"{nome}: sem 'principais' (as palavras que dizem do que o guia trata; a busca usa)")
        if p["produtos"] and not p.get("resposta") and not p.get("avisar_de"):
            avisos.append(f"{nome}: sem 'avisar_de' (o assunto que a pessoa segue no robô do Telegram; sem ele, este guia não avisa ninguém)")
        if p.get("avisar_de") and not 1 <= len(slugify(p["avisar_de"])) <= 40:
            erros.append(f"{nome}: 'avisar_de' precisa ter de 1 a 40 letras, ou o robô do Telegram não aceita")
        if p.get("avisar_de") and re.search(FALA_DE_PRECO, f"{p['titulo']} {p['resumo']}", re.I):
            avisos.append(f"{nome}: o título ou o resumo fala de preço, e o robô do Telegram não vai avisar deste guia")
        for n in p.get("tambem_em", []):
            if n not in CATEGORIAS:
                avisos.append(f"{nome}: 'tambem_em' com assunto que não existe: {n}")
        for x in p["produtos"] + p.get("comparar_tambem", []):
            for loja in x.get("lojas", []):
                if not str(loja.get("url", "")).startswith("https://") or not loja.get("nome") or "amazon" in loja["nome"].lower():
                    avisos.append(f"{nome}: loja de {x['asin']} precisa de 'nome' e 'url' https (a Amazon não entra aqui)")
        for x in p["produtos"]:
            if not x.get("fonte"):
                avisos.append(f"{nome}: falta 'fonte' em {x['asin']} (a página do fabricante com esse modelo)")
            elif x["fonte"] not in p["corpo_md"].split("## Fontes")[-1]:
                avisos.append(f"{nome}: a 'fonte' de {x['asin']} não está na lista '## Fontes'")
            for campo, maximo in (("perfil", 40), ("porque", 90), ("nome_curto", 30)):
                if len(x.get(campo, "")) > maximo:
                    avisos.append(f"{nome}: '{campo}' de {x['asin']} com {len(x[campo])} letras (máximo {maximo})")
        if modelos_comparados(p):
            chaves = [set(x["ficha"]) for x in modelos_comparados(p)]
            if any(c != chaves[0] for c in chaves):
                avisos.append(f"{nome}: as fichas dos produtos não têm as mesmas linhas (sem o dado, escreva 'O fabricante não informa')")
            if not all(x.get("perfil") for x in modelos_comparados(p)):
                avisos.append(f"{nome}: falta 'perfil' em algum modelo comparado (a linha 'Para quem' só aparece com todos)")
    vistos = [a.get("id") for a in achados]
    erros += [f"achado {x}: 'id' repetido (o robô do Telegram avisaria só de um deles)" for x in sorted({str(x) for x in vistos if vistos.count(x) > 1})]
    for a in achados:
        for campo in ("id", "titulo", "asin", "categoria", "comentario", "data"):
            if not a.get(campo):
                erros.append(f"achado {a.get('titulo', '?')}: falta '{campo}'")
        if a.get("categoria") not in CATEGORIAS:
            erros.append(f"achado {a.get('titulo')}: categoria inválida")
        texto = a.get("titulo", "") + "\n" + a.get("comentario", "")
        erros += [f"achado {a.get('titulo')}: {x}" for x in trechos_proibidos(texto, PADROES_QUE_PARAM)]
        if a.get("mercado_livre") and not re.fullmatch(r"https://([a-z]+\.)?mercadolivre\.com\.br/[^\s?#]+", a["mercado_livre"]):
            erros.append(f"achado {a.get('titulo')}: 'mercado_livre' tem de ser o endereço limpo do produto, sem nada depois de '?' ou '#'")
        if not apenas_bloqueantes:
            if re.search(FALA_DE_PRECO, texto, re.I):
                avisos.append(f"achado {a.get('titulo')}: fala de preço, e o robô do Telegram não vai avisar deste achado")
            if a.get("guia") and a["guia"] not in slugs:
                avisos.append(f"achado {a['titulo']}: guia '{a['guia']}' não existe")
            if a.get("expira") and dt.date.fromisoformat(a["expira"]) < hoje():
                avisos.append(f"achado {a['titulo']}: expirado em {a['expira']} (fica fora do site)")
            if a.get("cupom") and not a.get("expira"):
                avisos.append(f"achado {a['titulo']}: cupom sem data de validade (a política exige tirar a promoção quando acabar)")
            avisos += [f"achado {a.get('titulo')}: {x}" for x in trechos_proibidos(texto, PADROES_PROIBIDOS)]
    if apenas_bloqueantes:
        return erros
    if FOTOS.exists():
        prontas = carregar_fotos()
        for asin, f in json.loads(FOTOS.read_text(encoding="utf-8")).items():
            if asin not in prontas:
                avisos.append(f"foto de {asin}: falta o arquivo em estatico/fotos/ ou um destes campos: {', '.join(CAMPOS_FOTO)} (não aparece no site)")
            elif (ESTATICO / "fotos" / f["arquivo"]).stat().st_size > 15_000:
                avisos.append(f"foto de {asin}: passa de 15 KB")
    if not cfg["amazon_tag"]:
        avisos.append("site.json: amazon_tag vazio (preencher com o novo ID de associado)")
    if not cfg.get("contato_email"):
        avisos.append("site.json: contato_email vazio (o \"Avisar um erro\" fica fora do rodapé e dos guias até ter um)")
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
    base = slugify(args.titulo)[:60]
    usados = {a.get("id") for a in itens}
    novo = {"id": next(x for x in (base, *(f"{base}-{n}" for n in range(2, 999))) if x not in usados), "titulo": args.titulo, "asin": args.asin, "categoria": args.categoria,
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


def cmd_mercado_livre(asin: str, link: str) -> int:
    """Liga um achado à página do mesmo produto no Mercado Livre. Tira do link o que vem depois de "?" e "#" (rastreio e filtro)."""
    itens = json.loads(ACHADOS.read_text(encoding="utf-8")) if ACHADOS.exists() else []
    alvo = next((a for a in itens if a["asin"] == asin.strip().upper()), None)
    if not alvo:
        print("Achado não encontrado. Códigos:", *(f"{a['asin']}  {a['titulo']}" for a in itens), sep="\n  ")
        return 1
    alvo["mercado_livre"] = re.split(r"[?#]", link.strip())[0]
    erros = [x for x in validar(carregar_config(), carregar_posts(), [alvo], apenas_bloqueantes=True) if "mercado_livre" in x]
    if erros:
        print(*erros, sep="\n")
        return 1
    ACHADOS.write_text(json.dumps(itens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{alvo['titulo']}: botão \"Ver no Mercado Livre\" ligado a {alvo['mercado_livre']}")
    return 0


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
        print("Publicado:", cfg["url"] or "(defina url em site.json)", "— leva 1 a 2 minutos para atualizar.")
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
    """ponte = computador (fila do bot com código 🔗 que volta para a conversa editorial);
    direto = servidor (Bot API para o chat do responsável; a resposta cai no Hermes do servidor);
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
    """Instrução para o Hermes do servidor, que recebe a resposta a este aviso."""
    return (f"\n\n<i>🤖 {esc(ref)} · Hermes do servidor: siga "
            f"<code>{esc(RAIZ / 'ferramentas' / 'servidor' / 'RESPOSTAS.md')}</code></i>")


def enviar_telegram(texto_html: str, titulo_codigo: str, sessao: str, esperar: int = 90) -> tuple[str, str]:
    """Avisa o responsável no Telegram. No computador: fila do bot com código de resposta ligado à conversa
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
    a_mao = [p for p in r["produtos"]] if amazon_robo_pausado() else []
    if a_mao:
        lista = "; ".join(f"{p['nome']} (amazon.com.br/dp/{p['asin']})" for p in a_mao)
        obs = (obs + " " if obs else "") + ("Conferir à mão antes do ok (robô da Amazon pausado): " + lista
                                            + ". Veja se é o modelo certo e se está à venda novo.")
    texto = texto_aviso_rascunho(r, lembrete, obs)
    if seco:
        print(texto)
        return 0
    cfg = carregar_config()
    estado, cod = enviar_telegram(texto, f"FaceBuy: aprovar {slug}", cfg.get("editorial_sessao", ""))
    marcar_pauta(slug, status="rascunho", titulo=r["titulo"], categoria=r["categoria"],
                 avisado_em=dt.datetime.now().isoformat(timespec="minutes"), codigo=cod,
                 conferir_a_mao=[p["asin"] for p in a_mao])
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
    """Token do bot, lido dos arquivos do Hermes desta máquina (fora do Git)."""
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


ONDE = ("telegram", "whatsapp", "instagram")  # de onde a visita vem


def link_divulgacao(cfg: dict, caminho: str, onde: str, campanha: str) -> str:
    """Endereço da página com a origem marcada, para o Google Analytics dizer de onde veio a visita."""
    return f"{cfg['url']}/{caminho}?utm_source={onde}&utm_medium=social&utm_campaign={slugify(campanha)}"


def cmd_link(pagina: str, onde: str | None, campanha: str) -> int:
    """Mostra o link pronto para colar em cada lugar. Não envia nada."""
    cfg = carregar_config()
    slugs = {p["slug"] for p in carregar_posts()}
    caminho = "" if pagina == "inicio" else f"p/{pagina}/" if pagina in slugs else f"{pagina.strip('/')}/"
    if caminho and pagina not in slugs and caminho not in ("achados/", "comparar/", "guias/"):
        print("Página não encontrada. Use o slug de um guia publicado, ou: inicio, achados, comparar, guias.")
        return 1
    for lugar in [onde] if onde else ONDE:
        print(f"{lugar}: {link_divulgacao(cfg, caminho, lugar, campanha)}")
    return 0


def texto_canal(cfg: dict, p: dict) -> str:
    """Post do canal: título, resumo e link para o guia no site (nunca link direto da Amazon nem preço)."""
    url = link_divulgacao(cfg, f"p/{p['slug']}/", "telegram", "guia-novo")
    return (f"🛍️ <b>{esc(p['titulo'])}</b>\n\n{esc(p['resumo'])}\n\n"
            f"👉 <a href=\"{url}\">Ler o guia completo</a>\n\n"
            f"<i>{esc(rotulo_cat(p['categoria']))} · no site, link de afiliado tem a marca publi</i>")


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
    if amazon_robo_pausado():
        print(AVISO_PAUSA_AMAZON)
        return 0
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
    if amazon_robo_pausado():
        for a in asins:
            print(f"{a.strip().upper()}: conferir à mão (robô da Amazon pausado)")
        print(AVISO_PAUSA_AMAZON)
        return 0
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
    d["telegram_chat"] = bool(env.get("TELEGRAM_HOME_CHANNEL"))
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
    if amazon_robo_pausado():
        d["amazon_produto"] = d["amazon_busca"] = "pausado (site.json → amazon_robo=false)"
    else:
        d["amazon_produto"] = {a: checar_produtos.conferir(a)["estado"] for a in ("B0G4SL3W21", "B09B8VGCR8")}
    try:
        if amazon_robo_pausado():
            raise LookupError("pausado")
        st, t = _baixar_amazon("https://www.amazon.com.br/s?k=kindle")
        n = len(set(re.findall(r'data-asin="(B0[A-Z0-9]{8})"', t)))
        d["amazon_busca"] = f"HTTP {st}, {n} ASINs"
    except LookupError:
        pass
    except Exception as e:  # noqa: BLE001
        d["amazon_busca"] = f"falhou ({type(e).__name__})"
    d["build"] = "ok" if build() == 0 else "falhou"
    probs = validar(cfg, carregar_posts(), carregar_achados(incluir_expirados=True))
    d["verificar_erros"] = [x for x in probs if not x.startswith("aviso:")]
    d["guias"] = len(carregar_posts())
    d["rascunhos"] = [x.stem for x in RASCUNHOS.glob("*.md")] if RASCUNHOS.exists() else []
    print(json.dumps(d, ensure_ascii=False, indent=2))
    return 0


def cmd_passagem() -> int:
    """Gera passagem/: uma página curta por endereço, que leva do endereço antigo à mesma página no novo. Não publica nada.
    Serve para quando o código estiver em um projeto privado: o conteúdo de passagem/ vai para o repositório público
    <conta>.github.io. A pasta de dentro tem o nome do projeto antigo, então o endereço antigo continua o mesmo."""
    cfg = carregar_config()
    if not cfg["enderecos_antigos"]:
        print('Nada a fazer: ponha o endereço antigo em "enderecos_antigos" e o novo em "url", no site.json.')
        return 1
    if build(silencioso=True):
        return 1
    novo, antigo = cfg["url"], cfg["enderecos_antigos"][0]
    pasta = PASSAGEM / antigo.split("/", 3)[3] if antigo.count("/") > 2 else PASSAGEM
    estilo = ("body{margin:0;min-height:100vh;display:grid;place-content:center;padding:24px;text-align:center;font:18px/1.6 system-ui,sans-serif;"
              "color:#1c1e26;background:#fff}a{color:#4338ca;font-weight:600}@media(prefers-color-scheme:dark){body{color:#e8e9ee;background:#111319}a{color:#a5b4fc}}")
    if PASSAGEM.exists():
        shutil.rmtree(PASSAGEM)
    enderecos = []
    for arq in sorted(SAIDA.rglob("*.html")):
        if not (arq.name in ("index.html", "404.html")):
            continue  # arquivo de verificação do Google: copiado abaixo
        pagina, erro = arq.read_text(encoding="utf-8"), arq.name == "404.html"
        caminho = arq.relative_to(SAIDA).as_posix().removesuffix("index.html")
        para = f"{novo}/" if erro else f"{novo}/{caminho}"
        cabeca = re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>|<meta property="og:(?!url)[^>]*>', pagina)
        # página de erro: o resto do endereço vai junto, para o link que não existia aqui ser procurado lá
        destino = (f"{json.dumps(novo)}+(location.href.indexOf({json.dumps(antigo + '/')})?'/':location.pathname.slice({len(antigo.split('/', 3)[3]) + 1 if pasta != PASSAGEM else 0}))"
                   if erro else json.dumps(para)) + "+location.search+location.hash"
        volta = "" if erro else f'<link rel="canonical" href="{esc(para)}">\n<meta http-equiv="refresh" content="0; url={esc(para)}">\n'
        destino_arq = PASSAGEM / "404.html" if erro else pasta / arq.relative_to(SAIDA)  # o GitHub só usa a página de erro da raiz
        destino_arq.parent.mkdir(parents=True, exist_ok=True)
        destino_arq.write_text(f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<script>location.replace({destino})</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
{chr(10).join(cabeca)}
{volta}<style>{estilo}</style>
</head>
<body><p>O FaceBuy mudou de endereço.<br><a href="{esc(para)}">{"Abrir o FaceBuy" if erro else "Abrir esta página"} no endereço novo</a></p></body>
</html>
""", encoding="utf-8", newline="\n")
        if not erro and 'content="noindex' not in pagina:
            enderecos.append(f"  <url><loc>{esc(antigo + '/' + caminho)}</loc></url>")
    # O mapa do endereço antigo ajuda o Google a passar por todas as páginas e descobrir a mudança.
    (pasta / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                       + "\n".join(enderecos) + "\n</urlset>\n", encoding="utf-8", newline="\n")
    (PASSAGEM / ".nojekyll").write_text("", encoding="utf-8")
    for arq in (RAIZ / "estatico-raiz").glob("google*.html"):
        shutil.copy2(arq, pasta / arq.name)
    print(f"OK: {len(list(PASSAGEM.rglob('*.html')))} arquivos em {PASSAGEM}. Levam de {antigo} para {novo}. Nada foi publicado.")
    return 0


def cmd_ligar_robo(endereco: str) -> int:
    """Pergunta ao robô de avisos (pasta robo/) se ele está respondendo. Só com o sim dele o botão passa a existir no site.
    Sem endereço, tira o botão. Não publica."""
    import urllib.request
    estado = {}
    if endereco:
        url = "https://" + re.sub(r"^https?://", "", endereco.strip()).split("/")[0]
        try:
            pedido = urllib.request.Request(f"{url}/estado", headers={"User-Agent": "FaceBuy"})
            with urllib.request.urlopen(pedido, timeout=30) as r:
                estado = json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            print(f"O robô não respondeu em {url} ({type(e).__name__}). O site ficou como estava.")
            return 1
        estado = estado if isinstance(estado, dict) else {}
        if estado.get("ligado") is not True or not re.fullmatch(r"[A-Za-z0-9_]{5,32}", str(estado.get("robo"))):
            print(f"O robô respondeu, mas ainda não está ligado ({estado.get('motivo', 'sem motivo')}). Abra {url} para ver o que falta. O site ficou como estava.")
            return 1
    arq = RAIZ / "site.json"
    texto = arq.read_text(encoding="utf-8")
    if '"robo_telegram": "' not in texto or '"privacidade_em": "' not in texto:
        print('Faltam "robo_telegram" e "privacidade_em" no site.json. O site ficou como estava.')
        return 1
    for campo, valor in (("robo_telegram", estado.get("robo", "")), ("privacidade_em", hoje().isoformat())):  # a Privacidade ganha ou perde um trecho
        texto = re.sub(rf'("{campo}": )"[^"]*"', rf'\g<1>"{valor}"', texto)
    arq.write_text(texto, encoding="utf-8", newline="\n")
    print(f"Botão ligado para @{estado['robo']}." if endereco else "Botão desligado.", "Falta publicar.")
    return build()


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
    av.add_argument("--obs", default="", help="observação para quem aprova (ex.: oferta não conferida)")
    ml = sub.add_parser("mercado-livre", help="põe o botão 'Ver no Mercado Livre' num achado")
    ml.add_argument("asin")
    ml.add_argument("link")
    sub.add_parser("indexnow")
    sub.add_parser("passagem", help="gera as páginas que levam do endereço antigo ao novo; não publica")
    sub.add_parser("ligar-robo", help="põe no site o botão do robô de avisos, se ele estiver respondendo; não publica").add_argument("endereco")
    sub.add_parser("desligar-robo", help="tira do site o botão do robô de avisos; não publica")
    lk = sub.add_parser("link", help="link com a origem marcada, para divulgar")
    lk.add_argument("pagina", help="slug do guia, ou inicio, achados, comparar, guias")
    lk.add_argument("--onde", choices=list(ONDE))
    lk.add_argument("--campanha", default="divulgacao")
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
    if args.cmd == "mercado-livre":
        return cmd_mercado_livre(args.asin, args.link)
    if args.cmd == "passagem":
        return cmd_passagem()
    if args.cmd in ("ligar-robo", "desligar-robo"):
        return cmd_ligar_robo(getattr(args, "endereco", ""))
    if args.cmd == "link":
        return cmd_link(args.pagina, args.onde, args.campanha)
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
