---
{
  "titulo": "Nobreak para PC e roteador: como dimensionar sem errar",
  "slug": "nobreak-para-pc-e-roteador",
  "data": "2026-12-19",
  "atualizado": "2026-12-22",
  "categoria": "Casa e Rede",
  "tambem_em": ["Celular e Energia"],
  "tipo": "guia",
  "resumo": "O número grande da caixa é VA, e o que você precisa somar são os watts. Veja a conta e o que segura só a internet.",
  "curto": "Nobreak",
  "icone": "bateria",
  "titulo_google": "Nobreak para PC e roteador: como escolher o tamanho",
  "descricao_google": "VA não é watt, fonte com PFC ativo pede onda senoidal e o roteador de 12 V pode ter um mini nobreak só dele. A conta explicada e quatro modelos.",
  "avisar_de": "nobreak",
  "principais": ["nobreak", "falta de luz", "estabilizador", "internet quando falta luz"],
  "busca": ["queda de luz", "falta de energia", "acabou a luz", "ups", "estabilizador", "filtro de linha", "raio", "chuva", "bateria", "internet cai"],
  "conferido": "2026-12-20",
  "fontes_conferidas": "2026-12-22",
  "comparar": "Nobreaks",
  "na_duvida": "O que não pode desligar? Só a internet: mini nobreak de 12 V. O PC: some os watts antes de escolher.",
  "produtos": [
    {"asin": "B0H4S2MGXZ", "fonte": "https://backend.intelbras.com/sites/default/files/2026-02/EFB%2012NET%20-%20Datasheet%208.pdf",
     "nome": "Intelbras EFB 12NET (fonte nobreak 12 V 1,5 A)", "nome_curto": "Intelbras EFB 12NET",
     "perfil": "Para manter a internet ligada",
     "porque": "Vai no lugar da fonte do roteador e do aparelho de fibra de 12 V.",
     "ficha": {"Potência": "18 W (12 V, até 1,5 A)", "Onda na bateria": "Não se aplica: a saída é de 12 V", "Saídas": "2 conectores P4", "PC com fonte PFC ativo": "Não serve para PC", "Autonomia informada": "Até 4 h, com aparelhos de baixo consumo"}},
    {"asin": "B0C9X9Z65V", "fonte": "https://www.sms.com.br/produtos/detalhe/nobreaks-ups-1/line-interactive/nobreak-sms-lite-600-va/",
     "nome": "Nobreak SMS Lite 600 VA (entrada bivolt)", "nome_curto": "SMS Lite 600 VA",
     "perfil": "Para roteador e PC simples",
     "porque": "Segura roteador, modem e um PC simples, até 300 W no total.",
     "ficha": {"Potência": "300 W (600 VA)", "Onda na bateria": "Senoidal por aproximação", "Saídas": "4 tomadas", "PC com fonte PFC ativo": "Não use: o manual proíbe", "Autonomia informada": "25 min com PC simples e monitor; 1h12 com roteador, modem e telefone"}},
    {"asin": "B0CC9RNZVB", "fonte": "https://backend.intelbras.com/sites/default/files/2023-12/ATTIV%20SENO%20700%20VA%20BI%20-%20Datasheet.pdf",
     "icone": "torre", "nome": "Nobreak Intelbras ATTIV Seno 700 VA (bivolt)", "nome_curto": "Intelbras ATTIV Seno 700 VA",
     "perfil": "Para PC de escritório",
     "porque": "Onda senoidal, que o SMS Lite não tem. PC e monitor precisam caber em 350 W.",
     "ficha": {"Potência": "350 W (700 VA)", "Onda na bateria": "Senoidal", "Saídas": "4 tomadas", "PC com fonte PFC ativo": "Indicado pela marca, mas algumas fontes podem não combinar", "Autonomia informada": "Depende do que está ligado"}},
    {"asin": "B0CFG61NFF", "fonte": "https://backend.intelbras.com/sites/default/files/2023-08/Nobreak%20Gamer%20ULTIMATE%20-%20Datasheet%20%281%29.pdf",
     "icone": "torre", "nome": "Nobreak Intelbras Gamer Ultimate 1000 VA (bivolt)", "nome_curto": "Intelbras Gamer Ultimate",
     "perfil": "Para PC gamer ou console",
     "porque": "O dobro dos watts do ATTIV Seno, também com onda senoidal, e seis tomadas.",
     "ficha": {"Potência": "700 W (1.000 VA)", "Onda na bateria": "Senoidal", "Saídas": "6 tomadas de 10 A", "PC com fonte PFC ativo": "Indicado pela marca, mas algumas fontes podem não combinar", "Autonomia informada": "Depende do que está ligado"}}
  ]
}
---
Um nobreak de "600 VA" pode entregar só 300 W. E um modelo de entrada pode desligar o seu PC bem na hora em que a luz cai, que é quando ele devia trabalhar. Os dois tropeços se evitam com uma conta de somar e uma olhada na etiqueta da fonte.

