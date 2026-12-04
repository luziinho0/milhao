# Posts do Instagram do Milhão

Gerador das artes do Instagram (1080 x 1350) na identidade do Milhão, e a rotina que roda várias vezes por dia.

## Como gerar

```
python3 posts.py roteiro.json pasta-de-saida
```

Sai um PNG por post, `legendas.txt` e um PDF com cada arte e a legenda ao lado. O `exemplo.json` mostra todos os modelos.

Precisa de Python com Playwright e do Chrome em `/usr/bin/google-chrome`. A fonte Archivo (licença OFL) é baixada sozinha do repositório público google/fonts na primeira vez.

## Modelos (campo `modelo`)

| modelo | para quê | campos |
|---|---|---|
| `resumo` | fechamento do dia, 4 números | `titulo`, `blocos` (4 × `rotulo`, `valor`, `tom`, `detalhe`, `detalhe_tom` opcional) |
| `numero` | um número que é a notícia | `numero`, `tom`, `subtitulo`, `texto` |
| `lista` | o que a notícia muda para você | `titulo`, `lead`, `itens` (3 × `t`, `d`) |
| `passos` | "Você sabia?", fundo claro | `titulo`, `passos` (3 × `t`, `d`) |
| `manchete` | notícia importante explicada | `titulo`, `lead`, `texto` |
| `app` | novidade do Milhão com print | `titulo`, `lead`, `imagem`, `nota` |

Todos levam `nome`, `eyebrow`, `data`, `fontes`, `fundo`, `legenda` e, se quiser, `horario` e `tema` (`escuro` ou `claro`).
Em `texto`, `<b>...</b>` vira negrito. `tom` pode ser `sobe`, `cai` ou `neutro`.

Fundos (campo `fundo`): `queda`, `alta`, `dolar`, `bitcoin`, `sobe-desce`, `governo` (juros, Banco Central, contas públicas), `exterior` (EUA, China, mundo), `tela`, `velas`, `nenhum`.

## Rotina (o que a tarefa agendada faz em cada rodada)

1. Ler as notícias recentes nos feeds (WebFetch):
   - https://www.infomoney.com.br/feed/
   - https://www.moneytimes.com.br/feed/
   - https://agenciabrasil.ebc.com.br/rss/economia/feed.xml
   - https://portaldobitcoin.uol.com.br/feed/
2. Ficar só com o que saiu desde a rodada anterior (as rodadas são às 8h45, 10h45, 14h45, 17h45 e 20h45, horário de Brasília).
3. Escolher as notícias mais importantes para quem investe na B3: Selic e Copom, inflação (IPCA), contas do governo, dólar forte, Ibovespa com movimento grande, resultado ou dividendo de empresa grande (Petrobras, Vale, Itaú, bancos, elétricas), bitcoin com movimento de 5% ou mais, decisão de juros nos EUA. Fofoca política, esporte e notícia sem efeito no mercado ficam de fora.
4. Fazer de 1 a 3 posts por rodada, só se houver notícia que valha. Se não houver, não fazer nenhum e dizer isso em uma linha.
5. Na rodada das 20h45 (dias úteis), fazer também o `resumo` do dia e um `passos` ("Você sabia?") que explique um conceito ligado à notícia do dia.
6. Confirmar cada número em mais de uma fonte quando der, e citar a fonte no campo `fontes` de cada post.
7. Gerar com `posts.py`, olhar as imagens (abrir cada PNG) e corrigir o que tiver texto cortado ou sobreposto.
8. Mandar o PDF e os PNGs para o usuário com SendUserFile, e um resumo de uma linha por post.

## Regras de conteúdo (sempre)

- Nunca recomendar compra ou venda, nem dar preço-alvo ou "preço teto". Tudo é informativo; toda legenda termina com "Conteúdo informativo, não é recomendação de investimento."
- Não copiar o texto das matérias: escrever com palavras próprias e citar a fonte.
- Não usar fotos dos sites de notícia (são dos veículos e das agências). Os fundos são desenhados aqui.
- Linguagem simples, para quem está começando. Frases curtas. Português do Brasil.
- Legenda: 3 a 6 linhas, emoji no começo no máximo, fonte, aviso de não recomendação e 5 a 8 hashtags, sempre com #milhao.
- Postar no Instagram é com o usuário; a rotina só entrega as artes e as legendas. Não contratar nada pago.
