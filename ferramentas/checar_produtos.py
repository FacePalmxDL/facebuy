#!/usr/bin/env python3
"""FaceBuy — conferência semanal: os produtos citados no site ainda estão à venda na Amazon?

Uso: python -X utf8 ferramentas/checar_produtos.py [--seco] [--sem-telegram]
     python -X utf8 ferramentas/checar_produtos.py --visto <slug do guia>   # você olhou os produtos no navegador: anota a data
     python -X utf8 ferramentas/checar_produtos.py --lista                  # nome e endereço de cada produto, para olhar à mão

Regra da Amazon (Políticas do Programa de Associados, "Agentes", lida em 22/12/2026): programa tem de se identificar em
todo pedido como "Agent/<nome>", não pode disfarçar que é programa nem contornar bloqueio. Por isso este se apresenta como
Agent/FaceBuy, faz um pedido por produto e, se a Amazon recusar, anota "não deu para conferir" e segue, sem tentar de novo.
Depois de 5 recusas seguidas ele para: a loja não quer programa naquele dia.

- Lê os ASINs dos guias (conteudo/posts) e dos achados ativos (conteudo/achados.json).
- Abre /dp/ASIN de cada um (com pausa entre pedidos) e classifica:
  ok (tem oferta nova), sem_oferta (sem oferta nova: indisponível ou só usado),
  removido (página não existe), nao_conferido (a Amazon recusou ou a rede falhou).
- O dia em que cada produto foi visto à venda vai para conteudo/conferidos.json e aparece no fim do guia.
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
UA = "Agent/FaceBuy"
RECUSAS_SEGUIDAS = 5
ROTULO = {"sem_oferta": "sem oferta nova (indisponível ou só usado)", "removido": "página removida",
          "nao_conferido": "não deu para conferir (a Amazon recusou ou a rede falhou)"}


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
        nomes = {x["asin"]: x.get("nome") or x["nome_curto"] for x in p["produtos"] + p.get("comparar_tambem", [])}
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


def anotar_vistos(asins: list[str], dia: str) -> None:
    """Guarda o dia em que cada produto foi visto à venda; o fim do guia mostra essa data."""
    vistos = json.loads(gerar.CONFERIDOS.read_text(encoding="utf-8")) if gerar.CONFERIDOS.exists() else {}
    vistos.update(dict.fromkeys(asins, dia))
    gerar.CONFERIDOS.write_text(json.dumps(dict(sorted(vistos.items())), indent=2) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--visto", metavar="SLUG")
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--seco", action="store_true")
    ap.add_argument("--sem-telegram", action="store_true")
    a = ap.parse_args()
    if a.visto:
        guia = next((p for p in gerar.carregar_posts() if p["slug"] == a.visto), None)
        if not guia:
            print("Guia publicado não encontrado:", a.visto)
            return 1
        anotar_vistos([x["asin"] for x in guia["produtos"]], dt.date.today().isoformat())
        print(f"Anotado: {len(guia['produtos'])} produtos de {a.visto} vistos à venda hoje.")
        return 0
    usos = coletar()
    if a.lista:
        for asin, u in sorted(usos.items(), key=lambda x: x[1]["onde"]):  # sem a etiqueta de associado: não é clique de cliente
            print(f"{u['onde'][0]} | {u['nome']} | https://www.amazon.com.br/dp/{asin}")
        return 0
    if gerar.amazon_robo_pausado():
        print("FaceBuy: conferência semanal pausada (site.json → amazon_robo=false). Nada foi aberto na Amazon.")
        return 0
    anterior = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    resultado: dict[str, dict] = {}
    asins, recusas = sorted(usos), 0
    for i, asin in enumerate(asins):
        if recusas >= RECUSAS_SEGUIDAS:
            resultado[asin] = {"estado": "nao_conferido", "detalhe": "parei: a Amazon recusou os pedidos anteriores"}
            continue
        r = conferir(asin)
        recusas = recusas + 1 if r["estado"] == "nao_conferido" else 0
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
        linhas.append(f"Não deu para conferir {len(nao_conf)} de {len(resultado)} produtos: a Amazon recusou o programa. "
                      "O site continua mostrando a data da última vez em que eles foram vistos à venda.")

    if not a.seco:
        for k, v in resultado.items():
            v["conferido_em"] = agora
            if v["estado"] == "nao_conferido" and k in anterior:  # guarda o último estado conhecido
                v = {**anterior[k], "ultima_falha": agora}
            anterior[k] = v
        anotar_vistos([x for x, v in resultado.items() if v["estado"] == "ok"], agora[:10])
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
