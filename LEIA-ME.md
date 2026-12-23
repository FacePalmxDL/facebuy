# FaceBuy — site de achados e guias de compra

Site estático de guias de compra e achados, em português simples.
Abra a prévia com `python -X utf8 gerar.py servir` e acesse http://127.0.0.1:8790/.

## Comandos (nesta pasta)

| Comando | O que faz |
|---|---|
| `python -X utf8 gerar.py build` | Gera o site em `publicar/` |
| `python -X utf8 gerar.py verificar` | Confere as regras. Preço escrito no texto e "testei" ou "comprei" inventado param a geração; o resto é aviso |
| `python -X utf8 gerar.py servir` | Gera e abre a prévia local na porta 8790 |
| `python -X utf8 gerar.py publicar` | Gera, confere e envia ao GitHub; o site atualiza em 1 a 2 minutos |
| `python -X utf8 gerar.py achado --asin B0... --titulo "..." --categoria "Games" --comentario "..." [--guia slug] [--cupom COD --expira AAAA-MM-DD] [--destaque]` | Inclui um achado e gera de novo. Com `--expira`, vira promoção na página inicial até essa data |
| `python -X utf8 gerar.py link <slug> [--onde telegram] [--campanha "nome"]` | Mostra o link para divulgar no Telegram, WhatsApp ou Instagram, marcado para a medição saber de onde a visita veio. No lugar do slug vale `inicio`, `achados`, `comparar` e `guias` |
| `python -X utf8 gerar.py mercado-livre <ASIN> "<link>"` | Põe o botão "Ver no Mercado Livre" num achado. Só aparece na página Achados, sem preço |
| `python -X utf8 gerar.py ligar-robo <endereço>` e `desligar-robo` | Põe ou tira do site o botão do robô de avisos do Telegram. Só liga se o robô responder. Falta publicar depois |
| `python -X utf8 gerar.py passagem` | Gera em `passagem/` as páginas que levam do endereço antigo ao novo, para o repositório público quando este for privado. Não publica |
| `python -X utf8 ferramentas/checar_produtos.py --lista` | Nome e endereço de cada produto do site, para conferir à mão no navegador |
| `python -X utf8 ferramentas/checar_produtos.py --visto <slug>` | Anota que os produtos daquele guia foram vistos à venda hoje |

## Rotina editorial (automática)

