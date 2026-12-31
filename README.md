# Mega-Sena: gerador de jogos e histórico

![Quadro com os 60 números da Mega-Sena e quantas vezes cada um saiu, ao lado de dois jogos gerados](docs/images/apresentacao.png)

*O quadro mostra quantas vezes cada número saiu; os cartões, jogos gerados com custo e popularidade estimada.*

Aquele projeto que muito programador já cogitou ou já foi solicitado a fazer: "já que você mexe com 'computador', faz um
programa pra ganhar na Mega-Sena". Sem bola de cristal e sem bug na Caixa — só números aleatórios bem organizados e a
esperança renovada a cada concurso.

Página para consultar o histórico da Mega-Sena, gerar jogos e entender as chances reais de ganhar, com scripts em
Python para baixar os resultados e analisá-los.

**Acesse:** <https://marciocorbolan.github.io/megasena-gerador/>

> **Nenhum modo de geração aumenta a chance de ganhar.** Toda aposta de 6 números tem 1 chance em 50.063.860 de
> acertar a sena.

## O que a página faz

- **Consulta:** quantas vezes e em que datas cada número saiu, e quais números da sequência já saíram juntos.
- **Período:** limita a consulta e o gerador a um intervalo de meses, por exemplo de dezembro de 2022 a dezembro de
  2023.
- **Gerador de jogos:** até 100 jogos de 6 a 20 números, com custo e chance de sena, quina e quadra. O botão "Copiar
  jogos" copia todos de uma vez.
- **Análise de cada jogo:** popularidade estimada, melhor resultado no período e alertas de padrão (números seguidos,
  colunas, diagonais, datas).
- **Simulação:** quanto um jogo teria ganhado e custado se repetido em todos os concursos do período.
- **Entenda os números:** conclusões da análise estatística, em linguagem simples.

### Modos de geração

| Modo | De onde vêm os números |
|---|---|
| Mais sorteados | Dos que mais saíram no período escolhido |
| Menos sorteados | Dos que menos saíram no período escolhido |
| Mais e menos sorteados | Dos dois grupos, na proporção definida |
| Menos apostados pelas pessoas | Dos que menos gente joga, estimados com todo o histórico |
| Aleatório puro | De todos os 60 números |

O modo "Menos apostados pelas pessoas" não muda a chance de ganhar, mas tende a dividir o prêmio com menos gente.

## Como usar

Basta abrir o [site](https://marciocorbolan.github.io/megasena-gerador/). Para rodar no seu computador, é preciso ter um
navegador atual e o Python 3, sem instalar mais nada:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Depois, acesse <http://localhost:8000>. Se o `index.html` for aberto com dois cliques, o navegador bloqueia a leitura
automática do histórico, e a página pede para escolher o arquivo `dados/megasena.csv`.

## Atualizar os resultados

O site se atualiza sozinho uma vez por dia, de manhã cedo, pelo workflow "Atualiza o site" do GitHub Actions. Para
atualizar na hora, abra a aba **Actions** do repositório, escolha esse workflow e clique em **Run workflow**.

O workflow não faz commits: os resultados novos vão só para o site, e o `dados/megasena.csv` do repositório pode ficar
mais antigo. Para atualizá-lo no seu computador:

```bash
python3 baixar_historico.py
```

O script baixa só os concursos que ainda não estão no arquivo. Ele usa a API da Caixa e, se ela recusar o acesso (como
acontece no GitHub Actions), uma [API pública alternativa](https://loteriascaixa-api.herokuapp.com/api/megasena/latest),
que não é oficial.

## Refazer a análise estatística

```bash
python3 analisar.py                # todas as partes
python3 analisar.py popularidade   # só uma: sorteio, estrategias ou popularidade
```

Mostra os resultados no terminal, sem alterar arquivos. Os textos de "Entenda os números" são fixos, baseados nos
concursos 1 a 3099 (até 15/12/2026), e não mudam ao rodar o script.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `index.html` | A página completa (HTML, CSS e JavaScript, sem dependências) |
| `baixar_historico.py` | Baixa os resultados |
| `analisar.py` | Análise estatística |
| `dados/megasena.csv` | Histórico: data, dezenas, ganhadores, prêmios e arrecadação |
| `docs/images/apresentacao.png` | Imagem do README e da prévia do link |
| `LICENSE` | Licença MIT |

## Limitações

- O preço da aposta vem preenchido com R$ 6,00 (dezembro de 2026) e pode ser alterado na página.
- A popularidade é uma estimativa, feita a partir dos ganhadores da quadra e da arrecadação. A arrecadação não consta
  em cerca de um terço dos concursos, todos de até 2009, que ficam fora dessa conta.
- A simulação usa um preço único para todos os concursos e prêmios sem correção pela inflação.

## Jogo responsável

Este projeto é informativo e não incentiva apostas. Na média, quem joga perde dinheiro: aposte só o que não vai fazer
falta, e nunca para recuperar perdas ou pagar dívidas. Apostas são proibidas para menores de 18 anos.

Se o jogo estiver causando problemas, procure ajuda gratuita:

- [Jogadores Anônimos](https://jogadoresanonimos.com.br): grupos de apoio, presenciais e virtuais.
- **SUS:** nas Unidades Básicas de Saúde, nos
  [CAPS](https://www.gov.br/saude/pt-br/composicao/saes/desmad/raps/caps) ou por vídeo, no aplicativo Meu SUS Digital.
- [CVV](https://cvv.org.br): apoio emocional pelo telefone 188, 24 horas por dia.

## Licença

O código está sob a [licença MIT](LICENSE). Ela não abrange os resultados em `dados/megasena.csv`, que são divulgados
pela Caixa Econômica Federal.

Projeto independente, sem vínculo com a Caixa Econômica Federal. Confira sempre os resultados e preços nos canais
oficiais.
