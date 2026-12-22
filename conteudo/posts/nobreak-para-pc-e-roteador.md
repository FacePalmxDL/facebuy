---
{
  "titulo": "Nobreak para PC e roteador: como dimensionar sem errar",
  "slug": "nobreak-para-pc-e-roteador",
  "data": "2026-12-19",
  "categoria": "Casa e Rede",
  "tipo": "guia",
  "resumo": "VA não é watt, onda senoidal importa para fonte PFC ativo e roteador de 12 V dura mais num mini nobreak. Veja como escolher o tamanho certo.",
  "curto": "Nobreak",
  "icone": "bateria",
  "busca": ["queda de luz", "falta de energia", "acabou a luz", "ups", "estabilizador", "filtro de linha", "raio", "chuva", "bateria"],
  "produtos": [
    {"asin": "B0H4S2MGXZ", "nome": "Intelbras EFB 12NET (fonte nobreak 12 V 1,5 A)", "para_quem": "Quem só quer manter roteador ou ONT de 12 V ligados quando a luz cai."},
    {"asin": "B0C9X9Z65V", "nome": "Nobreak SMS Lite 600 VA (entrada bivolt)", "para_quem": "Roteador, modem e PC simples sem fonte PFC ativo, num orçamento de entrada."},
    {"asin": "B0CC9RNZVB", "nome": "Nobreak Intelbras ATTIV Seno 700 VA (bivolt)", "para_quem": "PC de escritório com fonte PFC ativo e consumo total de até 350 W."},
    {"asin": "B0CFG61NFF", "nome": "Nobreak Intelbras Gamer Ultimate 1000 VA (bivolt)", "para_quem": "PC gamer ou console com fonte PFC ativo que precisa de onda senoidal e folga de potência."}
  ]
}
---
Nobreak não é tudo igual, e o número grande na caixa engana. Um modelo de "600 VA" pode entregar só 300 W, e um nobreak de entrada pode desligar o PC justamente na queda de energia. Veja como fazer a conta, que onda escolher e quando um mini nobreak de 12 V resolve melhor.

## Para quem é este guia

- Quem perde trabalho no PC quando a luz pisca.
- Quem quer manter a internet funcionando durante quedas de energia.
- Quem tem PC gamer ou console e não sabe se o nobreak "aguenta".

## VA, watts e fator de potência

O nobreak tem dois números de potência. O **VA** (potência aparente) é o que aparece no nome. O **W** (potência ativa) é o que importa para somar o consumo dos aparelhos. A ponte entre os dois é o fator de potência (FP): **W = VA × FP**.

| Modelo | VA | Fator de potência | Watts |
|---|---|---|---|
| SMS Lite 600 VA | 600 | 0,5 | 300 W |
| Intelbras ATTIV Seno 700 VA | 700 | 0,5 | 350 W |
| Intelbras Gamer Ultimate | 1.000 | 0,7 | 700 W |

Para dimensionar, some o consumo real do que vai nas tomadas com bateria e compare com os **watts** do nobreak, nunca com o VA. Recomendamos deixar folga de 20% a 30%: nobreak trabalhando no limite tem menos autonomia e pode desarmar por sobrecarga num pico.

Um erro comum: a potência da fonte do PC (650 W, 750 W) é o máximo que ela entrega, não o que o computador gasta. Um medidor de consumo de tomada dá uma estimativa bem melhor.

## Autonomia real: minutos, não horas

Autonomia depende da carga. A própria SMS mostra isso na ficha do Lite 600 VA: cerca de 25 minutos com um computador *on board* e um monitor LED de 15,6", e 1h12min com roteador, modem e telefone. Com um PC gamer ligado, o tempo cai bastante.

Por isso, o papel de um nobreak comum no PC é **salvar o trabalho e desligar com calma**, não manter o jogo rodando durante um apagão. Se o que você quer é internet por horas, o caminho é outro (veja abaixo).

## Senoidal pura x senoidal por aproximação

Quando a energia cai, o nobreak passa a gerar a tensão a partir da bateria. Modelos de entrada usam onda **senoidal por aproximação** (também chamada de semissenoidal, retangular PWM ou *stepped*). Modelos melhores geram onda **senoidal**, parecida com a da tomada.

Isso pesa para fontes com **PFC ativo**, comuns em PCs atuais. Uma nota técnica da APC explica que esse tipo de fonte pode puxar um pico de corrente quando o nobreak passa para a bateria e sobrecarregá-lo; nesses casos, a fabricante recomenda nobreak de onda senoidal pura. Nem toda fonte PFC ativo dá problema, mas o risco aparece justamente quando você precisa do nobreak.

Regra prática: PC com fonte PFC ativo (procure "Active PFC" na etiqueta ou na ficha da fonte) pede nobreak senoidal. O que mais olhar na fonte está no guia de [potência e 80 Plus](../fonte-para-pc-potencia-e-80-plus/). A Intelbras indica os modelos ATTIV Seno e Gamer Ultimate para esse tipo de fonte.

## Bivolt, tensão de saída e tomadas

"Bivolt" em nobreak quase sempre quer dizer **entrada** bivolt automática. A **saída** dos três modelos da tabela é de 115 V ou 120 V. Muitas fontes de PC e de roteador aceitam de 100 V a 240 V, mas confira a etiqueta de cada aparelho antes de ligar.

