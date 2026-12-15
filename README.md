# ARA 814 · Tipografia Criativa

![Demonstração do ARA 814](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 814 — caixa de tipos">

**Fontes, lettering e pôsteres tipográficos — compostos na grade, sem sair da sua máquina.**

O ARA 814 é um agente local e privado da família ARA (8xx Criação & Mídia).
Ele monta pôsteres tipográficos em SVG sobre uma grade modular, mede e quebra
texto por estimativa de largura de glifo, recomenda pares tipográficos e
analisa um texto para pôster (palavra-herói, ritmo e hierarquia sugerida).
Só stdlib do Python: sem rede, sem CDN, sem contas, sem nuvem.

![Caixa de tipos do ARA 814](assets/print.png)

## O que ele faz

- **Pôster tipográfico SVG 800×1131** (proporção A): grade de linhas de base,
  hierarquia pela escala modular, alinhamento à esquerda/centro/direita,
  4 temas (chumbo, papel, azul, verde) e lettering com contorno e offset —
  camadas deslocadas atrás da tinta, como prova de prelo.
- **Escala modular** a partir de 16 px: menor terça (1,2), maior terça (1,25),
  quarta perfeita (1,333), quinta perfeita (1,5) e proporção áurea (1,618),
  com tamanhos em px e rem.
- **Medição de texto**: largura estimada por classes de glifo (estreitos,
  largos, maiúsculas, dígitos) por família (serifa, sans, mono, display) e
  quebra de linhas gulosa que fatia palavras maiores que a linha.
- **Análise para pôster**: palavra-herói, média de letras, sílabas estimadas,
  ritmo (curto e percussivo / equilibrado / longo e solene), nível tipográfico
  e razão de escala sugeridos.
- **12 pares tipográficos** recomendados em 6 categorias (editorial, poster,
  tecnologia, convite, esporte, livro), com o contraste e o uso de cada par.

## Demo (valores conferidos)

`./bin/ara814 demo` é determinística e offline. Com o título
**“A tipografia respira”** e o subtítulo da demo, ela produz:

| Medida | Valor |
|---|---|
| Palavras do título | 3 |
| Palavra-herói | tipografia (10 letras) |
| Média de letras por palavra | 6,0 |
| Sílabas estimadas | 8 |
| Ritmo | equilibrado |
| Nível sugerido | display (razão áurea 1,618) |
| Largura do título em caixa alta a 64 px (display) | 849,36 px |
| Linhas do subtítulo em 656 px a 20 px | 2 linhas |
| Pôster gerado | 800×1131, 6.074 bytes de SVG |
| Escala maior terça (1,25) | 10,24 · 12,8 · **16** · 20 · 25 · 31,25 · 39,06 · 48,83 · 61,04 px |

![Escala modular gerada pelo próprio código](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só a biblioteca padrão).

```sh
./bin/ara814 demo
./bin/ara814 poster "A tipografia respira" \
  --subtitulo "Fontes, lettering e pôsteres tipográficos compostos na grade, sem sair da sua máquina." \
  --tema chumbo --alinhamento esquerda --razao 1.5 --saida poster.svg
./bin/ara814 pares poster
./bin/ara814 analisar "A tipografia respira"
./bin/ara814 escala --razao 1.25
./bin/ara814 grafico            # regenera assets/grafico.svg
./bin/ara814 serve              # caixa de tipos em http://127.0.0.1:8140
```

Ou pelos atalhos do `Makefile`: `make test`, `make demo`, `make grafico`,
`make serve`, `make assets`, `make check`.

## Interface web — a caixa de tipos

`./bin/ara814 serve` abre em **127.0.0.1:8140** (só localhost) uma gaveta
compartimentada de tipos de chumbo: clique nos tipos metálicos para compor o
título, edite título e subtítulo, troque tema, alinhamento e escala — a prova
do pôster é recomposta na hora pela API local, com a ficha da análise
(palavra-herói, ritmo, nível) e botão para baixar o SVG. Sem fonte externa,
sem CDN: HTML/CSS/JS inline servidos pelo próprio agente.

## API JSON (local)

| Rota | O que devolve |
|---|---|
| `GET /` | a caixa de tipos (HTML) |
| `GET /api/health` | `{"ok": true, "agente": "ARA 814 Tipografia Criativa"}` |
| `GET /api/demo` | a demonstração completa em JSON |
| `GET /api/pares?categoria=poster` | pares tipográficos da categoria |
| `GET /api/escala?razao=1.25` | degraus da escala modular |
| `POST /api/poster` | `{titulo, subtitulo, tema, alinhamento, razao}` → `{svg, bytes, analise}` |
| `POST /api/analisar` | `{texto}` → análise do texto |

## Testes

```sh
python3 -m unittest discover -s tests -v
```

15 testes cobrindo escala modular, largura estimada, quebra de linhas,
análise, pares, pôster (determinismo, escape de XML, temas), gráfico,
valores fixos da demo, CLI e servidor (health, página e `POST /api/poster`).

## Privacidade

Tudo roda na sua máquina: o servidor escuta só em 127.0.0.1, nenhum texto é
enviado para fora e não há dependências externas — apenas a stdlib do Python.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
