"""Cria relatório em Markdown só com o JSON agregado da comparação horária."""
import argparse
import json
from pathlib import Path

from ..collect import atomic


def num(value, precision=0):
    return f'{value:,.{precision}f}'.translate(str.maketrans(',.', '.,'))


def relative(part, total):
    return num(100*part/total, 1)+'%' if total else '—'


def interval(r, field, precision=3):
    if not r['ci']:
        return "blocos insuficientes"
    return " a ".join(num(x, precision) for x in r['ci'][field])


def table(labels, rows):
    def line(values):
        return '| ' + ' | '.join(str(x) for x in values) + ' |'
    return '\n'.join([line(labels), line(['---'] + ['---:']*(len(labels)-1)),
                      *(line(row) for row in rows)])


def change(result):
    return [num(result['delta'][k]) for k in ('false', 'misses')]


def comparison(label, s):
    return [label, num(s['alerts']), num(s['hits']), num(s['false']), num(s['misses']),
            relative(s['false'], s['alerts']), relative(s['hits'], s['wet']), num(s['brier'], 6)]


def comparison_table(m, frozen=None):
    rows = [comparison('GFS', m['base']), comparison('GFS + WeatherNext 3', m['combo']),
            comparison('Combinação com mesma quantidade de avisos', m['equal'])]
    if frozen:
        rows.append(comparison('Combinação com limite definido no 1º semestre', frozen['combo']))
    return table(['Ajuste', 'Avisos', 'Acertos de chuva', 'Falsos', 'Perdas',
                  '% dos avisos falsos', '% das chuvas detectadas', 'Brier ↓'], rows)


def breakdown(groups):
    return table(['Recorte', 'Horas', 'Chuvas', 'Falsos GFS', 'Falsos combinação',
                  'Perdas GFS', 'Perdas combinação', 'Δ falsos', 'Δ perdas'],
                 ([name, num(g['n']), num(g['wet']), num(g['base']['false']), num(g['combo']['false']),
                   num(g['base']['misses']), num(g['combo']['misses']), *change(g)]
                  for name, g in groups if g))


def conclusion(d):
    if not d['ci']:
        return 'Ainda faltam blocos para avaliar a incerteza.'
    if all(d['ci'][k][1] < 0 for k in ('false_per_1000', 'misses_per_1000')):
        return 'Há evidência de redução dos dois erros neste recorte.'
    if d['false'] < 0 and d['misses'] < 0:
        return 'As duas contagens caíram na amostra, mas a incerteza impede confirmar melhora conjunta.'
    return 'A combinação não reduziu simultaneamente os dois tipos de erro neste recorte.'


def pilot_table(r):
    pilot = r.get("pilot24", {}).get("rolling", {})
    if not pilot.get("events"):
        return ""
    rows = []
    for group, title in (("temporal","Locais conhecidos"), ("spatial","Áreas reservadas")):
        cases = pilot["events"]["0.2"][group]
        for version, label in (("gfs","GFS"), ("gfs_wn3","GFS + WeatherNext 3")):
            s = cases[version]
            if s:
                rows.append([title, label, *(num(s[k]) for k in ("n","wet","hits","false","misses"))])
    return f"""## O que aconteceu com o piloto de 24 horas?

Com o calendário ampliado do GFS, o protocolo do [piloto](RESULTADOS.md) tem {pilot['folds']} datas de prova após duas iniciais de treino. Em cada rodada, os dois ajustes usam os mesmos casos anteriores de +24 h. O treino desse exercício é progressivo. Ele não se mistura ao treino fixo de 2024–2025 nem ao teste principal. Não some as tabelas.

{table(['Área','Modelo','Horas','Chuvas','Detecções','Falsos','Perdas'], rows)}
"""


