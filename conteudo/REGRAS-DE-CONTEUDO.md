# Regras de conteúdo — site FaceBuy

O FaceBuy é um site de achados e guias de compra. Todo texto precisa ser **original, útil e bem desenvolvido mesmo sem os links**. Todo post deve cumprir as regras abaixo.

## Escrever como gente

O texto tem de parecer escrito por uma pessoa que pesquisou o assunto e quer ajudar outra a não gastar errado. Antes de entregar, leia em voz alta. Se soar a folheto ou a resposta de robô, reescreva.

- **Comece pela dúvida de quem chegou**, com algo concreto. Nada de "No mundo de hoje", "Escolher X pode ser um desafio" ou "Neste guia, você vai descobrir".
- **Varie o tamanho das frases.** Uma curta. Depois uma que explica com calma, com exemplo e conta feita. Três frases seguidas do mesmo tamanho já soam a máquina.
- **Lista só quando for lista** (medidas, passos, itens para conferir). O resto é parágrafo. Não agrupe em três por hábito: se são dois motivos, escreva dois.
- **Cada guia tem o seu caminho.** Os títulos das seções saem do assunto ("DRAM: decisiva no PS5, dispensável em muito PC"), e não de um molde repetido ("O que considerar", "Armadilhas", "Conclusão").
- **Termine quando acabar.** Sem parágrafo final repetindo o que já foi dito.
- **Diga o defeito com todas as letras** e para quem o produto não serve.
- **Negrito é raro:** o que a pessoa não pode deixar de ler, e o começo de uma pergunta.
- O molde "é isto, e não aquilo" cansa: no máximo um por guia. O mesmo vale para "a escolha por X", "dá conta de", "porta de entrada", "não faz milagre", "falar a mesma língua" e "brilha".
- Evite "não é só X, é Y", "mais do que X", "seja X ou Y", "vale ressaltar", "é importante destacar", "garante", "perfeito para", "ideal para", "robusto", "poderoso", "experiência" e travessão no meio da frase.
- Palavra comum no lugar da difícil: "usar" e não "utilizar"; "gasta menos" e não "oferece maior eficiência energética". Sigla só com explicação na primeira vez.

**Parecer humano não é inventar.** Nada de "testei", "uso há meses", "lá em casa", autor com nome falso ou história pessoal. O site não testa os aparelhos e diz isso. Quem mediu foi a fonte, citada pelo nome.

**Ao revisar um guia pronto**, número, modelo, fonte, data e recomendação ficam iguais. Compare antes e depois.

## Formato do arquivo

Um arquivo por post: `conteudo/posts/<slug>.md`, UTF-8. Começa com um bloco JSON entre linhas `---`:

```
---
{
  "titulo": "Título do post (até 80 caracteres)",
  "slug": "slug-em-minusculas-sem-acento",
  "data": "2026-12-19",
  "categoria": "PC e Hardware",
  "tipo": "guia",
  "resumo": "Uma ou duas frases (até 200 caracteres) que aparecem embaixo do título e nas listas.",
  "avisar_de": "SSD",
  "principais": ["ssd", "nvme", "hd", "pc lento"],
  "busca": ["armazenamento", "upgrade de pc"],
  "comparar": "SSD",
  "na_duvida": "É para o PS5? Vá de SN850X com dissipador. É para PC comum? O NV3 é o de entrada.",
  "produtos": [
    {"asin": "B0DBR3DZWG", "nome": "Kingston NV3 1 TB (M.2 2280)", "nome_curto": "Kingston NV3",
     "perfil": "Para trocar o HD gastando pouco",
     "porque": "PCIe 4.0 para sistema, programas e jogos.",
     "ficha": {"Leitura": "Até 6.000 MB/s", "Chip de DRAM": "Não", "Garantia": "5 anos ou 320 TBW"}}
  ]
}
---
Corpo em Markdown...
```

