"""Resumo de dois produtos prontos. Não exibir previsões nem medições por local."""
from datetime import timedelta, timezone
from math import fsum, isfinite

from .product_check import (DECIMALS, LAG as CHECK, MARGIN, RAIN, SHIFTS as STARTS, check_expiry,
                            expires, valid_capture)
from .science.archive import utc

BRASILIA = timezone(timedelta(hours=-3))
SITES = 5
STEP = 10 ** -DECIMALS
SUM_TOLERANCE = 1e-8  # A soma usa leituras arredondadas a seis casas.
MODELS = {'google': 'Google Weather API', 'wn3': 'WeatherNext 3'}
STATUS = {'reserved': 'coleta reservada', 'waiting': 'aguardando medições',
          'scored': 'comparação concluída', 'expired': 'prazo expirado',
          'failed': 'falha na coleta', 'missing': 'dados ausentes',
          'insufficient': 'dados insuficientes', 'readiness': 'checagem de acesso'}
NOTICE = (
    "Google Maps Platform Weather API. Pluviômetros do Cemaden/MCTI. "
    "Google DeepMind WeatherNext 3 via [Open-Meteo](https://open-meteo.com/). "
    "© 2024-6 Google LLC, whose machine learning models were used to create the "
    "experimental data made available under the following licence terms "
    "https://storage.googleapis.com/weathernext-public/terms-of-use.pdf. This data is "
    "intended for experimental modelling only and is not intended, validated, or approved for real world use."
)


def _stamp(t, *, seconds=False):
    fmt = '%d/%m/%Y às %Hh%M' + ('min%Ss' if seconds else '')
    return (t.astimezone(BRASILIA).strftime(fmt + ' de Brasília')
            + t.astimezone(timezone.utc).strftime(' (' + fmt + ' UTC)'))


def _mm(value):
    return f'{round(value, 2) or 0:.2f}'.replace('.', ',')


def _compatible(total, wet, n):
    """Cada ocorrência exige ao menos RAIN e cada caso seco admite até RAIN - STEP."""
    return (total + SUM_TOLERANCE >= wet * RAIN
            and (wet > 0 or total <= n * (RAIN - STEP) + SUM_TOLERANCE))


def _check_score(row, start):
    """Recusar um resultado que não poderia ter sido produzido pelo ensaio."""
    if not all(row.get(k) for k in ('created', 'began', 'frozen', 'checked')):
        raise ValueError('Resultado sem horário de coleta ou de conferência')
    began, frozen, checked = (utc(row[k]) for k in ('began', 'frozen', 'checked'))
    if (utc(row['created']) > began or not valid_capture(start, began, frozen)
            or not start+CHECK <= checked < expires(row)):
        raise ValueError('Resultado fora da janela do turno')
    n = row['n']
    if (not all(type(row[k]) is int and 0 <= row[k] <= SITES
                for k in ('n', 'measured', 'common', 'google', 'wn3'))
            or not 2 <= n <= min(row['measured'], row['common'])
            or n < row['measured'] + row['common'] - SITES
            or row['common'] < row['google'] + row['wn3'] - SITES
            or row['common'] > min(row['google'], row['wn3'])):
        raise ValueError('Número de pares incompatível com a cobertura')
    total = row.get('observed_total_mm', 0)
    if type(total) not in (float, int) or not isfinite(total) or total < 0:
        raise ValueError('Total medido inválido')
    events = set()
    counts = [[row['wins'][key] for key in (*MODELS, 'ties')]]
    for key in MODELS:
        s = row['scores'][key]
        counts.append([s[k] for k in ('hit', 'false', 'miss', 'dry')])
        events.add(s['hit'] + s['miss'])
        absolute, bias = s['absolute'], s['bias']
        if (not all(type(v) in (int, float) and isfinite(v) for v in (absolute, bias))
                or abs(bias) > absolute):
            raise ValueError('Erros de volume incompatíveis')
        if 'observed_total_mm' in row and (absolute - bias) / 2 > total + SUM_TOLERANCE:
            raise ValueError('Déficit maior que o volume medido')
    if len(events) != 1 or any(not all(type(v) is int and v >= 0 for v in group)
                              or sum(group) != n for group in counts):
        raise ValueError('Contagens incompatíveis nos pares avaliados')
    if 'observed_total_mm' in row and not _compatible(total, next(iter(events)), n):
        raise ValueError('Total medido incompatível com as ocorrências de chuva')
    for key in MODELS:
        s = row['scores'][key]
        # Um falso exige excesso, uma perda exige déficit. Mesmo sem total
        # medido, cada cruzamento do limite custa pelo menos um passo.
        if ((s['absolute'] + s['bias']) / 2 + SUM_TOLERANCE < s['false'] * STEP
                or (s['absolute'] - s['bias']) / 2 + SUM_TOLERANCE < s['miss'] * STEP):
            raise ValueError('Erros incompatíveis com falsos sinais ou perdas')
        if ('observed_total_mm' in row
                and not _compatible(total + s['bias'], s['hit'] + s['false'], n)):
            raise ValueError('Viés incompatível com a quantidade de sinais')


