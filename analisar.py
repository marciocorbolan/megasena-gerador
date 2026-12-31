"""Analisa dados/megasena.csv. Uso: python3 analisar.py [sorteio|estrategias|popularidade]"""
import csv
import math
import random
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean, median, stdev

ARQUIVO = Path(__file__).parent / 'dados' / 'megasena.csv'
COMBINACOES = math.comb(60, 6)
CHANCE_QUADRA = 15 * math.comb(54, 2) / COMBINACOES
NUMEROS = range(1, 61)


def carregar():
    with ARQUIVO.open(encoding='utf-8') as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        r['dezenas'] = [int(r[f'd{i}']) for i in range(1, 7)]
    return linhas


def estatisticas(sorteios):
    n = len(sorteios)
    freq = Counter(d for s in sorteios for d in s)
    pares = Counter(p for s in sorteios for p in combinations(sorted(s), 2))
    e, ep = n / 10, n * 15 / 1770
    return (sum((freq[i] - e) ** 2 / e for i in NUMEROS),
            sum((pares[p] - ep) ** 2 / ep for p in combinations(NUMEROS, 2)),
            max(freq[i] for i in NUMEROS), min(freq[i] for i in NUMEROS))


def sorteio(linhas, simulacoes=1000):
    sorteios = [r['dezenas'] for r in linhas]
    n = len(sorteios)
    freq = Counter(d for s in sorteios for d in s)
    ordem = sorted(NUMEROS, key=lambda i: -freq[i])
    print(f'== SORTEIO: {n} concursos; esperado {n / 10:.0f} por número, desvio {math.sqrt(n * .09):.1f}')
    print('mais:', [(i, freq[i]) for i in ordem[:6]], 'menos:', [(i, freq[i]) for i in ordem[-6:]])
    real = estatisticas(sorteios)
    rng = random.Random(1)
    sim = [estatisticas([rng.sample(NUMEROS, 6) for _ in range(n)]) for _ in range(simulacoes)]
    for k, nome in enumerate(['qui2 números', 'qui2 pares', 'máximo', 'mínimo']):
        v = [s[k] for s in sim]
        cauda = sum(x <= real[k] if nome == 'mínimo' else x >= real[k] for x in v)
        print(f'{nome}: real {real[k]:.1f}, média simulada {mean(v):.1f}, p={(cauda + 1) / (simulacoes + 1):.3f}')
    rep = Counter(len(set(a) & set(b)) for a, b in zip(sorteios, sorteios[1:]))
    print('repetidas do concurso anterior (real/esperado):',
          {k: (rep[k], round((n - 1) * math.comb(6, k) * math.comb(54, 6 - k) / COMBINACOES, 1)) for k in range(5)})
    print('combinações sorteadas mais de uma vez:', n - len({tuple(sorted(s)) for s in sorteios}))


def estrategias(linhas, inicio=100):
    sorteios = [r['dezenas'] for r in linhas]
    rng = random.Random(2)
    freq, visto = Counter(), dict.fromkeys(NUMEROS, -1)
    acertos = {k: [] for k in ('mais frequentes', 'menos frequentes', 'mais atrasados', 'quentes (50 últimos)', 'aleatório')}
    for t, s in enumerate(sorteios):
        if t >= inicio:
            rec = Counter(d for x in sorteios[t - 50:t] for d in x)
            m = list(NUMEROS)
            rng.shuffle(m)
            jogos = {'mais frequentes': sorted(m, key=lambda i: -freq[i])[:6],
                     'menos frequentes': sorted(m, key=lambda i: freq[i])[:6],
                     'mais atrasados': sorted(m, key=lambda i: visto[i])[:6],
                     'quentes (50 últimos)': sorted(m, key=lambda i: -rec[i])[:6],
                     'aleatório': m[:6]}
            for k, j in jogos.items():
                acertos[k].append(len(set(j) & set(s)))
        for d in s:
            freq[d] += 1
            visto[d] = t
    n = len(sorteios) - inicio
    erro = math.sqrt(.54 * 54 / 59 / n)
    print(f'== ESTRATÉGIAS: {n} concursos; esperado 0,6 acerto, erro padrão {erro:.4f}; quadras esperadas {n * CHANCE_QUADRA:.1f}')
    for k, a in acertos.items():
        print(f'{k}: média {mean(a):.4f} (z={(mean(a) - .6) / erro:+.2f}), quadras ou mais: {sum(x >= 4 for x in a)}')