- `categoria`: exatamente uma de `Dicas de compra`, `PC e Hardware`, `Casa e Rede` (rede, queda de luz, segurança, lâmpada e tomada inteligente), `Celular e Energia` (power bank, carregador), `Casa e Cozinha` (aparece como "Casa e clima": eletroportáteis, climatização, limpeza), `Áudio e TV`, `Dispositivos Amazon` (aparece como "Kindle e Alexa"), `Games`.
- `tipo`: `guia` ou `comparativo`.
- `principais`: de 3 a 8 palavras que dizem **do que o guia trata**. É o que mais pesa na busca do site. Só ponha uma palavra aqui se quem digita aquilo quer mesmo este guia.
- `avisar_de`: o assunto que a pessoa segue no robô de avisos do Telegram, em minúsculas e como cabe na frase "achado ou guia novo de ___" ("soundbar", "fonte de PC"). Guias do mesmo produto usam o mesmo nome. Depois de publicado, não mude: quem segue ficaria sem aviso. Guia de dicas, sem produto, fica sem este campo.
- `busca`: outras palavras que as pessoas digitam e que não estão no título. Não ponha assunto que o guia não responde: a pessoa cairia no lugar errado.
- `produtos`: 0 a 5 itens. Só ASINs conferidos (veja abaixo).
- A lista `produtos` vira sozinha a **Resposta rápida** no começo do guia, na mesma ordem. Ponha primeiro o que serve para mais gente.
- Em cada produto, preencha também:
  - `perfil`: a necessidade, até 40 letras, começando com "Para" (ex.: "Para PS5 ou PC de jogos"). É a primeira coisa que se lê.
  - `porque`: o motivo em uma frase de até 90 letras, só com fato que está no guia.
  - `nome_curto`: marca e modelo, até 30 letras. É o nome na comparação e na medição de cliques.
  - `fonte`: o endereço da página do fabricante com **aquele modelo**. O mesmo link entra em `## Fontes`. É dela que saem o `porque` e a `ficha`.
  - `ficha`: de 4 a 8 informações que mudam a escolha, **com as mesmas linhas em todos os produtos comparados**. O dado vem do site do fabricante, e a página dele entra em Fontes. Não achou? Escreva "O fabricante não informa"; se faltar em quase todos, tire a linha. Nada de preço.
  - **O motivo tem de ser uma diferença de verdade.** Antes de escrever "leve este porque tem X", abra a página dos outros modelos do guia e veja se eles também têm X. Se tiverem, X não é motivo.
- `na_duvida`: com três produtos ou mais, uma frase de até 170 letras dizendo qual levar quando a pessoa não se reconhece em nenhum perfil. Fica acima dos produtos.
- Com `ficha` em dois ou mais produtos, o guia ganha sozinho a **comparação lado a lado** e entra na página Comparar. Produto que não se compara com os outros (uma lâmpada no meio de tomadas) fica sem `ficha`.
- Guia sem produto para indicar (dicas, datas, direitos) usa `resposta`: duas ou três frases que já resolvem a dúvida do título.

Campos opcionais, logo depois de `resumo` (sem eles o guia funciona do mesmo jeito):

- `comparar`: nome da comparação na página Comparar (ex.: "Soundbars"). Sem ele, vale o `curto` ou o título.
- `comparar_tambem`: modelos extras só para a comparação, sem indicar (`asin`, `nome_curto` e `ficha`).
- `tambem_em`: outro assunto em que o guia também aparece (ex.: `["Celular e Energia"]`).
- `fontes_conferidas`: data (AAAA-MM-DD) em que cada dado do guia foi lido na fonte. Aparece no fim do guia. Só ponha depois de conferir modelo por modelo.
- `conferencia_pendente`: enquanto não houver `fontes_conferidas`, uma frase que diz o que ainda falta conferir. Aparece no fim do guia.
- Antes de escrever "a marca não informa", abra a ficha técnica inteira da página (muitas ficam recolhidas) e o manual. Se a página e o manual não batem, como em prazo de garantia, conte os dois e diga de onde saiu cada um.
- `foto`: ASIN de um produto com foto em `conteudo/fotos.json`. O cartão do guia mostra essa foto no lugar do desenho.
- `conferido`: data (AAAA-MM-DD) em que **todos** os produtos do guia foram vistos à venda na loja. Aparece no fim do guia. Se algum não foi visto, não ponha.
- `atualizado`: data (AAAA-MM-DD) da última revisão de um guia já publicado. Vai para o fim do guia, para o Google e para o sitemap: só mude quando o texto mudou de verdade.
- `titulo_google`: título de até 60 letras para o Google, quando o título do guia passa disso. Cada guia tem o seu.
- `descricao_google`: descrição de até 160 letras, quando o resumo passa disso. Cada guia tem a sua.
- `curto`: nome de até 22 letras para o atalho da página inicial (ex.: "Kindle"). Só nos guias mais procurados.
- `icone`: um dos desenhos de `ICONES` em `gerar.py` (ex.: `ssd`, `bateria`, `lampada`, `cartao`). Sem ele, vale o da categoria.

