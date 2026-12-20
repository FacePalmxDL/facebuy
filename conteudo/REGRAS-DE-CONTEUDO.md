# Regras de conteúdo — site FaceBuy

O FaceBuy é um site de achados e guias de compra no estilo Promobit, mantido por Antonio, que vai se inscrever no Programa de Associados Amazon (Brasil) com ele. A Amazon só aprova sites com conteúdo **original, útil e bem desenvolvido mesmo sem os links** (mínimo de 10 posts, recentes). Todo post deve cumprir as regras abaixo.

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

## Conferir ASIN

Em `F:/IA/Projetos/FaceBuy`, rode `python -X utf8 facebuy.py amazon "termo de busca"` (sai ASIN, preço e título da Amazon Brasil). Escolha o modelo exato, vendido novo. O preço exibido ali é só para conferência interna: **não vai para o post**.
