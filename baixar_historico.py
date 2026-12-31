"""Baixa o histórico da Mega-Sena pela API da Caixa e grava em dados/megasena.csv.

Só busca os concursos que ainda não estão no CSV.
"""
import csv
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

URL = 'https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena'
ARQUIVO = Path(__file__).parent / 'dados' / 'megasena.csv'
CAMPOS = ['concurso', 'data', 'd1', 'd2', 'd3', 'd4', 'd5', 'd6',
          'ganhadores_sena', 'premio_sena', 'ganhadores_quina', 'premio_quina',
          'ganhadores_quadra', 'premio_quadra', 'arrecadacao']


def buscar(concurso=None):
    url = f'{URL}/{concurso}' if concurso else URL
    for tentativa in range(6):
        try:
            requisicao = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
            with urllib.request.urlopen(requisicao, timeout=30) as resposta:
                return json.load(resposta)
        except Exception as erro:
            ultimo_erro = erro
            time.sleep(2 ** tentativa)
    print(f'falhou {url}: {ultimo_erro}')
    return None


def linha(dados):
    dezenas = sorted(int(d) for d in dados['listaDezenas'])
    if len(set(dezenas)) != 6 or not all(1 <= d <= 60 for d in dezenas):
        raise ValueError(f"dezenas inválidas no concurso {dados['numero']}: {dezenas}")
    faixas = {f['faixa']: f for f in dados['listaRateioPremio']}
    saida = [dados['numero'], dados['dataApuracao'], *dezenas]
    for faixa in (1, 2, 3):
        f = faixas.get(faixa, {})
        saida += [f.get('numeroDeGanhadores', ''), f.get('valorPremio', '')]
    return [str(v) for v in saida + [dados.get('valorArrecadado', '')]]


def main():
    linhas = {}
    if ARQUIVO.exists():
        with ARQUIVO.open(encoding='utf-8') as f:
            linhas = {int(r[0]): r for r in list(csv.reader(f))[1:]}
    ultimo = buscar()
    if ultimo is None:
        raise SystemExit('API da Caixa indisponível')
    faltam = [n for n in range(1, ultimo['numero'] + 1) if n not in linhas]
    with ThreadPoolExecutor(4) as executor:
        for numero, dados in zip(faltam, executor.map(buscar, faltam)):
            if dados and dados['numero'] == numero:
                linhas[numero] = linha(dados)
    ARQUIVO.parent.mkdir(exist_ok=True)
    with ARQUIVO.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(CAMPOS)
        w.writerows(linhas[n] for n in sorted(linhas))
    ausentes = [n for n in range(1, ultimo['numero'] + 1) if n not in linhas]
    print(f'{len(linhas)} concursos gravados; ausentes: {ausentes}')


if __name__ == '__main__':
    main()
