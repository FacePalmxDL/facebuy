# FaceBuy — site de achados e guias de compra

Site estático no estilo Promobit, feito para a nova inscrição no Programa de Associados Amazon.
Abra a prévia com `python -X utf8 gerar.py servir` e acesse http://127.0.0.1:8790/.

## Comandos (nesta pasta)

| Comando | O que faz |
|---|---|
| `python -X utf8 gerar.py build` | Gera o site em `publicar/` |
| `python -X utf8 gerar.py verificar` | Confere as regras (sem preço da Amazon, ASINs, tamanho dos posts, declaração) |
| `python -X utf8 gerar.py servir` | Gera e abre a prévia local na porta 8790 |
| `python -X utf8 gerar.py publicar` | Gera, confere e envia para https://facepalmxdl.github.io/facebuy/ (1 a 2 min para atualizar) |
| `python -X utf8 gerar.py achado --asin B0... --titulo "..." --categoria "Games" --comentario "..." [--guia slug] [--cupom COD --expira AAAA-MM-DD] [--destaque]` | Inclui um achado e gera de novo |

## Rotina editorial (automática)

- Segunda e quinta, 9h: o Hermes escreve um guia novo da pauta (`conteudo/pauta.json`) e manda o resumo no Telegram. Responda **ok** para publicar, peça mudanças ou responda **descarta**.
- Domingo, 8h: um robô confere se os produtos citados ainda estão à venda. Só avisa quando há problema.
- Comandos: `gerar.py pauta`, `gerar.py verificar-rascunho|avisar-rascunho|aprovar|descartar <slug>`, `gerar.py canal <slug>` (posta um guia publicado no canal https://t.me/facebuyachados; o `aprovar` já faz isso sozinho), `gerar.py indexnow`.

## Onde fica cada coisa

- `site.json` — nome, endereço publicado (`url`), **ID de associado** (`amazon_tag`) e e-mail de contato.
- `conteudo/posts/*.md` — guias. Regras de escrita em `conteudo/REGRAS-DE-CONTEUDO.md`.
- `conteudo/achados.json` — achados curtos da página inicial. Com `expira`, o achado sai do site sozinho no dia seguinte.
- `estatico/` — CSS, JS e logotipo.
- `publicar/` — resultado do build; é uma cópia de trabalho do ramo `gh-pages` do repositório https://github.com/FacePalmxDL/facebuy (não apague a pasta `.git` de dentro dela).

## Regras da Amazon que o site já cumpre

- Não mostra preço, estrelas, avaliações nem imagens da Amazon (só permitidos via API oficial).
- Declaração de associado no rodapé de todas as páginas e selo **publi** ao lado de cada link.
- Links com `rel="sponsored nofollow"`; o ID de associado entra sozinho a partir de `site.json`.
- Promoção com prazo sai do ar quando vence (`expira`).