Se o que você quer é internet durante o apagão, pule para o mini nobreak de 12 V. É outro tipo de aparelho, feito para o roteador e a fibra.

## A conta: use os watts, esqueça o VA

O nobreak tem dois números. O VA (potência aparente) aparece no nome do produto. O W (potência ativa) é o que interessa para somar os aparelhos. Um vira o outro pelo fator de potência: **W = VA × fator**.

| Modelo | VA | Fator de potência | Watts |
|---|---|---|---|
| SMS Lite 600 VA | 600 | 0,5 | 300 W |
| Intelbras ATTIV Seno 700 VA | 700 | 0,5 | 350 W |
| Intelbras Gamer Ultimate | 1.000 | 0,7 | 700 W |

Some o consumo real do que vai nas tomadas com bateria e compare com os watts. Deixe folga de 20% a 30%, porque nobreak no limite dura menos e pode desarmar num pico.

Cuidado com um engano comum aqui. Os 650 W ou 750 W da fonte do PC são o máximo que ela entrega. O computador costuma gastar bem menos. Um medidor de consumo de tomada dá um número bem mais próximo do real.

## Quanto tempo dura

Minutos, no caso do PC. A ficha do SMS Lite 600 VA é clara: cerca de 25 minutos com um computador *on board* e um monitor LED de 15,6", e 1h12min com roteador, modem e telefone. Com PC gamer o tempo cai bastante.

Então pense no nobreak do PC como o tempo de salvar o trabalho e desligar com calma. Jogar durante o apagão não é para ele.

## Por que alguns PCs desligam mesmo com nobreak

Quando a energia cai, o aparelho passa a fabricar a tensão a partir da bateria. Os de entrada fazem isso com onda senoidal por aproximação (também chamada de semissenoidal, retangular PWM ou *stepped*). Os melhores geram onda senoidal, parecida com a da tomada.

A diferença pesa em fonte com **PFC ativo**, comum nos PCs de hoje. Uma nota técnica da APC explica que ela pode puxar um pico de corrente na passagem para a bateria e sobrecarregar o nobreak. A fabricante recomenda, nesses casos, onda senoidal pura. Nem toda fonte assim dá problema, mas, quando dá, é bem no meio da queda de luz.

Procure "Active PFC" na etiqueta ou na ficha da fonte. Achou? Compre nobreak senoidal. A Intelbras indica o ATTIV Seno e o Gamer Ultimate para esse tipo de fonte, com um aviso: algumas podem não combinar. O guia de [potência e 80 Plus](../fonte-para-pc-potencia-e-80-plus/) mostra o que mais olhar na sua.

## Para a internet: mini nobreak de 12 V

Roteador e ONT (o aparelho de fibra da operadora) gastam pouco, e muitos trabalham com 12 V. Um mini nobreak entra no lugar da fonte original e alimenta o aparelho direto, sem transformar a bateria em 115 V para depois voltar a 12.

O Intelbras EFB 12NET tem entrada bivolt automática, bateria de lítio e dois conectores P4, com saída de 12 V e até 1,5 A (18 W). A fabricante estima até 4 horas, conforme o que estiver ligado. Um detalhe da ficha passa batido: as duas saídas **dividem** os 1,5 A. Se a ONT pede 1 A e o roteador mais 1 A, não dá.

Antes de comprar, olhe na fonte original a tensão, a corrente, o tamanho do conector e a polaridade. E saiba o limite: se a queda de luz derrubar os equipamentos da operadora na rua, a internet cai do mesmo jeito.

Já sinal fraco com a luz acesa é outro problema, e a resposta está no guia de [Wi-Fi e mesh](../roteador-wifi-6-ou-mesh/).

## Tensão, tomada e bateria

