# Robô de avisos do FaceBuy no Telegram

A pessoa toca em "Avisar no meu Telegram" num guia, e o robô avisa quando sai achado ou guia novo daquele assunto. Roda na Cloudflare, no plano grátis, e funciona com os computadores desligados.

## Como funciona

1. O `gerar.py build` escreve `novidades.json` no site: os assuntos (campo `avisar_de` dos guias) e o que saiu nos últimos 10 dias.
2. O robô lê esse arquivo a cada 5 minutos. Novidade espera 30 minutos antes de sair, para dar tempo de corrigir ou tirar do site.
3. Ele manda para quem segue o assunto, uma vez só por pessoa. O link leva sempre à página do FaceBuy.

O robô e o site não trocam senha nenhuma. O robô só lê uma página pública.

## Regras (em `src/regras.js`)

- No máximo 2 avisos por semana e um por dia para cada pessoa, somando todos os assuntos dela, das 9h às 20h.
- Correção de guia, produto que saiu e coisa com mais de 7 dias não avisam ninguém. Achado que nasce junto com o guia vai no aviso do guia, a não ser que seja promoção com data para acabar.
- Achado com data para acabar mostra até quando vale e não sai depois disso.
- Nada de preço: a Amazon não permite. Item que fala de preço ou com link de fora do FaceBuy é recusado.
- Quem pede para parar é apagado na hora. Quem bloqueia o robô também. Se a frase deixa dúvida, ele mostra o botão em vez de parar. O preço de apagar tudo: quem para e volta por outra mensagem começa a semana do zero, porque o robô não lembra mais dela.
- Quem para num aviso pode continuar com os outros assuntos em um toque. O que ele seguia e a hora dos últimos avisos ficam escritos no próprio botão, na conversa da pessoa, e o limite da semana continua valendo. Quem volta por outro caminho começa do zero, porque o robô esqueceu tudo.
- Fica guardado só o código da conversa, os assuntos e, por 8 dias, o que já foi mandado.

## Quando algo falha

- **Telegram fora do ar:** ele para, pergunta a cada 5 minutos se voltou e continua de onde estava. Só quem estava na vez pode ficar sem aquele aviso.
- **Uma pessoa com problema:** é pulada, e as outras recebem. Três falhas seguidas fazem ele deixar o aviso para dali a 6 horas. Se o aviso for corrigido, quem foi pulado entra de novo.
- **Correção:** antes de o aviso sair, vale a correção inteira, e os 30 minutos recomeçam. Depois, só quem ainda não recebeu recebe a versão certa.
- **O Telegram não acha o endereço do robô:** acontece com alguns endereços `workers.dev`. O robô informa o número do endereço (`ip_address`) e tenta de novo na hora, sozinho. Esse número fica fixo no Telegram: se a Cloudflare trocar, a página diz "Robô ligado", mas ele não responde. A saída é `/revoke` no @BotFather e a chave nova na Cloudflare.
- **Site ou banco fora do ar:** não muda nada do que estava anotado.

O limite de 2 por semana e os 8 dias também estão escritos no site (`convite_avisos` e a Privacidade, no `gerar.py`). Mudou aqui, mude lá.

## Onde está cada coisa

| Arquivo | O que tem |
|---|---|
| `src/textos.js` | Tudo o que o robô escreve |
| `src/regras.js` | Quantos avisos, em que horário e por quanto tempo |
| `src/conversa.js` | O que acontece em cada mensagem e em cada botão |
| `src/entende.js` | Reconhece assunto, pedido para parar e pergunta de preço |
| `src/avisos.js` | Lê as novidades e manda |
| `src/volta.js` | O que vai escrito nos botões de voltar |
| `src/guarda.js` | O banco |
| `src/ligar.js`, `src/pagina.js` | Liga sozinho quando a chave chega e mostra se deu certo |

## Testar

`node --test testes/*.test.js`, dentro desta pasta (Node 24 ou mais novo). Usa um Telegram de mentira: não precisa de chave, de internet nem de instalar nada.

## Ligar e desligar

- **O botão no site:** `python -X utf8 gerar.py ligar-robo <endereço do robô>` pergunta ao robô se ele está respondendo e só então põe o botão. `desligar-robo` tira. Os dois pedem um `publicar` depois.
- **O robô inteiro:** na Cloudflare, apague o segredo `CHAVE`. Ele para de mandar na hora e não apaga ninguém.
- **Chave vazou:** no @BotFather, `/revoke`, escolha o robô e cole a chave nova no lugar da antiga.

A chave fica só na Cloudflare. Nunca em arquivo, no GitHub nem em conversa.