As tomadas seguem o padrão brasileiro NBR 14136. Repare na corrente: plugue de 20 A tem pinos de 4,8 mm e não entra em tomada de 10 A, que tem pinos de 4 mm. O SMS Lite 600 e o ATTIV Seno 700 têm quatro tomadas; o Gamer Ultimate tem seis, todas de 10 A.

## Bateria: troca a cada poucos anos

A maioria dos nobreaks domésticos usa bateria selada de chumbo-ácido (VRLA). A Intelbras estima a vida útil entre 3 e 5 anos a partir da fabricação, variando com uso, armazenamento e ambiente. A recomendação da fabricante é testar a cada seis meses: desligar o nobreak da tomada e ver se a autonomia ainda atende.

Na hora da troca, respeite a tensão e a capacidade originais. O ATTIV Seno 700 usa uma bateria de 12 V 7 Ah; o Gamer Ultimate usa duas de 12 V 7 Ah. Quando a bateria se esgota, normalmente basta trocá-la, não o nobreak inteiro.

## Roteador e ONT: mini nobreak de 12 V

Roteador e ONT (o aparelho de fibra da operadora) consomem pouco, e muitos funcionam com fonte de 12 V. Para eles, um **mini nobreak DC** costuma fazer mais sentido que um nobreak de tomada: ele substitui a fonte original e alimenta o aparelho direto em corrente contínua, sem converter a bateria para 115 V e depois de volta para 12 V.

A Intelbras EFB 12NET é um exemplo: entrada bivolt automática, saída de 12 V com até 1,5 A (18 W), dois conectores P4 e bateria de lítio interna. A Intelbras estima até 4 horas de autonomia, variando conforme o aparelho ligado. Atenção a um detalhe da ficha: as duas saídas **dividem** os 1,5 A. Se a ONT pede 1 A e o roteador mais 1 A, a soma passa do limite.

Antes de comprar qualquer mini nobreak, confira na fonte original a tensão, a corrente, o tamanho do conector e a polaridade. E lembre que ele mantém só os equipamentos da sua casa: se a queda de energia derrubar equipamentos da operadora na rua, a internet cai do mesmo jeito. E, se o problema é sinal fraco mesmo com luz, o caminho é o guia de [Wi-Fi e mesh](../roteador-wifi-6-ou-mesh/).

## Filtro de linha, DPS e nobreak

- **Régua comum** só multiplica tomadas.
- **Filtro de linha** de qualidade tem componentes contra ruído e pequenos surtos, mas não segura falta de energia.
- **DPS** (dispositivo de proteção contra surtos) instalado no quadro de distribuição protege a instalação contra surtos maiores, como os induzidos por raios. A instalação é serviço para eletricista.

O nobreak não substitui o DPS. O cenário ideal tem as duas coisas: DPS no quadro e nobreak no equipamento crítico.

## Recomendação por perfil

**Só internet (roteador e ONT de 12 V):** mini nobreak DC, com a soma das correntes dentro do limite.

[[produto:B0H4S2MGXZ]]

**Roteador, modem e um PC simples sem PFC ativo:** um nobreak de entrada com onda aproximada dá conta.

[[produto:B0C9X9Z65V]]

**PC de escritório com fonte PFC ativo:** onda senoidal e watts sobrando para PC e monitor.

[[produto:B0CC9RNZVB]]

**PC gamer ou console:** onda senoidal e mais potência. O Gamer Ultimate entrega 700 W e tem fator de potência 0,7.

[[produto:B0CFG61NFF]]

## Perguntas rápidas

**Nobreak de 600 VA aguenta PC gamer?** Faça a conta em watts: 600 VA com fator 0,5 são só 300 W, e o modelo de entrada tem onda aproximada. Para PC gamer, olhe modelos senoidais com mais watts.

**Posso ligar o roteador no mesmo nobreak do PC?** Pode, ele consome pouco. Mas, se a ideia é ter internet por horas, um mini nobreak dedicado dura mais porque não divide a bateria com o computador.

**Nobreak protege contra raio?** Não por completo. Para surtos maiores, o caminho é DPS no quadro.

## Fontes

- [SMS — Nobreak SMS Lite 600 VA: ficha técnica e tabela de autonomia](https://www.sms.com.br/produtos/detalhe/nobreaks-ups-1/line-interactive/nobreak-sms-lite-600-va/)
- [Intelbras — Manual do nobreak ATTIV SENO 700 VA](https://backend.intelbras.com/sites/default/files/2026-01/Manual_ATTIV_SENO_700VA_01-26_site.pdf)
- [Intelbras — Datasheet do Nobreak Gamer ULTIMATE](https://backend.intelbras.com/sites/default/files/2023-08/Nobreak%20Gamer%20ULTIMATE%20-%20Datasheet%20%281%29.pdf)
- [Intelbras — Datasheet da fonte nobreak EFB 12NET](https://backend.intelbras.com/sites/default/files/2026-02/EFB%2012NET%20-%20Datasheet%208.pdf)
- [APC (Schneider Electric) — Application Note 147: nobreaks para cargas com PFC ativo](https://download.se.com/files?p_Doc_Ref=SPD_RMUZ-7DTKRC_EN)
- [Intelbras — Bateria de nobreak: quando trocar e como preservar](https://www.intelbras.com/pt-br/blog/quando-trocar-a-bateria-do-nobreak/)