"Bivolt" em nobreak quase sempre fala da entrada. A saída dos três modelos da tabela é de 115 V ou 120 V. Muita fonte de PC e de roteador aceita de 100 a 240 V, mas confira a etiqueta de cada aparelho.

As tomadas seguem o padrão brasileiro NBR 14136. Plugue de 20 A tem pino de 4,8 mm e não entra em tomada de 10 A, feita para pino de 4 mm. O Gamer Ultimate tem seis tomadas, todas de 10 A; o SMS Lite e o ATTIV Seno têm quatro.

A bateria perde força com o tempo e precisa ser trocada. De vez em quando, desligue o nobreak da tomada e veja se os minutos ainda servem. Não abra a tampa: os manuais da Intelbras e da SMS pedem técnico qualificado para a troca. O ATTIV Seno 700 usa uma bateria de 12 V 7 Ah; o Gamer Ultimate, duas.

## E contra raio?

Aí o nobreak sozinho não resolve. Quem protege a casa de surtos grandes, como os que os raios provocam, é o DPS (dispositivo de proteção contra surtos), instalado no quadro de luz por um eletricista. O ideal é ter os dois: DPS no quadro e nobreak no que não pode desligar.

Filtro de linha bom segura ruído e surto pequeno, mas não falta de energia. Régua comum só multiplica tomada.

## Qual levar

As 4 horas do [Intelbras EFB 12NET](amazon:B0H4S2MGXZ) valem para carga leve. Pela bateria da ficha, a nossa conta dá perto disso com uns 7 W ligados e menos de duas horas com os 18 W cheios. Some as correntes das duas fontes antes de comprar.

Antes do [SMS Lite 600 VA](amazon:B0C9X9Z65V), leia a etiqueta da fonte do computador. Se tiver PFC ativo, o manual manda não ligar.

O [ATTIV Seno 700 VA](amazon:B0CC9RNZVB) e o [Gamer Ultimate](amazon:B0CFG61NFF) resolvem o mesmo problema em tamanhos diferentes. A Intelbras chama os 350 W e os 700 W de potência de pico, então não planeje usar tudo. E teste no dia em que chegar: ligue o PC, tire o nobreak da parede e veja se ele aguenta, enquanto ainda dá para devolver.

## Perguntas rápidas

**Nobreak de 600 VA aguenta PC gamer?** Difícil. Com fator 0,5 são só 300 W, e o modelo de entrada ainda tem onda aproximada. Procure um senoidal com mais watts.

**Posso ligar o roteador no mesmo nobreak do PC?** Pode, ele consome pouco. Só que o PC ligado gasta a bateria dos dois. Para ficar online depois de desligar o computador, a SMS informa 1h12 com roteador, modem e telefone no Lite 600, e a Intelbras fala em até 4 horas no EFB 12NET.

## Fontes

- [SMS — Nobreak SMS Lite 600 VA: ficha técnica e tabela de autonomia](https://www.sms.com.br/produtos/detalhe/nobreaks-ups-1/line-interactive/nobreak-sms-lite-600-va/)
- [SMS — Manual e catálogo do Lite 600 VA](https://www.sms.com.br/suporte/downloads/produto?produto=842)
- [Intelbras — Datasheet do ATTIV SENO 700 VA](https://backend.intelbras.com/sites/default/files/2023-12/ATTIV%20SENO%20700%20VA%20BI%20-%20Datasheet.pdf)
- [Intelbras — Manual do nobreak ATTIV SENO 700 VA](https://backend.intelbras.com/sites/default/files/2026-01/Manual_ATTIV_SENO_700VA_01-26_site.pdf)
- [Intelbras — Datasheet do Nobreak Gamer ULTIMATE](https://backend.intelbras.com/sites/default/files/2023-08/Nobreak%20Gamer%20ULTIMATE%20-%20Datasheet%20%281%29.pdf)
- [Intelbras — Manual do Nobreak Gamer Ultimate](https://backend.intelbras.com/sites/default/files/2023-08/Manual_Ultimate_02-23_site.pdf)
- [Intelbras — Datasheet da fonte nobreak EFB 12NET](https://backend.intelbras.com/sites/default/files/2026-02/EFB%2012NET%20-%20Datasheet%208.pdf)
- [APC (Schneider Electric) — Application Note 147: nobreaks para cargas com PFC ativo](https://download.se.com/files?p_Doc_Ref=SPD_RMUZ-7DTKRC_EN)
