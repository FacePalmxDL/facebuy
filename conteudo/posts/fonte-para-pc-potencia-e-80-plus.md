---
{
  "titulo": "Fonte de PC: potência certa e o que o 80 Plus quer dizer",
  "slug": "fonte-para-pc-potencia-e-80-plus",
  "data": "2026-12-19",
  "categoria": "PC e Hardware",
  "tipo": "guia",
  "resumo": "Como calcular o consumo do PC, quanta margem deixar, o que mudam o ATX 3.1 e o 12V-2x6, o que 80 Plus e Cybenetics medem e um exemplo com RTX 3080.",
  "icone": "raio",
  "busca": ["fonte de alimentação", "watts", "rtx", "montar pc", "pc gamer", "psu", "computador"],
  "produtos": [
    {"asin": "B0DPR6X7JX", "nome": "Corsair RM750e (2025) 750 W", "para_quem": "Quem tem placa de vídeo na faixa de 300 W, como a RTX 3080, e quer uma ATX 3.1 silenciosa sem exagerar na potência."},
    {"asin": "B0CB9MSJ5N", "nome": "MSI MAG A850GL PCIE5 850 W", "para_quem": "Quem quer 850 W totalmente modular, com quatro conectores PCIe de 8 pinos para placas que pedem vários cabos."},
    {"asin": "B0F3XW1J16", "nome": "Montech Century II 850 W", "para_quem": "Quem quer 850 W ATX 3.1 com eficiência Cybenetics Platinum e garantia longa."},
    {"asin": "B0DLFMTX12", "nome": "Seasonic Focus GX-850 (ATX 3)", "para_quem": "Quem prefere marca tradicional em fontes, garantia de 10 anos e folga para trocar de placa de vídeo depois."}
  ]
}
---
A fonte é a peça em que mais gente economiza e a única que, se falhar, pode levar o resto do PC junto. Escolher bem não exige a maior potência da loja: exige saber quanto o computador consome, quanto de folga deixar e como ler os selos.

Este guia é para quem está montando um PC ou trocando de placa de vídeo. No fim, há uma conta completa para um PC com RTX 3080.

## Quanto o PC consome de verdade

Some três parcelas:

1. **Placa de vídeo:** o consumo informado pelo fabricante. Em PC gamer, é a maior parcela.
2. **Processador:** o consumo máximo, não o TDP base. A Intel chama de "Maximum Turbo Power"; a AMD, de PPT.
3. **Resto do sistema:** placa-mãe, memória, SSDs, ventoinhas e USB. Reserve de 75 a 100 W.

A soma é o consumo sustentado no pior caso. É o ponto de partida, não a potência a comprar.

## Margem: por que não comprar no limite

**Picos.** Placas de vídeo modernas puxam, por microssegundos ou milissegundos, bem mais que o consumo médio. Uma fonte no limite pode acionar a proteção e desligar o PC no meio do jogo. Houve relatos de máquinas com RTX 3080 e 3080 Ti travando por causa desses picos.

**Eficiência e ruído.** As exigências do 80 Plus são mais altas a 50% da carga. Trabalhando entre metade e uns 70% da capacidade, a fonte esquenta menos e gira a ventoinha mais devagar.

**Upgrade.** A próxima placa de vídeo pode consumir mais. Alguma folga hoje evita trocar a fonte junto.

## ATX 3.0, ATX 3.1 e o conector 12V-2x6

O padrão ATX 3.0, da Intel, colocou os picos no papel. A especificação PCIe permite que a placa de vídeo chegue a três vezes o consumo sustentado por 100 microssegundos, e a fonte ATX 3.x com conector de alta potência precisa aguentar até o dobro da potência nominal nesse intervalo.

O ATX 3.0 também trouxe o 12VHPWR, conector de 16 pinos para até 600 W. O **12V-2x6** é a revisão dele, adotada no ATX 3.1: no encaixe, os pinos de sinal ficaram mais curtos e os de energia, mais longos. Assim, um plugue mal encaixado não recebe o sinal para liberar a potência total. Os cabos dos dois padrões são compatíveis. Encaixe sempre até o fim.

Placas como a RTX 3080 usam conectores PCIe de 8 pinos, então ATX 3.1 não é obrigatório para elas. Mas a tolerância a picos é bem-vinda justamente nesse tipo de placa.

## Modular, semimodular ou fixa

- **Fixa:** todos os cabos saem da fonte. Mais barata, mas sobram cabos no gabinete.
- **Semimodular:** os cabos principais são fixos; os outros você conecta se precisar.
- **Totalmente modular:** tudo destacável, o que facilita a organização.

Regra de ouro: **nunca reaproveite cabos modulares de outra fonte.** O lado do componente é padronizado, mas o lado da fonte não, e um cabo errado pode danificar peças. A Corsair alerta que até entre linhas da mesma marca os cabos mudam.

## 80 Plus e Cybenetics: o que os selos dizem

O 80 Plus mede eficiência mínima em cargas fixas. Para fontes de 115 V:

| Selo | 20% de carga | 50% de carga | 100% de carga |
|---|---|---|---|
| Bronze | 82% | 85% | 82% |
| Silver | 85% | 88% | 85% |
| Gold | 87% | 90% | 87% |
| Platinum | 90% | 92% | 89% |
| Titanium | 92% | 94% | 90% |