## Corpo (Markdown suportado)

- `## Subtítulo` e `### Subtítulo` (não usar `#`: o título vem do JSON).
- Parágrafos separados por linha em branco; `**negrito**`, `*itálico*`; listas com `- ` ou `1. `; citação com `> `.
- Tabela simples com `|` (linha de cabeçalho + linha `|---|---|`).
- **Comparação no meio do texto:** a linha `[[comparar]]` sozinha põe a comparação naquele ponto, no lugar de uma tabela igual. Use com o subtítulo "Compare lado a lado". Sem ela, a comparação vem logo depois da Resposta rápida.
- **Qual levar:** perto do fim, uma seção com esse nome conta o que ainda não foi dito: o ponto fraco de cada um, quando trocar um pelo outro e o que conferir no anúncio, em texto corrido, com o link no nome do produto. Não repita os motivos da Resposta rápida nem a comparação (a linha `[[produto:ASIN]]` só faz sentido em guia que usa `resposta`).
- **Perguntas rápidas:** no trecho `## Perguntas rápidas`, escreva cada uma como `**Pergunta?** Resposta.` em um parágrafo só. Cada pergunta abre no clique.
- Link comum: `[texto](https://...)`.
- **Link para outro guia do FaceBuy:** `[texto](../slug-do-guia/)` (o slug é o nome do arquivo em `conteudo/posts/`, sem `.md`). Todo guia novo deve citar 1 ou 2 guias relacionados que já existam, numa frase que faça sentido ali.
- **Link para produto na Amazon:** `[texto](amazon:ASIN)`. O gerador põe a tag de associado e o aviso "publi". Nunca escreva URL da Amazon direto.

## Regras obrigatórias (política da Amazon e honestidade)

1. **Nada de preço escrito no texto.** O programa também para nesse caso. Nada de preço da Amazon, nem "por R$ X", nem desconto em %, nem faixa de preço de produto vendido na Amazon. A política só permite preço vindo da API oficial. Use "modelo de entrada", "intermediário", "topo de linha", "confira o preço atual na loja".
2. **Nada de nota, estrela ou número de avaliações da Amazon** e nenhuma imagem ou texto tirado da Amazon.
3. **Nada de histórico nem alerta de preço** em nenhuma parte do site. Citar uma ferramenta de fora que faz isso, num guia sobre promoção, pode. O robô de avisos (pasta `robo/`) fala de achado e guia novo, nunca de preço.
4. **Não dizer que a Amazon é mais barata ou mais cara** que outra loja. Se um dia houver preço de outras lojas, a Amazon fica fora do quadro, num bloco separado ("Ver também na Amazon"). Foto ou texto da Amazon nunca ajuda a vender em outra loja.
5. **Sem experiência inventada:** não escreva "testei", "uso há meses", "comprei". O programa não gera o site enquanto isso estiver no texto. "Não testamos" pode, porque é verdade.
6. **Fatos conferidos:** especificações, datas e benefícios conferidos em fonte confiável (site do fabricante, documentação oficial, imprensa especializada). Termine o post com `## Fontes` com a página do fabricante de **cada produto indicado** e as outras fontes usadas (a loja não conta como fonte). Se algo não puder ser confirmado, não afirme.
7. **Texto original:** escrever do zero, sem copiar parágrafos de outros sites. **Descrição de loja ou de fabricante nunca é copiada**, nem trocando umas palavras: leia a ficha, feche a página e explique o que aquilo muda para quem compra. Da loja só podem vir a foto permitida, o preço e o estoque. Do fabricante vem o número, com a página dele em Fontes. Português do Brasil, claro, sem enrolação de SEO.
8. **Tamanho:** 900 a 1.300 palavras de corpo. Passou disso, corte.
9. Não usar a palavra "Amazon" em títulos de forma que pareça site oficial; nada de logotipo da Amazon. Citar "na Amazon" como loja é permitido.
10. Não prometer resultado nem usar urgência falsa ("corre que acaba", "últimas unidades").
11. **Não pedir compra para apoiar.** Nada de texto ou recado, no site, no canal ou em grupo, pedindo para amigo, parente ou visitante comprar pelos links "para ajudar". As regras da Amazon proíbem, e a conta pode ser fechada.
12. Superlativo só com fonte ("o mais rápido", "o melhor da categoria"). Sem fonte, diga para quem serve.

