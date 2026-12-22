---
{
  "titulo": "SSD NVMe: como escolher sem pagar a mais",
  "slug": "como-escolher-ssd-nvme",
  "data": "2026-12-19",
  "categoria": "PC e Hardware",
  "tipo": "guia",
  "resumo": "PCIe 3, 4 ou 5? DRAM ou HMB? TLC ou QLC? O que muda no uso real, como conferir se o SSD serve no seu PC, notebook ou PS5 e quais modelos valem olhar.",
  "curto": "SSD",
  "icone": "ssd",
  "busca": ["pc lento", "notebook lento", "armazenamento", "hd", "m.2", "ps5", "upgrade de pc", "computador"],
  "produtos": [
    {"asin": "B0DBR3DZWG", "nome": "Kingston NV3 1 TB (M.2 2280)", "para_quem": "Quem quer sair do HD ou do SSD SATA gastando pouco, para sistema, programas e jogos no PC ou notebook."},
    {"asin": "B0FD2LGBZF", "nome": "Kingston NV3 1 TB (M.2 2230)", "para_quem": "Notebooks finos e portáteis com slot M.2 curto, de 30 mm (confira o manual antes)."},
    {"asin": "B0DHLFWBQ1", "nome": "Samsung 990 EVO Plus 1 TB", "para_quem": "Quem quer NAND TLC, cinco anos de garantia e boa eficiência no PC ou notebook, sem pagar por DRAM."},
    {"asin": "B0B7CPSN2K", "nome": "WD_BLACK SN850X 1 TB com dissipador", "para_quem": "Dono de PS5 ou de PC de jogos que quer um PCIe 4.0 rápido, com DRAM e dissipador pronto."},
    {"asin": "B0BHJF2VRN", "nome": "Samsung 990 PRO 1 TB", "para_quem": "Quem edita vídeo ou move arquivos grandes todo dia e quer DRAM e TLC com folga."}
  ]
}
---
Trocar um HD, ou mesmo um SSD SATA, por um SSD NVMe é um dos upgrades que mais mudam a sensação de uso de um computador. O problema é que as fichas técnicas vêm cheias de siglas, e é fácil pagar por velocidade que você não vai sentir — ou levar um modelo que nem encaixa no aparelho.

Este guia serve para quem vai montar um PC, trocar o SSD do notebook ou expandir o PS5. A ordem é: compatibilidade, o que afeta o uso de verdade e, por fim, os modelos.

## Primeiro: o que cabe no seu aparelho

### Formato: 2280, 2230 e afins

O número indica largura e comprimento em milímetros. Um M.2 2280 tem 22 mm por 80 mm e é o padrão dos PCs de mesa e de muitos notebooks. O 2230 (30 mm) aparece em notebooks finos e em alguns portáteis de jogos. SSD comprido não entra em slot curto: confira o manual antes de comprar.

### M.2 não é sinônimo de NVMe

M.2 é o encaixe. Por ele passam SSDs SATA, presos ao teto do SATA (6 Gb/s, na prática perto de 560 MB/s), ou SSDs NVMe, que usam linhas PCIe. Alguns notebooks têm slot M.2 que só aceita SATA. E o PS5 não aceita M.2 SATA.

### PCIe 3.0, 4.0 ou 5.0

Cada geração do PCIe dobra a taxa por linha. Com as quatro linhas de um SSD NVMe, o teto teórico fica perto de 4 GB/s no PCIe 3.0, 8 GB/s no 4.0 e 16 GB/s no 5.0. As gerações são compatíveis: um SSD PCIe 4.0 funciona em slot 3.0, só que na velocidade do 3.0. Slot M.2 PCIe 5.0 só existe em placas-mãe recentes, e nem todo slot da mesma placa tem a mesma geração. Em várias placas, ocupar um slot M.2 desativa portas SATA — está no manual.

## Velocidade de catálogo x uso real

O "até 7.000 MB/s" da caixa é leitura sequencial de pico. Em jogos, o ganho entre gerações é pequeno. Nos testes de carregamento do TechSpot com SSDs PCIe 3.0, 4.0 e 5.0, a diferença foi de poucos segundos ou nenhuma: em Kingdom Come: Deliverance II, o PCIe 5.0 mais rápido carregou cerca de cinco segundos antes do PCIe 3.0 mais lento; em Cyberpunk 2077, nenhum SSD se destacou. Já os SSDs SATA ficaram visivelmente atrás em vários jogos.

Na prática: para jogar, um bom PCIe 4.0 entrega o que importa. PCIe 5.0 faz mais sentido para quem copia e edita arquivos enormes todo dia — e mesmo aí os pontos abaixo pesam tanto quanto a geração.

## DRAM ou HMB

O SSD precisa de um "mapa" que diz onde cada dado está gravado. Modelos com DRAM guardam esse mapa num chip próprio. Modelos sem DRAM usam HMB (Host Memory Buffer) e pegam emprestada uma pequena fatia da RAM do computador — 64 MB no NV3 e no 990 EVO Plus, segundo a base técnica da TechPowerUp.

Para sistema, programas e jogos no PC, um bom SSD com HMB atende bem. Em cargas pesadas e longas, modelos com DRAM costumam manter o desempenho mais estável. E há um caso em que isso decide: **o PS5 não suporta HMB**, segundo a própria Sony, e SSDs que dependem dele podem render menos que o esperado no console.

## TLC ou QLC

