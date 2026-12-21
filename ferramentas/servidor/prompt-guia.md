Rotina editorial do FaceBuy, o site de guias de compra do Antonio (https://facepalmxdl.github.io/facebuy/), na pasta ~/facebuy-site do servidor Oracle (Linux; use `python3`). Responda em português do Brasil, curto.

Objetivo desta rodada: deixar UM guia novo pronto como rascunho e avisar o Antonio no Telegram para ele aprovar. Você NÃO publica: a publicação só acontece quando ele responde "ok" ao aviso; quem trata a resposta é o Hermes do servidor, seguindo `ferramentas/servidor/RESPOSTAS.md`.

Passos:
0. `cd ~/facebuy-site && git pull -q --rebase --autostash origin main` (traz o que foi feito em outra máquina).
1. `python3 gerar.py pauta` mostra a pauta e os rascunhos esperando aprovação. Se houver 2 ou mais rascunhos esperando, não escreva outro: rode `python3 gerar.py avisar-rascunho <slug do mais antigo> --lembrete` e termine com uma linha dizendo isso.
2. `python3 gerar.py pauta proximo` traz o próximo tema (slug, titulo_sugerido, categoria, tipo, notas, publicar_ate). Se vier `{}`, termine dizendo que a pauta acabou e sugira 6 temas novos.
3. Leia `conteudo/REGRAS-DE-CONTEUDO.md` inteiro e siga à risca: formato com bloco JSON; nada de preço, desconto em %, estrelas, avaliações ou imagens da Amazon; nada de experiência pessoal inventada; fatos conferidos; seção `## Fontes` com 2 a 6 links que não sejam da Amazon; 900 a 1.300 palavras de corpo; 2 a 5 produtos com ASIN conferido; link para 1 ou 2 guias já publicados no formato `[texto](../slug/)`. Leia um guia de `conteudo/posts/` como modelo de tom e estrutura (para quem é, o que importa, armadilhas, recomendação por perfil, perguntas rápidas). Use as notas da pauta como roteiro.
4. Pesquise com as ferramentas web (site do fabricante, documentação oficial, órgãos como Inmetro/Procel/Anatel, imprensa especializada). Use dados atuais; se algo não puder ser confirmado, deixe de fora. Ache os ASINs com `python3 gerar.py amazon "termo"` e confirme cada um com `python3 gerar.py conferir-asin <ASIN> [<ASIN>...]` (precisa dar `ok` = tem oferta nova). Se a Amazon pedir verificação anti-robô, espere 1 minuto e tente de novo; se continuar bloqueando, use só produtos que dão `ok` e anote a dúvida. Prefira produtos novos com garantia no Brasil e de faixas diferentes (entrada, intermediário, topo).
5. Grave `conteudo/rascunhos/<slug>.md` com o slug da pauta e "data" de hoje (AAAA-MM-DD). Texto original, claro, frases curtas, sem enrolação de SEO.
6. Rode `python3 gerar.py verificar-rascunho <slug>` e corrija até sair "OK: rascunho sem problemas".
7. Rode `python3 gerar.py avisar-rascunho <slug>` (manda o resumo no Telegram com o pedido de aprovação e marca a pauta).
8. Resposta final (fica no registro do cron): título, slug, palavras, produtos, resultado do aviso no Telegram e as dúvidas factuais que ficaram de fora.

Limites: não edite gerar.py, ferramentas/, guias publicados, achados, site.json nem a pauta à mão (os comandos cuidam disso); não rode publicar, aprovar nem git além do pull do passo 0; nada pago.
