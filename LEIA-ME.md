# FaceBuy — site de achados e guias de compra

Site estático de guias de compra e achados, em português simples.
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

- Segunda e quinta, 9h: o Hermes do **servidor Oracle** escreve um guia novo da pauta (`conteudo/pauta.json`) e manda o resumo no Telegram, mesmo com o PC desligado. Responda **ok** para publicar, peça mudanças ou responda **descarta**. A resposta é tratada lá, seguindo `ferramentas/servidor/RESPOSTAS.md`.
- Domingo, 8h: conferência dos produtos na Amazon — **PAUSADA desde 22/12/2026** (a política do programa de associados não permite abrir a Amazon por robô). O aviso de cada guia novo lista os produtos para conferir à mão.
- **Para ligar de novo:** em `site.json`, `"amazon_robo": true` (publicar pelo `gerar.py publicar`, para o servidor receber) e, no PC de casa, `hermes cron resume 73faabba33b7`. Sem isso, `gerar.py amazon`, `conferir-asin` e o robô de domingo não abrem a Amazon.
- Comandos: `gerar.py pauta`, `gerar.py verificar-rascunho|avisar-rascunho [--obs "..."]|aprovar|descartar <slug>`, `gerar.py canal <slug>` (posta um guia publicado no canal https://t.me/facebuyachados; o `aprovar` já faz isso sozinho), `gerar.py indexnow`, `gerar.py amazon "termo"`, `gerar.py conferir-asin B0...`, `gerar.py diagnostico [--push]`.

## Servidor

- Pasta `/home/ubuntu/facebuy-site` no servidor Oracle; instalação e atualização com `ferramentas/servidor/instalar.sh` (feitas pela conversa "VPS Oracle" do notebook). Envio ao GitHub por uma chave só deste repositório.
- `local.json` (fora do Git) diz como avisar: `{"telegram": "direto"}` no servidor; no PC, sem o arquivo, os avisos vão pela ponte do NioTheBot.
- Servidor e PC podem publicar: o `publicar` traz antes o que a outra máquina enviou. Para editar à mão no PC, rode `git pull` primeiro.

## Onde fica cada coisa

- `site.json` — nome, endereço publicado (`url`), **ID de associado** (`amazon_tag`) e e-mail de contato.
- `conteudo/posts/*.md` — guias. Regras de escrita em `conteudo/REGRAS-DE-CONTEUDO.md`.
- `conteudo/vitrine.json` — os 3 guias em destaque no alto da página inicial, com data de início (`de`) e fim (`ate`).
- `conteudo/sinonimos.json` — palavras que a busca trata como iguais (ex.: "barra de som" = soundbar).
- `estatico/og/` — imagem que aparece ao compartilhar um link; guia sem imagem própria usa a da categoria (`ferramentas/gerar_imagens.py`).
- `conteudo/achados.json` — achados curtos da página inicial. Com `expira`, o achado sai do site sozinho no dia seguinte.
- `estatico/` — CSS, JS e logotipo.
- `publicar/` — resultado do build; é uma cópia de trabalho do ramo `gh-pages` do repositório https://github.com/FacePalmxDL/facebuy (não apague a pasta `.git` de dentro dela).

## Regras da Amazon que o site já cumpre

- Não mostra preço, estrelas, avaliações nem imagens da Amazon (só permitidos via API oficial).
- Declaração de associado no rodapé de todas as páginas e selo **publi** ao lado de cada link.
- Links com `rel="sponsored nofollow"`; o ID de associado entra sozinho a partir de `site.json`.
- Promoção com prazo sai do ar quando vence (`expira`).
