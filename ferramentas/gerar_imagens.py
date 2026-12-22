#!/usr/bin/env python3
"""FaceBuy — gera as imagens que aparecem quando alguém compartilha um link (WhatsApp, Telegram, redes) e o ícone PNG.

Uso: python -X utf8 ferramentas/gerar_imagens.py [slug ...]     (sem slug: todas as que faltam; --tudo refaz)

Só precisa rodar no PC: usa o Edge ou o Chrome instalado, em modo invisível, para fotografar um cartão em HTML.
Sem rodar, nada quebra: o guia novo usa a imagem da categoria. Saída em estatico/og/<slug>.png (1200x630).
Só biblioteca padrão.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import gerar  # noqa: E402

OG = gerar.ESTATICO / "og"
NAVEGADORES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
               r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def cartao(titulo: str, rotulo: str, cor: str, nome_icone: str, logo: str) -> str:
    tam = 74 if len(titulo) <= 40 else 64 if len(titulo) <= 62 else 54
    desenho = gerar.icone(nome_icone, "d")
    return f"""<!doctype html><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}} body{{width:1200px;height:630px;overflow:hidden;font-family:"Segoe UI",system-ui,sans-serif;color:#fff;
background:color-mix(in srgb,{cor} 86%,#0b0d18);display:grid;grid-template-columns:1fr 330px;padding:64px 60px 56px 72px;column-gap:40px}}
.t{{display:flex;flex-direction:column;min-width:0}} .r{{font-size:30px;font-weight:600;opacity:.92}}
h1{{font-size:{tam}px;line-height:1.12;letter-spacing:-.02em;font-weight:800;margin:auto 0;text-wrap:balance}}
.m{{display:flex;align-items:center;gap:16px;font-size:36px;font-weight:800;letter-spacing:-.02em}} .m svg{{width:58px;height:58px}}
.i{{align-self:center;width:330px;height:330px;border-radius:56px;background:color-mix(in srgb,{cor} 78%,#fff);display:grid;place-items:center}}
.d{{width:190px;height:190px;stroke-width:1.4}}</style>
<div class="t"><div class="r">{gerar.esc(rotulo)}</div><h1>{gerar.esc(titulo)}</h1><div class="m">{logo}FaceBuy</div></div>
<div class="i">{desenho}</div>"""


def fotografar(nav: str, html: str, destino: Path, larg: int, alt: int, pasta: Path) -> None:
    pag = pasta / "pagina.html"
    pag.write_text(html, encoding="utf-8")
    tmp = pasta / "foto.png"
    tmp.unlink(missing_ok=True)
    # --window-size inclui uma sobra: a foto sai no tamanho exato pedido pelo CSS da página
    subprocess.run([nav, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--user-data-dir={pasta / 'perfil'}", f"--window-size={larg},{alt}",
                    "--default-background-color=00000000", f"--screenshot={tmp}", pag.as_uri()],
                   capture_output=True, timeout=90, check=True)
    if not tmp.exists():
        raise RuntimeError(f"o navegador não gerou {destino.name}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(tmp), destino)
    print(f"{destino.relative_to(RAIZ)}  {destino.stat().st_size // 1024} KB")


def main() -> int:
    nav = next((n for n in NAVEGADORES if Path(n).exists()), None) or shutil.which("chromium") or shutil.which("google-chrome")
    if not nav:
        print("Sem Edge nem Chrome nesta máquina: o site segue usando as imagens por categoria.")
        return 1
    args = [a for a in sys.argv[1:] if a != "--tudo"]
    tudo = "--tudo" in sys.argv
    cfg = gerar.carregar_config()
    logo = re.sub(r"<\?xml.*?\?>", "", (gerar.ESTATICO / "logo.svg").read_text(encoding="utf-8"))
    alvos = {"facebuy": ("Saiba o que comprar antes de gastar", cfg["slogan"], "#4f46e5", "tag")}
    for nome, c in gerar.CATEGORIAS.items():
        alvos[c["slug"]] = (gerar.rotulo_cat(nome), "Guias de compra e achados", c["cor"], c["icone"])
    rascunhos = [gerar.ler_post(a) for a in gerar.RASCUNHOS.glob("*.md")] if gerar.RASCUNHOS.exists() else []
    for p in gerar.carregar_posts() + rascunhos:
        c = gerar.CATEGORIAS[p["categoria"]]
        alvos[p["slug"]] = (p["titulo"], gerar.rotulo_cat(p["categoria"]), c["cor"], p["icone"])
    fila = [(cartao(*dados, logo), OG / f"{nome}.png", 1200, 630) for nome, dados in alvos.items()
            if (nome in args if args else tudo or not (OG / f"{nome}.png").exists())]
    icone_png = gerar.ESTATICO / "icone-192.png"
    if tudo or not icone_png.exists():
        fila.append((f'<!doctype html><style>*{{margin:0}}svg{{width:192px;height:192px;display:block}}</style>{logo}', icone_png, 192, 192))

    def uma(trabalho) -> None:  # cada foto usa sua própria pasta e perfil, para rodar em paralelo
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            fotografar(nav, *trabalho, Path(tmp))
    with ThreadPoolExecutor(max_workers=4) as grupo:
        list(grupo.map(uma, fila))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