A memória flash guarda 3 bits por célula (TLC) ou 4 bits (QLC). QLC é mais barata por gigabyte, mas aguenta menos gravações e fica bem mais lenta quando o cache rápido enche — o que acontece ao copiar dezenas de gigabytes de uma vez. Um exemplo da própria Samsung, em SSDs SATA de 1 TB: o 870 EVO (TLC) tem 600 TBW e cinco anos de garantia; o 870 QVO (QLC), 360 TBW e três anos.

Cuidado com modelos de entrada que não informam o tipo de NAND. A Kingston descreve o NV3 apenas como "3D NAND", e a TechPowerUp registra versões dele com TLC e com QLC, e com controladores diferentes. Não é defeito, mas o teste que você leu pode não ser da versão que vai chegar na sua casa.

## TBW e garantia

TBW (terabytes gravados) é quanto se pode gravar dentro da garantia, que termina no prazo ou no TBW, o que vier primeiro. O Kingston NV3 de 1 TB tem 320 TBW e garantia limitada de cinco anos. Samsung 990 EVO Plus, Samsung 990 PRO e WD_BLACK SN850X de 1 TB têm 600 TBW e cinco anos. Para esgotar 320 TBW em cinco anos, seria preciso gravar cerca de 175 GB por dia, todo dia. Em uso doméstico, o prazo em anos tende a pesar mais. Guarde a nota fiscal.

## Dissipador: quando faz falta

No PC de mesa, use o dissipador M.2 da placa-mãe, se houver. No notebook, compre o SSD sem dissipador, porque não há espaço. No PS5, a Sony pede dissipação (dissipador ou folha de transferência de calor) e limita o conjunto a 25 mm de largura e 11,25 mm de espessura — até 8 mm acima e 2,45 mm abaixo da placa.

## Checklist do PS5

- NVMe PCIe 4.0 x4, chave M (M.2 SATA não serve).
- De 250 GB a 8 TB, nos formatos 2230, 2242, 2260, 2280 ou 22110.
- Leitura sequencial de 5.500 MB/s ou mais (recomendação da Sony).
- Com dissipação e, de preferência, com DRAM.
- Software do console atualizado antes da instalação.

## Recomendação por perfil

**Upgrade barato de PC ou notebook.** O [Kingston NV3](amazon:B0DBR3DZWG) é PCIe 4.0, lê até 6.000 MB/s na versão de 1 TB e, segundo a Kingston, inclui software de clonagem da Acronis. Não tem DRAM e o NAND pode variar: é para uso geral, não para PS5.

[[produto:B0DBR3DZWG]]

**Slot curto.** O mesmo NV3 existe em 2230, com as mesmas velocidades e o mesmo TBW na versão de 1 TB.

[[produto:B0FD2LGBZF]]

**Equilíbrio para PC.** O [Samsung 990 EVO Plus](amazon:B0DHLFWBQ1) usa NAND TLC, trabalha em PCIe 4.0 x4 ou 5.0 x2 e também roda em slot 3.0. Usa HMB, então não é a primeira escolha para PS5.

[[produto:B0DHLFWBQ1]]

**PS5 ou PC de jogos.** O [WD_BLACK SN850X](amazon:B0B7CPSN2K) tem DRAM, NAND TLC e lê até 7.300 MB/s. A versão com dissipador é a que o fabricante indica para o PS5.

[[produto:B0B7CPSN2K]]

**Trabalho pesado.** O [Samsung 990 PRO](amazon:B0BHJF2VRN) tem 1 GB de DRAM, NAND TLC e chega a 7.450 MB/s de leitura e 6.900 MB/s de gravação.

[[produto:B0BHJF2VRN]]

## Perguntas rápidas

**1 TB ou 2 TB?** Se o SSD vai guardar jogos, 2 TB evita ficar desinstalando. SSD muito cheio também tende a gravar mais devagar, porque sobra menos espaço para o cache.

**Vale pagar por PCIe 5.0 para jogar?** Pelos testes citados, o ganho no carregamento é pequeno demais para justificar a diferença.

**Preciso reinstalar o Windows?** Não necessariamente: dá para clonar o disco antigo para o novo.

Vai aproveitar para mexer no resto do PC? Veja também [como acertar a potência da fonte](../fonte-para-pc-potencia-e-80-plus/).

## Fontes

- [Sony: como adicionar um SSD M.2 a um console PS5](https://www.playstation.com/pt-br/support/hardware/ps5-install-m2-ssd/)
- [Kingston: SSD NV3 NVMe PCIe 4.0](https://www.kingston.com/br/ssd/nv3-nvme-pcie-ssd)
- [TechPowerUp: Kingston NV3 1 TB e suas versões de hardware](https://www.techpowerup.com/ssd-specs/kingston-nv3-1-tb.d2162)
- [Samsung: 990 EVO Plus 1 TB](https://www.samsung.com/us/memory-storage/nvme-ssd/990-evo-plus-gen4-nvme-ssd-1tb-sku-mz-v9s1t0b-am/)
- [Sandisk: ficha técnica do WD_BLACK SN850X](https://documents.sandisk.com/content/dam/asset-library/en_us/assets/public/sandisk/product/internal-drives/wd-black-ssd/data-sheet-wd-black-sn850x-nvme-ssd.pdf)
- [TechSpot: SSD para jogos, PCIe 5.0 x 4.0 x 3.0 x SATA x HD](https://www.techspot.com/article/3023-ssd-gaming-comparison-load-times/)