def _dry_reference(scored, n):
    """Sempre zero nas mesmas observações, fora da disputa entre os produtos."""
    wet = sum(row['scores']['google'][k] for row in scored for k in ('hit', 'miss'))
    text = (f'Prever sempre zero deixaria passar todas as ocorrências de chuva ({wet}) '
            'e não geraria falsos sinais.')
    if not wet:
        text = 'Não houve chuva que atingisse o corte. Prever sempre zero evitaria falsos sinais.'
    if all('observed_total_mm' in r for r in scored):
        mae = fsum(r['observed_total_mm'] for r in scored) / n
        return text + f' O erro médio absoluto dessa referência seria {_mm(mae)} mm.'
    return text + ' O erro médio dessa referência está indisponível por falta de totais antigos.'


def _scores(scored, n):
    if not n:
        return ['**Ainda não há casos comparáveis.** A disponibilidade de uma previsão '
                'não informa se ela acertou.', '']
    lines = [f'**{n} casos comparáveis.** Cada caso reúne as duas previsões e a medição '
             'completa do mesmo local nas mesmas 12 horas.', '',
             '| Fonte | Erro médio absoluto (mm) | Viés médio (mm) | Menor erro |',
             '|---|---:|---:|---:|']
    amounts = ['### Chuva prevista a mais e a menos', '',
               '| Fonte | Excesso médio (mm) | Déficit médio (mm) |',
               '|---|---:|---:|']
    decisions = ['| Fonte | Chuva detectada | Falso aviso | Chuva perdida | Tempo seco correto |',
                 '|---|---:|---:|---:|---:|']
    for key, label in MODELS.items():
        values = [r['scores'][key] for r in scored]
        mae = fsum(v['absolute'] for v in values) / n
        bias = fsum(v['bias'] for v in values) / n
        # Partes positiva e negativa do mesmo erro, no conjunto inteiro de pares.
        excess, deficit = (mae + bias) / 2, (mae - bias) / 2
        amounts.append(f'| {label} | {_mm(excess)} | {_mm(deficit)} |')
        wins = sum(r['wins'][key] for r in scored)
        lines.append(f'| {label} | {_mm(mae)} | {_mm(bias)} | {wins} |')
        counts = [sum(v[name] for v in values) for name in ('hit', 'false', 'miss', 'dry')]
        decisions.append('| ' + label + ' | ' + ' | '.join(map(str, counts)) + ' |')
    ties = sum(r['wins']['ties'] for r in scored)
    ties_text = {0: 'Não houve empates.', 1: 'Houve um empate.'}.get(ties, f'Houve {ties} empates.')
    return lines + ['', 'Quanto menor o erro médio absoluto (MAE), mais perto ficou o volume '
                    'previsto do medido. Viés positivo indica excesso de chuva prevista e negativo, '
                    'falta. A última coluna conta os casos em que cada fonte ficou mais perto. '
                    f'{ties_text}', '', *decisions, '',
                    'Um falso aviso ocorre quando a previsão atinge o limite e a medição fica abaixo. '
                    'Uma perda é o inverso. Os resultados são descritivos e podem mudar com novas chuvas.', '',
                    _dry_reference(scored, n), '', *amounts, '',
                    'Uma previsão pode acertar que vai chover e errar muito o volume. '
                    'O excesso soma o que foi previsto a mais e o déficit soma o que foi previsto a menos. '
                    f'Dividimos cada soma pelos mesmos {n} casos. Antes do arredondamento, as duas '
                    'médias somadas dão o erro médio absoluto.', '']


