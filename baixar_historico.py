"""Baixa o histórico da Mega-Sena e grava em dados/megasena.csv.

Usa a API da Caixa. Se ela recusar o acesso (o que acontece no GitHub Actions), usa uma API pública alternativa.
Só busca os concursos que ainda não estão no CSV. Termina com erro se faltar algum ou se a fonte divergir do CSV.
"""
import csv
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError

URL_CAIXA = 'https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena'
URL_ALTERNATIVA = 'https://loteriascaixa-api.herokuapp.com/api/megasena'
ARQUIVO = Path(__file__).parent / 'dados' / 'megasena.csv'
CAMPOS = ['concurso', 'data', 'd1', 'd2', 'd3', 'd4', 'd5', 'd6',
          'ganhadores_sena', 'premio_sena', 'ganhadores_quina', 'premio_quina',
          'ganhadores_quadra', 'premio_quadra', 'arrecadacao']
GANHADORES_QUADRA = CAMPOS.index('ganhadores_quadra')


def baixar(url, tentativas=4):
    for tentativa in range(tentativas):
        try:
            requisicao = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': '*/*'})
            with urllib.request.urlopen(requisicao, timeout=20) as resposta:
                return json.load(resposta)
        except Exception as erro:
            ultimo_erro = erro
            if isinstance(erro, HTTPError) and erro.code in (401, 403, 404):
                break
            if tentativa < tentativas - 1:
                time.sleep(2 ** tentativa)
    print(f'falhou {url}: {ultimo_erro}')
    return None


def montar_linha(numero, data, dezenas, premios, arrecadacao):
    """premios: {faixa: (ganhadores, valor)}, em que a faixa 1 é a sena, a 2 a quina e a 3 a quadra."""
    datetime.strptime(data, '%d/%m/%Y')
    dezenas = sorted(int(d) for d in dezenas)
    if len(dezenas) != 6 or len(set(dezenas)) != 6 or not all(1 <= d <= 60 for d in dezenas):
        raise ValueError(f'dezenas inválidas no concurso {numero}: {dezenas}')
    linha = [int(numero), data, *dezenas]
    for faixa in (1, 2, 3):
        linha += premios.get(faixa, (0, 0.0))
    return [str(v) for v in linha + [arrecadacao or 0.0]]


def buscar_na_caixa(concurso=None):
    dados = baixar(f'{URL_CAIXA}/{concurso}' if concurso else URL_CAIXA)
    return dados and montar_linha(
        dados['numero'], dados['dataApuracao'], dados['listaDezenas'],
        {f['faixa']: (f['numeroDeGanhadores'], f['valorPremio']) for f in dados['listaRateioPremio']},
        dados.get('valorArrecadado'))


def buscar_na_alternativa(concurso=None):
    dados = baixar(f"{URL_ALTERNATIVA}/{concurso or 'latest'}")
    return dados and montar_linha(
        dados['concurso'], dados['data'], dados['dezenas'],
        {f['faixa']: (f['ganhadores'], f['valorPremio']) for f in dados['premiacoes']},
        dados.get('valorArrecadado'))


def escolher_fonte():
    for nome, buscar in (('Caixa', buscar_na_caixa), ('API alternativa', buscar_na_alternativa)):
        ultimo = buscar()
        if ultimo:
            print(f'fonte: {nome}; último concurso: {ultimo[0]}')
            return buscar, ultimo
    raise SystemExit('Nenhuma fonte de resultados respondeu.')


def tem_premiacao(linha):
    # Todo concurso já apurado tem ganhadores da quadra; zero indica premiação ainda não divulgada.
    return int(linha[GANHADORES_QUADRA] or 0) > 0


def main():
    linhas = {}
    if ARQUIVO.exists():
        with ARQUIVO.open(encoding='utf-8') as f:
            linhas = {int(r[0]): r for r in list(csv.reader(f))[1:]}
    buscar, ultimo = escolher_fonte()

    if linhas:
        gravado = linhas[max(linhas)]
        conferido = buscar(gravado[0])
        if not conferido or conferido[:8] != gravado[:8]:
            raise SystemExit(f'A fonte não confirma o concurso {gravado[0]}, já gravado. Nada foi alterado.')

    fim = int(ultimo[0])
    if not tem_premiacao(ultimo):
        print(f'concurso {fim} ainda sem premiação divulgada; fica para a próxima execução')
        fim -= 1
    faltam = [n for n in range(1, fim + 1) if n not in linhas]
    novos = 0
    with ThreadPoolExecutor(4) as executor:
        for numero, linha in zip(faltam, executor.map(buscar, faltam)):
            if linha and int(linha[0]) == numero and tem_premiacao(linha):
                linhas[numero] = linha
                novos += 1

    if novos:
        ARQUIVO.parent.mkdir(exist_ok=True)
        with ARQUIVO.open('w', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(CAMPOS)
            w.writerows(linhas[n] for n in sorted(linhas))
    print(f'{novos} concursos novos; {len(linhas)} no total')
    ausentes = [n for n in range(1, fim + 1) if n not in linhas]
    if ausentes:
        raise SystemExit(f'Faltam concursos: {ausentes}')


if __name__ == '__main__':
    main()
