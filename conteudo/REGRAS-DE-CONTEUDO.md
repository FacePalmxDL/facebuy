# Regras de conteúdo — site FaceBuy

O FaceBuy é um site de achados e guias de compra. Todo texto precisa ser **original, útil e bem desenvolvido mesmo sem os links**. Todo post deve cumprir as regras abaixo.

## Formato do arquivo

Um arquivo por post: `conteudo/posts/<slug>.md`, UTF-8. Começa com um bloco JSON entre linhas `---`:

```
---
{
  "titulo": "Título do post (até 80 caracteres)",
  "slug": "slug-em-minusculas-sem-acento",
  "data": "2026-12-19",
  "categoria": "Dicas de compra",
  "tipo": "guia",
  "resumo": "Uma ou duas frases (até 200 caracteres) que aparecem no card da página inicial.",
  "produtos": [
    {"asin": "B0DBR3DZWG", "nome": "Kingston NV3 1 TB", "para_quem": "Uma frase dizendo para quem esse produto faz sentido."}
  ]
}
---
Corpo em Markdown...
```

- `categoria`: exatamente uma de `Dicas de compra`, `PC e Hardware`, `Casa e Rede` (rede, energia, segurança), `Casa e Cozinha` (eletroportáteis, climatização, limpeza), `Áudio e TV`, `Dispositivos Amazon`, `Games`.
- `tipo`: `guia` ou `comparativo`.
- `produtos`: 0 a 5 itens. Só ASINs conferidos (veja abaixo).
- A lista `produtos` vira sozinha o quadro **Resposta rápida** no começo do guia, na mesma ordem. Ponha primeiro o que serve para mais gente e escreva `para_quem` como resposta completa.

Campos opcionais, logo depois de `resumo` (sem eles o guia funciona do mesmo jeito):

- `titulo_google`: título de até 60 letras para o Google, quando o título do guia passa disso.
- `descricao_google`: descrição de até 160 letras, quando o resumo passa disso.
- `curto`: nome de até 22 letras para o atalho da página inicial (ex.: "Kindle"). Só nos guias mais procurados.
- `icone`: um dos desenhos de `ICONES` em `gerar.py` (ex.: `ssd`, `bateria`, `lampada`, `cartao`). Sem ele, vale o da categoria.
- `busca`: palavras que as pessoas digitam e que não estão no título (ex.: ["queda de luz", "chuva"]).
- `atualizado`: data (AAAA-MM-DD) da última revisão de um guia já publicado.

## Corpo (Markdown suportado)

- `## Subtítulo` e `### Subtítulo` (não usar `#`: o título vem do JSON).
- Parágrafos separados por linha em branco; `**negrito**`, `*itálico*`.
- Listas com `- ` ou `1. `; citação com `> `.
- Tabela simples com `|` (linha de cabeçalho + linha `|---|---|`).
- Link comum: `[texto](https://...)`.
- **Link para outro guia do FaceBuy:** `[texto](../slug-do-guia/)` (o slug é o nome do arquivo em `conteudo/posts/`, sem `.md`). Todo guia novo deve citar 1 ou 2 guias relacionados que já existam.
- **Link para produto na Amazon:** `[texto](amazon:ASIN)`. O gerador põe a tag de associado e o aviso "publi". Nunca escreva URL da Amazon direto.
- **Caixa de produto:** a linha `[[produto:ASIN]]` sozinha vira um quadro com nome, "para quem é" e botão; o ASIN precisa estar em `produtos`.

## Regras obrigatórias (política da Amazon e honestidade)

1. **Nada de preço da Amazon**, nem "por R$ X", nem desconto em %, nem faixa de preço de produto vendido na Amazon. A política só permite preço vindo da API oficial. Use "modelo de entrada", "intermediário", "topo de linha", "confira o preço atual na loja".
2. **Nada de nota/estrelas/número de avaliações da Amazon** e nenhuma imagem tirada da Amazon.
3. **Sem experiência inventada:** não escreva "testei", "uso há meses", "comprei". Voz editorial ("vale olhar", "na prática", "recomendamos") e fatos verificáveis.
4. **Fatos conferidos:** especificações, datas e benefícios conferidos em fonte confiável (site do fabricante, documentação oficial, imprensa especializada). Termine o post com `## Fontes` listando 2 a 6 links consultados (não Amazon). Se algo não puder ser confirmado, não afirme.
5. **Texto original:** escrever do zero, sem copiar parágrafos de outros sites. Português do Brasil, claro, frases curtas, sem enrolação de SEO.
6. **Tamanho:** 700 a 1.200 palavras de corpo. Estrutura útil: para quem é, o que importa na escolha, armadilhas, recomendação por perfil, perguntas rápidas.
7. Não usar a palavra "Amazon" em títulos de forma que pareça site oficial; nada de logotipo da Amazon. Citar "na Amazon" como loja é permitido.
8. Não prometer resultado nem usar urgência falsa ("corre que acaba").
9. **Não pedir apoio pelos links** ("compre por aqui e ajude o site"): a Amazon proíbe. Também não pedir para amigos ou parentes comprarem pelos links.
10. Superlativo só com fonte ("o mais rápido", "o melhor da categoria"). Sem fonte, diga para quem serve.

## Conferir ASIN

**Robô da Amazon pausado** (`site.json` → `amazon_robo: false`, 22/12/2026): não abra a Amazon por robô (`gerar.py amazon`, `conferir-asin`, `facebuy.py amazon`, web_extract ou navegador automático). Ache o ASIN pelos resultados da busca web (`site:amazon.com.br <modelo exato>`, código da URL `/dp/<ASIN>` só quando o título bater com o modelo exato) ou reaproveite um produto que já está no site. O aviso de aprovação marca os produtos como "conferir à mão".

Com o robô ligado (`amazon_robo: true`): `python -X utf8 gerar.py amazon "termo"` acha o ASIN e `gerar.py conferir-asin <ASIN>` confirma que tem oferta nova. Escolha o modelo exato, vendido novo. Preço nunca vai para o post.