def resolver(a, b):
    n = len(b)
    m = [linha[:] + [v] for linha, v in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            for c in range(i, n + 1):
                m[r][c] -= f * m[i][c]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (m[i][n] - sum(m[i][c] * x[c] for c in range(i + 1, n))) / m[i][i]
    return x


def ajustar(dados):
    """Popularidade de cada número: regressão de log(quadras / esperadas) nas dezenas sorteadas."""
    base = mean(d['y'] for d in dados)
    a = [[0.0] * 60 for _ in NUMEROS]
    b = [0.0] * 60
    for d in dados:
        for i in d['dezenas']:
            b[i - 1] += d['y'] - base
            for j in d['dezenas']:
                a[i - 1][j - 1] += 1
    for i in range(60):
        a[i][i] += 1
    return resolver(a, b)


def correlacao(x, y):
    mx, my = mean(x), mean(y)
    return sum((p - mx) * (q - my) for p, q in zip(x, y)) / ((len(x) - 1) * stdev(x) * stdev(y))


def popularidade(linhas):
    # A API traz R$ 0,01 no concurso 994; o piso descarta valores assim.
    dados = [r for r in linhas if float(r['arrecadacao'] or 0) > 1000 and int(r['ganhadores_quadra'] or 0) > 0]
    # Custo por aposta estimado pela mediana móvel: absorve as mudanças de preço sem supor valores.
    custo = [float(r['arrecadacao']) * CHANCE_QUADRA / int(r['ganhadores_quadra']) for r in dados]
    for i, r in enumerate(dados):
        r['apostas'] = float(r['arrecadacao']) / median(custo[max(0, i - 20):i + 21])
        r['y'] = math.log(int(r['ganhadores_quadra']) / (r['apostas'] * CHANCE_QUADRA))
    for k in range(5):
        c = ajustar([r for i, r in enumerate(dados) if i % 5 != k])
        for r in dados[k::5]:
            r['previsto'] = sum(c[d - 1] for d in r['dezenas'])
    print(f'== POPULARIDADE: {len(dados)} concursos com arrecadação ({dados[0]["data"]} a {dados[-1]["data"]})')
    print(f'correlação previsto x real fora da amostra: {correlacao([r["previsto"] for r in dados], [r["y"] for r in dados]):.3f}')
    c = ajustar(dados)
    ordem = sorted(NUMEROS, key=lambda i: -c[i - 1])
    print('mais jogados:', [(i, f'{math.expm1(c[i - 1]):+.0%}') for i in ordem[:12]])
    print('menos jogados:', [(i, f'{math.expm1(c[i - 1]):+.0%}') for i in ordem[-12:]])
    print(f'média 1-31: {mean(c[:31]):+.3f}; média 32-60: {mean(c[31:]):+.3f}')
    dados.sort(key=lambda r: r['previsto'])
    t = len(dados) // 3
    for nome, g in (('impopular', dados[:t]), ('médio', dados[t:-t]), ('popular', dados[-t:])):
        esperado = sum(r['apostas'] for r in g) / COMBINACOES
        ganhadores = sum(int(r['ganhadores_sena']) for r in g)
        print(f'terço {nome}: ganhadores da sena {ganhadores}, esperados {esperado:.0f}, razão {ganhadores / esperado:.2f} '
              f'(±{math.sqrt(ganhadores) / esperado:.2f}); quadras real/esperado {mean(math.exp(r["y"]) for r in g):.2f}; '
              f'concursos com sena {sum(int(r["ganhadores_sena"]) > 0 for r in g)}/{len(g)}')


if __name__ == '__main__':
    partes = {'sorteio': sorteio, 'estrategias': estrategias, 'popularidade': popularidade}
    for nome in sys.argv[1:] or partes:
        partes[nome](carregar())
