---
{
  "titulo": "Wi-Fi 6, Wi-Fi 7 ou mesh: o que comprar para a sua casa",
  "slug": "roteador-wifi-6-ou-mesh",
  "data": "2026-12-19",
  "categoria": "Casa e Rede",
  "tipo": "guia",
  "resumo": "Quando o roteador da operadora basta, o que muda de verdade no Wi-Fi 6, 6E e 7, e quando um kit mesh com cabo resolve a casa toda.",
  "curto": "Wi-Fi em casa",
  "icone": "wifi",
  "busca": ["roteador", "internet lenta", "repetidor de sinal", "wifi não chega no quarto", "rede", "fibra", "modem", "tp-link", "deco"],
  "produtos": [
    {"asin": "B0G4NDB2P4", "nome": "Mercusys MR80X V4 (Wi-Fi 6 AX3000)", "para_quem": "Apartamento ou casa pequena que quer trocar um roteador antigo por Wi-Fi 6 com portas gigabit."},
    {"asin": "B0D4ZLWZBW", "nome": "TP-Link Deco X50 (kit com 2 unidades)", "para_quem": "Casa grande, sobrado ou paredes grossas, de preferência com cabo de rede entre os pontos."},
    {"asin": "B0D3619JX7", "nome": "TP-Link Archer BE550 (Wi-Fi 7 tri-band)", "para_quem": "Plano acima de 1 Gbps, aparelhos Wi-Fi 7 e rede local pesada, como NAS ou PC com placa de 2,5 Gbps."}
  ]
}
---
Antes de gastar com roteador novo, descubra onde está o gargalo. Muitas vezes o problema não é o padrão do Wi-Fi, e sim o lugar do aparelho, paredes no caminho ou dois roteadores disputando a mesma casa.

## Quando o roteador da operadora basta

Se você mora num apartamento pequeno, o sinal chega bem em todos os cômodos e a velocidade perto do roteador bate com o plano, provavelmente não precisa comprar nada.

Faça um teste simples: meça a velocidade com o celular ao lado do roteador e depois no cômodo mais distante.

- **Só cai longe do roteador:** o problema é cobertura. Um segundo ponto de acesso (mesh) resolve mais do que um roteador "mais forte" no mesmo lugar.
- **Já é ruim ao lado do roteador:** confira o plano, os cabos e o próprio aparelho antes de culpar o Wi-Fi.
- **Roteador antigo com portas de 100 Mbps:** a porta segura a conexão em 100 Mbps, abaixo até de um plano de 300 mega. Aqui a troca faz diferença.

## Wi-Fi 6, 6E e 7: o que muda de verdade

- **Wi-Fi 6 (802.11ax):** usa 2,4 GHz e 5 GHz. Traz OFDMA, MU-MIMO e BSS Color, que ajudam quando há muitos aparelhos e muitas redes vizinhas. Canais de 160 MHz aumentam a velocidade em 5 GHz.
- **Wi-Fi 6E:** é o Wi-Fi 6 estendido para a faixa de 6 GHz, menos congestionada, porém com alcance menor através de paredes.
- **Wi-Fi 7 (802.11be):** a Wi-Fi Alliance destaca canais de 320 MHz (onde a faixa de 6 GHz é liberada), a Multi-Link Operation (MLO), que usa mais de uma banda ao mesmo tempo, e a modulação 4K-QAM, com cerca de 20% mais taxa que o 1024-QAM do Wi-Fi 6.

Dois cuidados antes de pagar por isso:

1. **Os recursos dependem do outro lado.** Celular, TV ou notebook só aproveitam Wi-Fi 7 se também forem Wi-Fi 7. Os fabricantes deixam esse aviso nas fichas técnicas.
2. **Nem todo Wi-Fi 7 tem 6 GHz.** A TP-Link informa que o canal de 320 MHz só existe na banda de 6 GHz. Um roteador Wi-Fi 7 *dual band* (2,4 e 5 GHz) não tem esse recurso. Para ter os 320 MHz, procure modelo com 6 GHz.

### E a faixa de 6 GHz no Brasil?

Em agosto de 2026, a Anatel decidiu restringir o Wi-Fi à parte inferior da faixa de 6 GHz, de 5.925 MHz a 6.425 MHz. A parte superior, até 7.125 MHz, será preparada para redes móveis. A exigência para os equipamentos é obrigatória a partir de 1º de março de 2027. Na prática, o 6 GHz continua disponível para Wi-Fi 6E e 7, mas com menos espaço para canais largos do que antes.

## Mesh: quando vale e por que o cabo faz diferença

Mesh é um conjunto de pontos que forma uma rede só, com o mesmo nome e senha. Faz sentido em sobrado, casa com paredes de concreto, corredores longos ou área externa.

O que mais pesa é o **backhaul**, a ligação entre os pontos. Sem cabo, parte do próprio Wi-Fi é usada para os pontos conversarem. Com cabo de rede entre eles (backhaul Ethernet), a conexão fica mais rápida e estável, e no Deco ela é opcional e funciona junto com o sem fio. Se a casa já tem pontos de rede nos cômodos, aproveite.