O selo não mede ruído, estabilidade de tensão, proteções nem qualidade dos componentes. Uma Gold não é automaticamente mais bem construída que uma Bronze. Na dúvida, procure o modelo no banco de dados oficial do programa.

A **Cybenetics** é mais detalhada. O selo ETA (eficiência) sai de mais de 1.450 combinações de carga e vai de Bronze a Diamond. O LAMBDA mede ruído, de Standard (40 a 45 dB(A)) a A++ (abaixo de 15 dB(A)). Há resultados separados para 115 V e 230 V, com exigências maiores em 230 V — útil para quem liga o PC em 220 V.

E na conta de luz? Com 545 W de consumo, uma fonte no mínimo do Gold (90% a meia carga) puxaria cerca de 606 W da tomada; uma no mínimo do Bronze (85%), cerca de 641 W. A diferença existe, mas qualidade e proteções pesam mais que o selo.

## Sinais de fonte genérica

- Potência "de pico" ou "máxima" no anúncio, em vez de potência contínua.
- Selo de eficiência que não aparece no banco de dados da certificadora.
- Chave seletora 110/220 V, sinal de PFC passivo. Fontes com PFC ativo aceitam de 100 a 240 V sozinhas (e pedem cuidado na hora de escolher o [nobreak](../nobreak-para-pc-e-roteador/)).
- Nenhuma lista de proteções. Procure OCP, OVP, UVP, SCP, OPP e OTP.
- Poucos conectores PCIe, compensados com adaptadores.
- Garantia curta.

## Exemplo prático: PC com RTX 3080

Segundo a NVIDIA, a RTX 3080 consome 320 W na versão de 10 GB e 350 W na de 12 GB, e a fonte recomendada é de 750 W. Modelos de outros fabricantes podem ter valores diferentes. Com a versão de 10 GB e um processador hipotético de 150 W de consumo máximo:

- Placa de vídeo: 320 W
- Processador: 150 W
- Resto do sistema: 75 W
- **Total: cerca de 545 W**

Uma **750 W** de boa qualidade fica perto de 73% de carga nesse pior caso e cumpre a recomendação da NVIDIA. Uma **850 W** fica perto de 64%, com mais espaço para picos e para uma placa mais gulosa no futuro. Confira também os conectores: a MSI RTX 3080 Ventus 3X, por exemplo, pede dois PCIe de 8 pinos, e outros modelos podem pedir mais.

## Recomendação por perfil

Os prazos de garantia abaixo são os informados pelos fabricantes e podem variar por região. Confira no anúncio.

**750 W, sem plano de upgrade grande.** A [Corsair RM750e (2025)](amazon:B0DPR6X7JX) é ATX 3.1, totalmente modular, tem cabo 12V-2x6 nativo, certificação Cybenetics Gold e nota A de ruído, e garantia de sete anos.

[[produto:B0DPR6X7JX]]

**850 W com bastante conector.** A [MSI MAG A850GL PCIE5](amazon:B0CB9MSJ5N) é 80 Plus Gold, totalmente modular, com PFC ativo, seis proteções e quatro conectores PCIe de 8 pinos. As revisões mais novas são ATX 3.1 com 12V-2x6; confira qual está à venda.

[[produto:B0CB9MSJ5N]]

**850 W com foco em eficiência.** A [Montech Century II 850 W](amazon:B0F3XW1J16) é ATX 3.1, totalmente modular, com 12V-2x6, Cybenetics Platinum e garantia de dez anos.

[[produto:B0F3XW1J16]]

**Marca tradicional.** A [Seasonic Focus GX-850](amazon:B0DLFMTX12) é ATX 3.1, 80 Plus Gold, totalmente modular, com 12V-2x6 nativo e garantia de dez anos.

[[produto:B0DLFMTX12]]

## Perguntas rápidas

**Uma fonte de 650 W segura uma RTX 3080?** A NVIDIA diz que uma potência menor pode funcionar, dependendo do resto do PC, mas recomenda 750 W. No limite, os picos podem desligar a máquina.

**Fonte maior gasta mais energia?** Não. A fonte entrega o que o PC pede; o que muda é a eficiência em cada faixa de carga.

Se a ideia do upgrade é deixar o PC mais rápido, veja também o guia de [SSD NVMe](../como-escolher-ssd-nvme/).

## Fontes

- [NVIDIA: especificações da família GeForce RTX 3080](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3080/)
- [PCWorld: ATX 3.0 explicado](https://www.pcworld.com/article/631851/atx-3-0-explained-why-intel-gave-power-supplies-their-first-overhaul-in-20-years.html)
- [NZXT: 12V-2x6 x 12VHPWR, o que mudou](https://nzxt.com/en-intl/blogs/news/12v-2x6-vs-12vhpwr)
- [HP: potência e níveis do 80 Plus](https://www.hp.com/us-en/tech-takes/components/glossary/power-supplies.html)
- [Cybenetics: documento do organismo de certificação (ETA e LAMBDA)](https://cybenetics.com/attachs/85.pdf)
- [Corsair: cabos de fonte são universais?](https://www.corsair.com/eu/bg/explorer/diy-builder/power-supply-units/are-psu-cable-universal/)
