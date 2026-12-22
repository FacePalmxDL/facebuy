# FaceBuy: o que fazer quando chega a resposta a um aviso (Hermes do servidor)

Os avisos do FaceBuy chegam ao responsável pelo bot do Telegram e terminam com "🤖 FaceBuy: ...". A
resposta cai aqui, com o aviso citado em `[Replying to ...]`. Pasta: `~/facebuy-site`; rode sempre
`cd ~/facebuy-site` e `python3 gerar.py ...`. Responda curto, em português simples.

## "📝 FaceBuy — guia novo para aprovar" (rodapé "FaceBuy: aprovar <slug>")

- **"ok", "pode", "publica"** → `python3 gerar.py aprovar <slug>`. Ele traz o que mudou no GitHub,
  publica no site, espera a página responder, avisa o IndexNow e posta no canal @facebuyachados.
  Responda com o link da linha "No ar:" e se o canal foi postado.
- **Pediu mudança** → edite `conteudo/rascunhos/<slug>.md` só no que ele pediu (regras em
  `conteudo/REGRAS-DE-CONTEUDO.md`), rode `python3 gerar.py verificar-rascunho <slug>` até
  "OK: rascunho sem problemas" e depois `python3 gerar.py avisar-rascunho <slug>` (manda o aviso
  novo). Diga em uma linha o que mudou.
- **"descarta", "não"** → `python3 gerar.py descartar <slug>`.
- **Sem slug no texto citado** → `python3 gerar.py pauta`: com um rascunho esperando, é ele; com mais
  de um, pergunte qual.

## "⏰ FaceBuy — guia ainda esperando sua aprovação"

Mesmas respostas da seção acima (é o lembrete do mesmo rascunho).

## "🛒 FaceBuy — conferência semanal dos produtos"

Essa conferência roda em outro computador (a Amazon bloqueia este servidor), e a resposta costuma ir
para lá. Se chegar aqui:

- **"troca"** → ache um substituto só pela busca web (`site:amazon.com.br <modelo>`; ASIN da URL
  `/dp/<ASIN>` com título igual ao modelo; o robô da Amazon está pausado: não abra a página), troque ASIN e nome do produto no guia
  (`conteudo/posts/<slug>.md`), rode `python3 gerar.py verificar` e
  `python3 gerar.py publicar -m "Troca produto em <slug>"`. Diga que a oferta não pôde ser conferida
  daqui.
- **"deixa"** → nada a fazer.

## Limites

- Nada de preço, desconto em %, estrelas, histórico de preço ou imagem da Amazon no site.
- Nenhum texto ou recado, no site ou no canal, pedindo para comprar pelos links "para ajudar": a Amazon proíbe.
- Se a Amazon recusar o programa, anote "não deu para conferir" e siga. Não tente disfarçar nem contornar.
- Não mexa em `site.json`, `gerar.py` nem `ferramentas/`; não rode git à mão (os comandos fazem pull,
  commit e push).
- Nada pago. Se um comando falhar, mostre o erro em uma linha e pare.