- Segunda e quinta, 9h: o Hermes do **servidor** escreve um guia novo da pauta (`conteudo/pauta.json`) e manda o resumo no Telegram, mesmo com o PC desligado. Responda **ok** para publicar, peça mudanças ou responda **descarta**. A resposta é tratada lá, seguindo `ferramentas/servidor/RESPOSTAS.md`.
- Domingo, 8h: a conferência dos produtos na Amazon está **pausada desde 22/12/2026**, porque a política do programa de associados não permite abrir a Amazon por robô. O aviso de cada guia novo lista os produtos para conferir à mão; `ferramentas/checar_produtos.py --lista` mostra os links de todos, e `--visto <slug>` anota o dia. Nenhum dos dois abre a Amazon.
- **Para ligar de novo:** em `site.json`, `"amazon_robo": true` (publicar pelo `gerar.py publicar`, para o servidor receber) e, no computador, `hermes cron resume 73faabba33b7`. Sem isso, `gerar.py amazon`, `conferir-asin` e o robô de domingo não abrem a Amazon. Ligado, o programa se apresenta como `Agent/FaceBuy` e desiste quando ela recusa.
- Comandos: `gerar.py pauta`, `gerar.py verificar-rascunho|avisar-rascunho [--obs "..."]|aprovar|descartar <slug>`, `gerar.py canal <slug>` (posta um guia publicado no canal https://t.me/facebuyachados; o `aprovar` já faz isso sozinho), `gerar.py indexnow`, `gerar.py amazon "termo"`, `gerar.py conferir-asin B0...`, `gerar.py diagnostico [--push]`.

## Servidor

- Pasta `~/facebuy-site` no servidor; instalação e atualização com `ferramentas/servidor/instalar.sh`. Envio ao GitHub por uma chave só deste repositório.
- `local.json` (fora do Git) diz como avisar: `{"telegram": "direto"}` no servidor; no PC, sem o arquivo, os avisos vão pela ponte do bot.
- Servidor e PC podem publicar: o `publicar` traz antes o que a outra máquina enviou. Para editar à mão no PC, rode `git pull` primeiro.

## Onde fica cada coisa

- `site.json` — nome, endereço publicado (`url`), endereços que já foram do site (`enderecos_antigos`), **ID de associado** (`amazon_tag`), e-mail de contato (`contato_email`), os contadores (`goatcounter_codigo` e `analytics_id`) e a data da Privacidade (`privacidade_em`: mudou o texto dela, mude a data). E-mail e contadores podem ficar vazios: sem e-mail, a página de contato e o "Avisar um erro" (no rodapé e no fim dos guias) não existem; sem o código do Google, não há aviso de cookies.
- `conteudo/posts/*.md` — guias. Regras de escrita em `conteudo/REGRAS-DE-CONTEUDO.md`.
- `conteudo/vitrine.json` — os 3 guias em destaque no alto da página inicial, com data de início (`de`) e fim (`ate`).
- `conteudo/sinonimos.json` — palavras que a busca trata como iguais (ex.: "barra de som" = soundbar).
- `conteudo/fotos.json` e `estatico/fotos/` — fotos dos produtos, uma por ASIN: só do modelo exato e com permissão escrita (autor, licença e página de origem). Sem foto, o site mostra um desenho no mesmo quadro: o `icone` do produto ou, sem ele, o do guia. O crédito sai sozinho no fim do guia e no rodapé das outras páginas que mostram a foto. No JSON do guia, `foto` diz de qual produto é a foto que aparece no cartão dele.
- `estatico/og/` — imagem que aparece ao compartilhar um link; guia sem imagem própria usa a da categoria (`ferramentas/gerar_imagens.py`).
- `conteudo/achados.json` — achados curtos da página Achados. Com `expira`, ele também aparece na inicial, em "Promoções com data para acabar", e sai do site sozinho no dia seguinte.
- `estatico/` — CSS, JS e logotipo. `medicao.js` só entra nas páginas quando um dos contadores está preenchido.
- `robo/` — o robô de avisos do Telegram, que roda na Cloudflare. Tudo sobre ele está em `robo/LEIA-ME.md`. O site só publica o `novidades.json`, que ele lê; o botão aparece quando `robo_telegram`, no `site.json`, está preenchido.
- `estatico-raiz/` — arquivos que ficam na raiz do site: a verificação do Google (não apagar) e o `_headers`, que diz à Cloudflare quanto tempo o navegador guarda as imagens.
- `publicar/` — resultado do build; é uma cópia de trabalho do ramo `gh-pages` do repositório (não apague a pasta `.git` de dentro dela).

## Trocar o endereço do site

O endereço está em um lugar só: `url`, no `site.json`. Dele saem o endereço oficial de cada página, o mapa do site, o robots, o feed, as imagens de compartilhamento, a página de erro e o nome de quem hospeda, na Privacidade. Os links entre as páginas são relativos e funcionam em qualquer endereço.

1. Em `site.json`, ponha o endereço novo em `url` e o antigo em `enderecos_antigos`. Exemplo: `"url": "https://facebuy.pages.dev"` e `"enderecos_antigos": ["https://facepalmxdl.github.io/facebuy"]`.
2. Rode `gerar.py publicar`. Quem abrir um endereço antigo vai para a mesma página no novo. Se o navegador não obedecer, aparece um aviso com o link.
3. Rode `gerar.py indexnow` e envie o `sitemap.xml` novo no Search Console.

## Os dois contadores

| | GoatCounter | Google Analytics |
|---|---|---|
| Conta quem | Todas as visitas | Só quem tocou em Aceitar |
| Cookies | Não usa | Usa, depois do Aceitar |
| Para que serve | Total de visitas e de cliques em cada loja | Detalhe: de onde veio, o que leu, em que parte da página clicou |
| Campo em `site.json` | `goatcounter_codigo` | `analytics_id` |
| Onde olhar | `https://facebuy.goatcounter.com` | analytics.google.com |

Campo vazio desliga o contador, e o texto da Privacidade muda sozinho. Na prévia do computador (`127.0.0.1`, `localhost`) nenhum dos dois carrega; o aviso aparece, para dar para ver como ficou. O aviso só surge quando a pessoa rola a página.

| No GoatCounter | Quando |
|---|---|
| `Amazon/Kindle Paperwhite` | Toque num botão ou link de loja: loja, barra, produto. A página de onde saiu aparece como origem |
| `busca sem guia/geladeira` | Busca que não achou nada. Só saem palavras da lista de produtos do `medicao.js`; o resto vira "outra coisa" |

| No Google (evento) | Quando | O que vai junto |
|---|---|---|
| `clique_loja` | Toque num botão ou link de loja | `loja`, `produto`, `lugar_pagina` |
| `ler_guia_achado` | "Ler o guia" num achado | `produto` |
| `comparacao_usada` | Troca de modelo na comparação | `produto` |

**O que nunca sai:** o endereço enviado é o da página, e não o que está na barra do navegador, onde pode haver uma busca ou o nome de alguém. Na página de uma busca o Google nem carrega. Do resto do endereço só passam as marcas `utm_` que o `gerar.py link` cria.

**Para as suas próprias visitas não contarem:** abra a Privacidade, toque em "Não contar as minhas visitas neste navegador" e recuse o Google no aviso. Vale para cada navegador e cada aparelho.

No painel do GoatCounter, em Settings, deixe desligada a coleta de visitas individuais ("Individual pageviews"): a Privacidade diz que não há ficha de cada pessoa. No do Google, os dados ficam por 14 meses, e a Privacidade também diz isso: se mudar lá, mude aqui.

## Várias lojas por produto (para mais tarde)

A comparação já aceita: em cada produto, `"lojas": [{"nome": "Loja", "url": "https://..."}]`. A Amazon não entra nessa lista e sai numa linha separada, "Ver também na Amazon", sem dizer quem é mais barata.

## Regras da Amazon que o site já cumpre

- Não mostra preço, estrelas, avaliações nem imagens da Amazon (só permitidos via API oficial).
- Declaração de associado no rodapé de todas as páginas e selo **publi** ao lado de cada link.
- Links com `rel="sponsored nofollow"`; o ID de associado entra sozinho a partir de `site.json`.
- Promoção com prazo sai do ar quando vence (`expira`).
- Não tem histórico nem alerta de preço, e não pede compra para apoiar o site.