def _schedule(trials, now):
    waiting = sorted(t for t, row in trials.items() if row['state'] == 'waiting')
    if waiting:
        start = waiting[0]
        check = start + CHECK
        timing = 'Conferência pendente desde' if check <= now else 'Próxima conferência a partir de'
        text = f'{timing} {_stamp(check)}.'
        if 'began' in trials[start]:
            limit = expires(trials[start])
            if now >= limit:
                return f'Prazo encerrado em {_stamp(limit, seconds=True)}. Falta registrar a expiração.'
            text += f' É preciso concluir antes de {_stamp(limit, seconds=True)}.'
        return text
    possible = next((t for t in STARTS if t not in trials and now < t - MARGIN), None)
    if possible:
        return ('Não há turno aguardando conferência. Se a próxima coleta formar pares, '
                f'a conferência poderá começar em {_stamp(possible + CHECK)}.')
    return 'Não há turno aguardando conferência. Fim do calendário de coletas.'


def _coverage(due, trials):
    """O mesmo calendário de turnos vencidos do placar, separado por horário."""
    lines = ['### Cobertura por turno', '',
             '| Horário de Brasília | Turnos previstos | Sem registro | Falhas de coleta | Pares avaliados / previstos | Chuvas nos pares |',
             '|---|---:|---:|---:|---:|---:|']
    breakdown = []
    expired = []
    for hour, label in ((7, '07h às 19h'), (19, '19h às 07h')):
        starts = [t for t in due if t.astimezone(BRASILIA).hour == hour]
        entries = [trials[t] for t in starts if t in trials]
        missing = len(starts) - len(entries)
        failed = sum(r['state'] == 'failed' for r in entries)
        lost = [r for r in entries if r['state'] == 'expired']
        if lost:
            turns = '1 turno' if len(lost) == 1 else f'{len(lost)} turnos'
            expired.append(f"- {label} · {turns} · "
                           f"{sum(r['common'] for r in lost)} casos com as duas previsões.")
        scored = [r for r in entries if r['state'] == 'scored']
        n = sum(r['n'] for r in scored)
        wet = sum(r['scores']['google'][k] for r in scored for k in ('hit', 'miss'))
        pairs = f'{n} / {len(starts)*SITES}' if starts else '—'
        lines.append(f'| {label} | {len(starts)} | {missing} | {failed} | {pairs} | {wet if n else "—"} |')
        if n:
            breakdown.append((label, scored, n, wet))
    lines += ['', 'Entram apenas os turnos que já podem ser conferidos. '
              'O traço indica ausência de dados. Um turno sem registro não indica falha do fornecedor. '
              'A última coluna conta a chuva medida nos pares avaliados.', '']
    if expired:
        lines += ['**Conferências fora do prazo**', '', *expired, '',
                  'Os dois produtos responderam nesses locais. O prazo de comparação venceu. '
                  'Esses casos ficam fora dos erros, dos acertos e das perdas.', '']
    if len(breakdown) == 1:
        lines += [f'**Só há resultados das {breakdown[0][0]}.** O outro período continua sem avaliação.', '']
    if len(breakdown) == 2:
        lines += ['| Turno | Produto | Erro médio absoluto (mm) | Falsos / secos | Perdas / chuvas |',
                  '|---|---|---:|---:|---:|']
        for label, scored, n, wet in breakdown:
            for key, product in MODELS.items():
                values = [r['scores'][key] for r in scored]
                mae = fsum(v['absolute'] for v in values) / n
                false = f"{sum(v['false'] for v in values)} / {n-wet}" if n > wet else '—'
                miss = f"{sum(v['miss'] for v in values)} / {wet}" if wet else '—'
                lines.append(f'| {label} | {product} | {_mm(mae)} | {false} | {miss} |')
        lines += ['', 'Cada período usa os mesmos pares para os dois produtos. '
                  'Sem casos secos ou sem chuva, a respectiva fração fica indisponível.', '']
    if breakdown:
        leads = [int((utc(r['start']) - utc(r['frozen'])).total_seconds() // 60)
                 for _, scored, _, _ in breakdown for r in scored]
        span = str(min(leads)) if min(leads) == max(leads) else f'{min(leads)} a {max(leads)}'
        lines += [f'As coletas pontuadas terminaram com **{span} minutos** de antecedência. '
                  'É o tempo até o início do turno. A hora de emissão pelo fornecedor pode ser anterior.', '']
    return lines


def validated_rows(rows, now):
    """Validar o mesmo arquivo público para o placar e a análise local de cobertura."""
    if now.utcoffset() is None:
        raise ValueError('Corte sem fuso horário')
    now = now.astimezone(timezone.utc)
    trials, checks = {}, []
    for r in rows:
        if any(utc(r[k]) > now for k in ('created', 'began', 'frozen', 'checked') if k in r):
            raise ValueError('Registro posterior ao corte. Use o arquivo disponível naquela data.')
        if r.get('smoke') or r['state'] == 'readiness':
            checks.append(r)
            continue
        start = utc(r['start'])
        if start not in STARTS:
            continue
        if start in trials:
            raise ValueError('Turno duplicado')
        check_expiry(r, now)
        if r['state'] == 'scored':
            _check_score(r, start)
        trials[start] = r
    return trials, checks


def markdown(rows, now):
    trials, checks = validated_rows(rows, now)
    now = now.astimezone(timezone.utc)
    due = [t for t in STARTS if t+CHECK <= now]
    closed = [trials[t] for t in due if t in trials]
    scored = [r for r in closed if r['state'] == 'scored']
    n = sum(r['n'] for r in scored)
    lines = ['# Chuva em 12 horas · Google Weather API e WeatherNext 3', '',
             f'Atualizado em {_stamp(now)}. O teste compara o volume de chuva em cinco locais '
             'nos turnos das 7h às 19h e das 19h às 7h, no horário de Brasília. '
             'Inícios de 21/12/2026 a 19/01/2027.', '',
             'Conta como chuva um volume de pelo menos **0,2 mm nas 12 horas**, tanto na previsão '
             'quanto na medição. Este teste não avalia probabilidades, a hora exata da chuva '
             'ou os avisos sonoros dos aplicativos.', '', *_scores(scored, n),
             '## Cobertura e horários', '',
             'A verificação pode começar duas horas após o fim do turno. O horário de publicação depende da chegada dos dados e da execução da rotina.', '']
    if due:
        lines.extend(_coverage(due, trials))
        last = due[-1]
        state = STATUS[trials[last]['state']] if last in trials else 'sem registro'
        lines.append(f'- Último turno com prazo de conferência atingido · início em {_stamp(last)} · {state}.')
        lines.append(f'- Dos {len(due)*SITES} casos previstos até esse turno, '
                     f'{sum(r.get("common", 0) for r in closed)} tinham as duas previsões, '
                     f'{sum(r.get("measured", 0) for r in closed)} tinham medição registrada e '
                     f'{n} entraram na comparação. Dados ausentes não contam como tempo seco.')
    unrecorded = [t for t in STARTS if t <= now and t not in trials]
    if unrecorded:
        lines.append(f'- Turnos já iniciados sem registro de coleta · {len(unrecorded)}. '
                     f'Último início em {_stamp(unrecorded[-1])}. '
                     'Sem registro, não é possível avaliar a disponibilidade dos produtos.')
    lines.append('- ' + _schedule(trials, now))
    if scored and scored[-1].get('checked'):
        checked = utc(scored[-1]['checked'])
        lines.append(f'- Último resultado registrado em {_stamp(checked)}.')
    if trials:
        t = max(trials)
        last = trials[t]
        lines.append(f'- Consultas registradas à API do Google nos turnos do teste · '
                     f'{sum(r.get("requests", 0) for r in trials.values())}.')
        lines.append(f'- Turno mais recente com registro · início em {_stamp(t)}, '
                     f'{STATUS[last["state"]]}. Previsões disponíveis em {last.get("google", 0)}/{SITES} '
                     f'locais para o Google e {last.get("wn3", 0)}/{SITES} para o WeatherNext 3.')
    if checks:
        test = checks[-1]
        lines += ['', '**Checagem de acesso, fora do teste.** '
                  f'Google em {test.get("google", 0)}/{SITES} locais e WeatherNext 3 em {test.get("wn3", 0)}/{SITES}. '
                  f'Locais em comum · {test.get("common", 0)}/{SITES}. '
                  f'Consultas à API do Google · {test.get("requests", 0)}. '
                  'Nenhum resultado dessa checagem entra nas comparações.']
    lines += ['', '[Método e critérios de comparação](https://github.com/antrologos/tempo-no-caminho/'
              'blob/main/lab/PRODUTOS.md)', '', NOTICE, '']
    return '\n'.join(lines)