def render(r):
    rain, strong = r['events']['0.2'], r['events']['6.0']
    main = rain['primary']
    d, fixed = main['delta'], main['delta_equal']
    option = rain['match_history']
    coverage = r['coverage']
    trial = coverage['primary']
    check = rain['frozen_primary']
    all_hours = coverage['all']
    train = coverage['train']
    status = ('Calendário completo' if len(r['calendar']) == r['planned'] and all(
        x['valid'] for x in r['calendar']) else 'Amostra parcial')
    leads = sorted(rain['lead'], key=int)
    subgroups = [('Todas as horas novas de 2026', rain['all']),
                 ('Ciclos de janeiro a junho', rain['first_half']),
                 ('Ciclos de julho a novembro', main),
                 ('Setembro a novembro', rain['after_release']),
                 ('Áreas fora da reserva, jul–nov', rain['outside_reserve']),
                 ('Áreas reservadas, jul–nov', rain['reserved']),
                 ('Triagem adicional de zeros, jul–nov', rain['screen']),
                 ('Treino só no primeiro semestre, jul–nov', rain['recent'])]
    def uncertainty(label, delta):
        return [label, num(delta['false']), interval(delta, 'false_per_1000'),
                num(delta['misses']), interval(delta, 'misses_per_1000')]
    reserve = rain['frozen_reserved']['delta']
    def tol(e):
        return breakdown([(relative(float(k), 1), e['cutoffs'][k])
                          for k in sorted(e['cutoffs'], key=float)])
    primary_leads = [(f'+{int(h)} h · término às {int(h)%24:02d} UTC', rain['lead'][h]['primary'])
                     for h in leads]
    regions = [(key, rain['region'][key]['primary']) for key in ('N','NE','CO','SE','S')
               if key in rain['region']]
    alternatives = [('GFS · treino nos mesmos pares', main['base']),
                    ('GFS · treino com todas as horas disponíveis', rain['vs_long_gfs']['base']),
                    ('Apenas WeatherNext 3 calibrado', rain['vs_wn3']['base']),
                    ('GFS + WeatherNext 3', main['combo'])]
    return f"""# O WeatherNext 3 ajuda a errar menos nos avisos de chuva?

20/12/2026 · [Protocolo](PROTOCOLO-WN3.md) · [Dados e datas exatas](comparacao-wn3.json) · [Reprodução](README.md#ampliação-do-weathernext-3)

**{conclusion(d)}** A prova principal usa {num(trial['n'])} pares de {trial['sites']} estações entre julho e novembro de 2026. Choveu em {num(trial['rain'])} deles. Cada caso corresponde a uma estação durante uma hora. Foram simulados avisos para pelo menos 0,2 mm de chuva, com limite de 30% de probabilidade para os dois modelos.

{comparison_table(main, check)}

**O que mudou nas mesmas horas.** A combinação recuperou {num(d['rescued'])} chuvas perdidas pelo GFS e deixou escapar {num(d['lost'])} que ele detectava. Evitou {num(d['avoided_false'])} avisos falsos e criou {num(d['added_false'])} novos. A proporção de avisos falsos e a quantidade de falsos avisos respondem a perguntas diferentes. A proporção pode cair mesmo com aumento da quantidade.

## Até onde vai a evidência

As diferenças têm o sinal da combinação menos o GFS. Valores negativos favorecem a combinação. Os intervalos são para a variação **a cada mil horas avaliadas**. Reamostramos em pares {d['blocks']} blocos de duas semanas. Os intervalos bilaterais de 97,5% protegem a conclusão conjunta sobre dois tipos de erro no teste principal. Os outros testes são exploratórios.

{table(['Regra', 'Δ falsos', 'Intervalo por mil', 'Δ perdas', 'Intervalo por mil'],
       [uncertainty('30% nos dois modelos', d), uncertainty('Mesma quantidade', fixed),
        uncertainty('Limite do primeiro semestre', check['delta'])])}

- **Mesma quantidade de avisos.** Para cada horário de previsão, a combinação escolhe os pontos de maior risco, mantendo a quantidade de avisos do GFS. {conclusion(fixed)} Cada acerto a mais necessariamente retira um falso e uma perda. Houve empate na fronteira em {main['equal']['boundary_ties']} grupos. Essa simulação mede a capacidade de ordenar riscos e depende do conjunto de estações avaliadas.
- **Limite do primeiro semestre.** Em {num(option['n'])} casos anteriores, fora das áreas reservadas, o limite de {relative(option['cutoff'],1)} gerou {num(option['combo_alerts'])} avisos da combinação ante {num(option['base_alerts'])} do GFS a 30%. Esse limite ficou fixo para julho a novembro. {conclusion(check['delta'])}
- **Qualidade das probabilidades.** A diferença de Brier foi {num(d['brier'],6)} com intervalo de 95% de {interval(d,'brier',6)}. Menor é melhor. A pontuação mede o erro das probabilidades em todas as horas, inclusive as secas. Ela não garante melhores decisões em um limite específico.

## Combinar ou usar uma fonte sozinha?

Resultados nas mesmas horas da prova principal, com o corte de 30%. O WeatherNext 3 isolado usa a média e o percentil 90 como entradas de uma calibração experimental. O GFS com treino ampliado usa {num(r['long_train']['n'])} exemplos. As outras três versões usam {num(train['n'])} cada.

{table(['Versão', 'Avisos', 'Acertos de chuva', 'Falsos', 'Perdas', '% dos avisos falsos', '% das chuvas detectadas', 'Brier ↓'],
       [comparison(k,s) for k,s in alternatives])}

Contra o GFS de treino ampliado, as diferenças de contagem foram {num(rain['vs_long_gfs']['delta']['false'])} falsos e {num(rain['vs_long_gfs']['delta']['misses'])} perdas. O intervalo dos falsos foi de {interval(rain['vs_long_gfs']['delta'],'false_per_1000')} por mil. Contra o WeatherNext 3 isolado, as diferenças foram {num(rain['vs_wn3']['delta']['false'])} falsos e {num(rain['vs_wn3']['delta']['misses'])} perdas. A diferença de Brier frente a ele tem intervalo de {interval(rain['vs_wn3']['delta'],'brier',6)}.

## Onde a combinação melhora ou piora

{breakdown(subgroups)}

O diagnóstico com limite de {relative(option['cutoff'],1)} variou entre locais. Nas áreas reservadas, a diferença foi de {num(reserve['false'])} avisos falsos e {num(reserve['misses'])} perdas. Uma redução na soma nacional pode esconder piora em parte das estações.

### Prazo desde a inicialização e término da hora prevista, julho a novembro

{breakdown(primary_leads)}

Todos os ciclos começaram às 00 UTC. O prazo e o horário do dia variam juntos. A publicação prevista pelo Google ocorre cerca de 7h45 depois da inicialização. Um prazo nominal de 12 horas representa cerca de 3h15 até o início da hora prevista, antes de outros atrasos.

### Regiões, julho a novembro

{breakdown(regions)}

Os totais nacionais dão o mesmo peso a cada par disponível. A amostra concentra mais observações nas regiões com mais estações em funcionamento. Ver também os recortes por mês e hora solar no arquivo de dados.

### Mudança de limite de aviso, julho a novembro

{tol(rain)}

### Pancadas de pelo menos 6 mm em uma hora, julho a novembro

Foram medidas {num(trial['heavy'])} pancadas. A coluna de chuvas nesta tabela conta somente os eventos com pelo menos 6 mm. O limite de 30% pode deixar de sinalizar fenômenos raros.

{tol(strong)}

{pilot_table(r)}
## O que foi possível recuperar

{status} · {len(r['calendar'])} de {r['planned']} horários do WeatherNext 3 e {r['gfs']['runs']} ciclos semanais do GFS. A base anual de treino de 2024 e 2025 tem {train['cycles']} ciclos. Os {all_hours['cycles']} ciclos novos de 2026 forneceram {num(all_hours['n'])} pares em {all_hours['sites']} estações. A prova de julho a novembro abrange {trial['cycles']} ciclos. As datas de 24 h do [piloto anterior](RESULTADOS.md) ficaram fora deste ensaio. As observações são do INMET, sujeitas a revisões e lacunas. Os medidores não foram substituídos por previsões.

A série anterior ao lançamento do modelo foi reconstruída. Mesmo para datas posteriores, o arquivo não comprova entrega antecipada. Os resultados dizem respeito a estações e horas amostradas, sem avaliação direta de viagens ou dos avisos vistos pelos usuários. Nenhum peso ou limite dos aplicativos foi alterado.

[NOAA NWS NCEP GFS data processed by dynamical.org from NOAA Open Data Dissemination archives.](https://dynamical.org/catalog/noaa-gfs-forecast/) [Google WeatherNext 3 from dynamical.org.](https://doi.org/10.5281/zenodo.18777399) Recortes históricos, conversão para mm e agregações sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
"""


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    atomic(args.output, render(json.loads(args.data.read_text(encoding='utf-8'))).encode('utf-8'))
