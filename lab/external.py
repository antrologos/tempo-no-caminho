"""Comparações externas por produto, com denominadores independentes."""
from __future__ import annotations

import argparse
from pathlib import Path
from . import google_check, prospective, sources as s, wn_reference, wn_verified
from .collect import atomic, encode

LINK = '[Google Weather e WeatherNext 3 · resultados e cobertura](external.md)'


def report(data, cut, mode):
    # Nenhum valor do Google participa do ajuste ou da escolha de modelos.
    return dict(schema=1, as_of=s.iso(cut), publish_allowed=False,
                google_weather=google_check.summary(data.parent/'experiments'/google_check.NAME, cut, mode),
                wn3_verified=wn_verified.report(data, cut),
                wn3_history=wn_reference.report(data, min(cut, wn_verified.LOCK)),
                notice=prospective.NOTICE)


def markdown(r):
    g, v, h = r['google_weather'], r['wn3_verified'], r['wn3_history']
    return '\n'.join(['# Google Weather e WeatherNext 3', '',
        f"Corte em {r['as_of']} (UTC). Acompanhamento separado do ajuste estatístico.", '',
        '| Produto e teste | Casos pontuados | O que podemos verificar |', '|---|---:|---|',
        f"| Google Weather · minutos | {g['verified']} | {google_check.STATUS[g['status']]} |",
        f"| WeatherNext 3 · consulta antecipada | {v['common_n']} | Volume conferido após a hora. "
        f"{v['blocks']['pending']} blocos aguardando o fim do prazo. |",
        f"| WeatherNext 3 · histórico | {h['common_n']} | Volume recuperado depois da hora. Emissão desconhecida. |", '',
        'Cada linha tem um alvo próprio. Um mesmo ponto pode aparecer nos dois ensaios de volume. '
        'Os totais não se somam. Não há vencedor declarado.', '',
        google_check.markdown(g), wn_verified.markdown(v), wn_reference.markdown(h), '',
        '[Contribuição adicional do WeatherNext 3](wn_skill.md) · [Painel e som em viagem](live_replay.md) · [Curto prazo](nowcast.md) · [Chuva intensa](storm.md) · [Calibração](calibration.md)', '',
        '[Método e estado dos ensaios](https://github.com/antrologos/tempo-no-caminho/blob/main/lab/EXTERNAS.md)'
        ' · [Arquivo de resultados](external.json) · [Ensaio aberto de curto prazo](near-term.md)', '',
        'Cemaden e NOAA. '+r['notice'], ''])


START = "<!-- external-comparison -->"
END = "<!-- /external-comparison -->"
REPORTS = ("near-term", "shadow", "paired", "sources", "simplicity", "operational",
           "coverage", "routes", "extremes")


def include(output, r):
    """Associar os ensaios sem tocar nas previsões ou no código do protocolo registrado."""
    g, v, h = r["google_weather"], r["wn3_verified"], r["wn3_history"]
    block = (f"{START}\n> {LINK} · Corte da comparação externa em {r['as_of']}\n>\n"
             f"> **Google Weather** · {g['verified']} pares no teste de minutos. {google_check.STATUS[g['status']]}\n>\n"
             f"> **WeatherNext 3** · {v['common_n']} pares com consulta antecipada confirmada, "
             f"{v['blocks']['pending']} blocos de dez locais pendentes e {h['common_n']} pares históricos. "
             f"Os testes usam alvos diferentes.\n{END}\n\n")
    for name in REPORTS:
        path = output/(name+'.md')
        if not path.is_file():
            continue
        head, sep, body = path.read_text().partition('\n\n')
        if not sep or not head.startswith("# "):
            raise ValueError("Relatório sem título")
        if body.startswith(START):
            _, marker, body = body.partition(END+'\n\n')
            if not marker:
                raise ValueError("Quadro de comparações incompleto")
        atomic(path, (head+sep+block+body).encode())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--data', type=Path, required=True)
    cli.add_argument('--output', type=Path, required=True)
    cli.add_argument('--mode', choices=('no_key','enabled','disabled'), required=True)
    args=cli.parse_args()
    r=report(args.data,s.now(),args.mode)
    text=markdown(r)
    atomic(args.output/'external.json',encode(r))
    atomic(args.output/'external.md',text.encode())
    include(args.output,r)


if __name__=='__main__':
    main()