Sem cabo, posicione o satélite no meio do caminho entre o ponto principal e a área sem sinal, e não dentro da área sem sinal, onde ele mesmo receberia sinal fraco.

Roteadores comuns também podem crescer depois. O Mercusys MR80X e o Archer BE550 são compatíveis com EasyMesh, que monta a malha com outros aparelhos do padrão. A TP-Link avisa que podem ocorrer falhas entre firmwares de fabricantes diferentes; o mais seguro é ficar na mesma marca.

## Modo bridge com a ONT da operadora

Na fibra, a operadora instala uma ONT que muitas vezes também é roteador e Wi-Fi. Se você liga um roteador ou mesh atrás dela sem mudar nada, os dois fazem a tradução de endereços: é o **NAT duplo**, que segundo a TP-Link pode causar falhas de conexão e perda de desempenho.

Há duas saídas:

1. **ONT em modo bridge:** a ONT só converte o sinal da fibra e o seu roteador faz todo o resto. Em geral é preciso pedir ao suporte da operadora e configurar no roteador os dados da conexão (como o login PPPoE, quando for o caso). Nem toda operadora libera.
2. **Seu roteador em modo ponto de acesso:** a ONT continua roteando e o equipamento novo só distribui o Wi-Fi. Os três modelos deste guia têm esse modo.

Em qualquer caso, a TP-Link recomenda desligar o Wi-Fi do aparelho da operadora e usar só a rede nova, para reduzir interferência.

## Portas: gigabit ou 2,5G

A porta WAN limita a internet que entra no roteador. Porta gigabit atende planos de até 1 Gbps, com uma pequena perda natural. Para plano acima disso, é preciso porta WAN de 2,5 Gbps e, para aproveitar no cabo, placa de rede compatível no computador. As portas LAN contam para a rede interna: copiar arquivos de um NAS, por exemplo.

## Posicionamento: o upgrade que não custa nada

- Centro da casa, nunca num canto ou encostado em parede externa.
- No alto, em prateleira ou rack aberto, não no chão nem dentro de armário.
- Longe do micro-ondas, que trabalha na mesma faixa de 2,4 GHz, e de móveis e superfícies de metal.
- Antenas na posição indicada no manual.

## Recomendação por perfil

**Apartamento ou casa pequena, plano de até 1 Gbps:** um roteador Wi-Fi 6 AX3000 com portas gigabit. O Mercusys MR80X tem 1 porta WAN e 3 LAN gigabit, canal de 160 MHz, quatro antenas externas e modos roteador e ponto de acesso.

[[produto:B0G4NDB2P4]]

**Casa grande, sobrado ou paredes grossas:** kit mesh. O Deco X50 é Wi-Fi 6 AX3000, tem 3 portas gigabit por unidade (com detecção automática de WAN/LAN) e aceita backhaul por cabo.

[[produto:B0D4ZLWZBW]]

**Plano acima de 1 Gbps ou rede local pesada:** Wi-Fi 7 com 6 GHz e portas 2,5G. O Archer BE550 é tri-band (2,4, 5 e 6 GHz), tem 1 porta WAN e 4 LAN de 2,5 Gbps, MLO, canal de 320 MHz e USB 3.0.

[[produto:B0D3619JX7]]

## Perguntas rápidas

**Vale comprar Wi-Fi 7 se meu celular é Wi-Fi 6?** Ele vai funcionar, mas continua usando Wi-Fi 6. O ganho imediato vem das portas 2,5G e da preparação para aparelhos futuros.

**Mesh deixa a internet mais rápida?** Só se o problema for cobertura. Se o plano é lento, nenhum roteador acelera a conexão da operadora.

**Preciso de 6 GHz?** Ajuda em prédios com muitas redes em 5 GHz e com aparelhos compatíveis perto do roteador. Para cobrir cômodos distantes, 5 GHz e um bom posicionamento ainda pesam mais.

**Dá para manter o Wi-Fi quando a luz cai?** Dá, com um mini nobreak de 12 V no roteador e na ONT. Explicamos a conta no guia de [nobreak para PC e roteador](../nobreak-para-pc-e-roteador/).

## Fontes

- [Wi-Fi Alliance — Wi-Fi CERTIFIED 7 (recursos do Wi-Fi 7)](https://www.wi-fi.org/news-events/newsroom/wi-fi-alliance-introduces-wi-fi-certified-7)
- [Tele.Síntese — Anatel restringe Wi-Fi à porção inferior dos 6 GHz a partir de 2027](https://telesintese.com.br/anatel-restringe-wi-fi-a-porcao-inferior-dos-6-ghz-a-partir-de-2027/)
- [TP-Link Brasil — O Deco funciona com um roteador já existente? (modo bridge e NAT duplo)](https://www.tp-link.com/br/support/faq/1432/)
- [Mercusys Brasil — MR80X V3/V4: especificações](https://www.mercusys.com.br/product/wifi-router/mr80x/v4/)
- [TP-Link Brasil — Deco X50: especificações](https://www.tp-link.com/br/home-networking/deco/deco-x50/)
- [TP-Link Brasil — Archer BE550: especificações](https://www.tp-link.com/br/home-networking/wifi-router/archer-be550/)
