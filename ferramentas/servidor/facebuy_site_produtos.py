"""Cron sem IA do servidor: conferência semanal dos produtos do site FaceBuy.

Instalado em ~/.hermes/scripts/ pelo ferramentas/servidor/instalar.sh. Pasta do site: ~/facebuy-site
(ou FACEBUY_DIR). Silencioso quando está tudo certo. Com problema, o próprio checar_produtos.py avisa o
responsável no Telegram; a saída daqui fica no registro do cron (entrega local, para não duplicar o aviso).
"""
import os
import subprocess
import sys
from pathlib import Path

raiz = Path(os.environ.get("FACEBUY_DIR", "~/facebuy-site")).expanduser()
subprocess.run(["git", "-C", str(raiz), "pull", "-q", "--rebase", "--autostash", "origin", "main"],
               capture_output=True, timeout=120)
r = subprocess.run([sys.executable, "-X", "utf8", str(raiz / "ferramentas" / "checar_produtos.py")],
                   cwd=str(raiz), capture_output=True, text=True, encoding="utf-8", timeout=1500)
saida = (r.stdout or "").strip()
if r.returncode != 0:
    saida = (saida + f"\n\nFaceBuy: a conferência de produtos falhou (código {r.returncode}).\n"
             + (r.stderr or "")[-800:]).strip()
if saida:
    print(saida)
