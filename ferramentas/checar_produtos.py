#!/usr/bin/env python3
"""FaceBuy — robô semanal que confere se os produtos citados no site ainda estão à venda na Amazon.

Uso: python -X utf8 ferramentas/checar_produtos.py [--seco] [--sem-telegram]

- Lê os ASINs dos guias (conteudo/posts) e dos achados ativos (conteudo/achados.json).
- Abre /dp/ASIN de cada um (com pausa entre pedidos) e classifica:
  ok (tem oferta nova), sem_oferta (sem oferta nova: indisponível ou só usado),
  removido (página não existe), nao_conferido (verificação anti-robô ou erro de rede).
- Achado com problema em 2 conferências seguidas sai do site (expira ontem) e o site é republicado.
- Sem problemas: não imprime nada (o cron não manda mensagem). Com problemas: imprime o relatório e
  avisa no Telegram com código de resposta ligado à conversa editorial.
Só biblioteca padrão. Estado em ferramentas/estado-produtos.json. --seco não grava, não publica, não avisa.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import gerar  # noqa: E402

ESTADO = RAIZ / "ferramentas" / "estado-produtos.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
ROTULO = {"sem_oferta": "sem oferta nova (indisponível ou só usado)", "removido": "página removida",
          "nao_conferido": "não deu para conferir (anti-robô/rede)"}


def baixar(url: str) -> tuple[int, str]:
    if "amazon.com.br" in url and gerar.amazon_robo_pausado():
        raise RuntimeError("robô da Amazon pausado (site.json → amazon_robo=false)")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9",
                                               "Accept": "text/html,*/*;q=0.8", "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            corpo = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                corpo = gzip.decompress(corpo)
            return r.status, corpo.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""


def conferir(asin: str) -> dict:
    try:
        status, t = baixar(f"https://www.amazon.com.br/dp/{asin}")
    except Exception as e:  # noqa: BLE001
        return {"estado": "nao_conferido", "detalhe": type(e).__name__}
    if status == 404:
        return {"estado": "removido"}
    if 'id="productTitle"' not in t:
        return {"estado": "nao_conferido", "detalhe": f"HTTP {status}, página inesperada"}
    titulo = re.search(r'id="productTitle"[^>]*>\s*([^<]{3,200})', t)
    novos = [tipo for _, tipo in re.findall(r'"priceAmount":([\d.]+)[^{}]*?"buyingOptionType":"(\w+)"', t)]
    vendido_amazon = bool(re.search(r"Vendido(?: por)?\s*(?:<[^>]+>\s*)*Amazon\.com\.br", t))
    return {"estado": "ok" if "NEW" in novos else "sem_oferta",
            "titulo": titulo.group(1).strip()[:90] if titulo else "",
            "vendido_amazon": vendido_amazon}


def coletar() -> dict[str, dict]:
    """ASIN -> {nome, onde: [..], achado_ids: [..]}"""
    usos: dict[str, dict] = {}
    for p in gerar.carregar_posts():
        nomes = {x["asin"]: x["nome"] for x in p["produtos"]}
        asins = set(nomes) | set(re.findall(r"\(amazon:([A-Z0-9]{10})\)", p["corpo_md"]))
        for a in asins:
            u = usos.setdefault(a, {"nome": nomes.get(a, ""), "onde": [], "achados": []})
            u["nome"] = u["nome"] or nomes.get(a, "")
            u["onde"].append(f"guia {p['slug']}")
    for ac in gerar.carregar_achados():
        u = usos.setdefault(ac["asin"], {"nome": ac["titulo"], "onde": [], "achados": []})
        u["onde"].append(f"achado {ac['id']}")
        u["achados"].append(ac["id"])
    return usos


def tirar_achados(ids: set[str]) -> list[str]:
    itens = json.loads(gerar.ACHADOS.read_text(encoding="utf-8"))
    ontem = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    tirados = []
    for a in itens:
        if a.get("id") in ids and not (a.get("expira") and a["expira"] <= ontem):
            a["expira"] = ontem
            a["motivo_saida"] = "produto sem oferta na Amazon (robô semanal)"
            tirados.append(a["titulo"])
    gerar.ACHADOS.write_text(json.dumps(itens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return tirados


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seco", action="store_true")
    ap.add_argument("--sem-telegram", action="store_true")
    a = ap.parse_args()
    if gerar.amazon_robo_pausado():
        print("FaceBuy: conferência semanal pausada (site.json → amazon_robo=false). Nada foi aberto na Amazon.")
        return 0
    usos = coletar()
    anterior = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    resultado: dict[str, dict] = {}
    asins = sorted(usos)
    for i, asin in enumerate(asins):
        r = conferir(asin)
        if r["estado"] == "nao_conferido":  # uma nova tentativa, mais devagar
            time.sleep(45)
            r = conferir(asin)
        resultado[asin] = r
        if i < len(asins) - 1:
            time.sleep(random.uniform(3, 6))

    agora = dt.datetime.now().isoformat(timespec="minutes")
    problemas = {k: v for k, v in resultado.items() if v["estado"] in ("sem_oferta", "removido")}
    para_tirar = {aid for k in problemas for aid in usos[k]["achados"]
                  if anterior.get(k, {}).get("estado") in ("sem_oferta", "removido")}
    nao_conf = [k for k, v in resultado.items() if v["estado"] == "nao_conferido"]

    linhas = []
    if problemas:
        linhas.append(f"Produtos do FaceBuy com problema ({len(problemas)} de {len(resultado)} conferidos):")
        for k, v in problemas.items():
            nome = usos[k]["nome"] or v.get("titulo") or k
            seguido = " — 2ª semana seguida" if anterior.get(k, {}).get("estado") == v["estado"] else ""
            linhas.append(f"• {nome} ({k}): {ROTULO[v['estado']]}{seguido}. Usado em: {', '.join(usos[k]['onde'])}")
    if len(nao_conf) > len(resultado) // 2:
        linhas.append(f"Atenção: {len(nao_conf)} de {len(resultado)} produtos não puderam ser conferidos "
                      "(a Amazon pode estar bloqueando o robô).")

    if not a.seco:
        for k, v in resultado.items():
            v["conferido_em"] = agora
            if v["estado"] == "nao_conferido" and k in anterior:  # guarda o último estado conhecido
                v = {**anterior[k], "ultima_falha": agora}
            anterior[k] = v
        ESTADO.write_text(json.dumps(anterior, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        if para_tirar:
            tirados = tirar_achados(para_tirar)
            if tirados:
                rc = gerar.cmd_publicar("Robô: tira achados sem oferta")
                linhas.append(("Tirei do site e republiquei: " if rc == 0 else "Marquei para sair, mas a publicação falhou: ")
                              + "; ".join(tirados))
    if not linhas:
        return 0  # tudo certo: silêncio
    if problemas:
        linhas.append("Para os guias, responda dizendo se quer trocar o produto (eu acho um substituto) ou deixar.")
    texto = "\n".join(linhas)
    print(texto)
    if not a.seco and not a.sem_telegram:
        cfg = gerar.carregar_config()
        estado, _ = gerar.enviar_telegram("🛒 <b>FaceBuy — conferência semanal dos produtos</b>\n\n" + gerar.esc(texto),
                                          "FaceBuy: produtos com problema", cfg.get("editorial_sessao", ""))
        print(f"(Telegram: {estado})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