## Página que entra no Google

- Guia ou página de produto só entra no mapa do site se tiver conteúdo nosso: para quem serve, para quem não serve e o motivo. Com menos de 500 palavras, a página continua no site, mas sai com `noindex` e fora do mapa. O programa faz isso sozinho e avisa no `verificar`.
- No máximo dois guias novos por semana. Página em série, só com nome e ficha, derruba o site inteiro no Google.

## Preço, quando houver

Hoje nenhum preço aparece no site. Quando as lojas entregarem o preço por meio oficial:

- **Produto importado mostra o preço em reais com "+ impostos" e, ao lado, o total estimado.** Nunca o preço sozinho. O total diz que é estimativa, e a página explica a conta.
- O preço leva a data e a hora em que foi visto. Passou de 24 horas ou a loja não respondeu: o número some e fica só o botão.
- A Amazon fica fora do quadro de preços (regra 4).

## Achados e promoções

- Achado: `gerar.py achado ...` grava em `conteudo/achados.json`. O comentário diz o que é, para quem serve e um cuidado, em uma ou duas frases. Não repita o mesmo começo em vários.
- **Achado vira aviso no Telegram** de quem segue o assunto do guia ligado a ele (`--guia`), 30 minutos depois de publicado. O comentário vai inteiro na mensagem: tem de fazer sentido sozinho e dizer para quem serve. Achado que sai junto com o guia, ou até 7 dias depois dele, não gera um segundo aviso, a não ser que tenha `expira`.
- Promoção com prazo: preencha `expira` (AAAA-MM-DD). Ela aparece na página inicial, em "Promoções com data para acabar", com o motivo e "Vale até", e sai sozinha no dia seguinte. Sem promoção valendo, o bloco nem aparece.
- Só entra promoção que valha a pena por um motivo que dá para explicar sem preço. Cupom sempre com data de fim.
- **Mercado Livre:** o botão "Ver no Mercado Livre" aparece só na página Achados, um produto por cartão, com link comum e sem preço. Nada dele na página Comparar, na comparação dos guias nem ao lado de preço de outra loja. Abra a página do produto no navegador, confira marca, modelo, capacidade e voltagem, copie o endereço e rode `gerar.py mercado-livre <ASIN do achado> "<link>"`. Nada de robô: a página se abre à mão.

## Conferir ASIN

**Quem é programa não abre a Amazon.** O robô está pausado (`site.json`, `amazon_robo: false`, desde 22/12/2026): nada de `gerar.py amazon`, `conferir-asin`, `facebuy.py amazon`, web_extract ou navegador automático. O ASIN sai dos resultados da busca web (`site:amazon.com.br <modelo exato>`, o código depois de `/dp/`), só quando o título bater com o modelo exato, ou de um produto que já está no site. O aviso de aprovação marca os produtos como "conferir à mão".

**Quem confere à mão** abre a página do produto no navegador e vê se marca, modelo, capacidade e tensão são exatamente os do guia e se há oferta nova. Depois roda `python -X utf8 ferramentas/checar_produtos.py --visto <slug>` para anotar o dia. O preço da tela **não vai para o post**.
