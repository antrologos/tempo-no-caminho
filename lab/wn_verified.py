"""Verificação de volumes por recibos anteriores à hora-alvo. Só lê o arquivo local."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import re
import json

from . import extremes, operational as op, paired_sources as paired, sources as s
from . import wn_commit, wn_reference
from .collect import HOUR
from .route_eval import measured
from .science.archive import batches, numeric, read_batch, utc
from .science.metrics import ratio

LOCK = datetime(2027, 3, 29, tzinfo=s.UTC)
MATCH = HOUR/2


def _panels():
    sites, blocks, urls = {}, {}, {}
    for panel in (s.STATIONS, s.CEMADEN):
        code = s.digest(panel.read_bytes())
        points = s.read_panel(panel)
        for i in range(0, len(points), 10):
            chunk = points[i:i+10]
            if len(chunk) != 10:
                continue
            block = code, i
            for p in chunk:
                sites[p["point_id"]] = dict(p, network=op.NETWORK[panel.name], block=block)
            blocks[block] = tuple(p["point_id"] for p in chunk)
            # Um erro de rede no primeiro grupo muda a posição dos demais na
            # lista de requests. A URL fixa a identidade dos dez pontos.
            for h in range(1, 25):
                url = s.url_for("history", chunk, h).replace("forecast_hours=0", "forecast_hours=10")
                urls[code, url] = block
    return sites, blocks, urls


# Lote inaugural, gravado antes da primeira hora e fora do acervo de valores.
# O identificador fixa exatamente o arquivo de recibos publicado em 1731fdc.
INITIAL = "4706698663b5f6a27e025dcb7217167e3a706639d11e70b025df0cdc70651c5c"


def _issues(data, history, since, cut):
    path = data.parent / "experiments/wn3-bootstrap-v1/receipt.json"
    if not path.is_file():
        return history
    raw = path.read_bytes()
    if s.digest(raw) != INITIAL:
        raise ValueError("Recibo de implantação alterado")
    info = json.loads(raw)
    decision = utc(info["decision_at"])
    if not since-8*HOUR <= decision < cut:
        return history
    return sorted([*history, (decision, path, info)], key=lambda b: b[0])


def _select(history, urls, since, counts):
    """Fixar a tentativa mais recente antes de consultar histórico ou medições."""
    selected = {}
    for decision, file, info in history:
        # Falha sem recebimento não tem seis horários atribuíveis. Contar
        # consultas por fechamento, sem inventar uma previsão nem sobrescrever
        # um recibo válido de outra rodada.
        if since <= decision < LOCK:
            for error in info.get("errors", []):
                if error.get("wn3_requested") is True:
                    counts["wn3_failed_requests"] += 1
                    if error.get("retry_after"):
                        counts["wn3_failed_retries"] += 1
        for request in info.get("requests", []):
            if "wn3_receipts" not in request:
                continue
            if since <= decision < LOCK and request.get("retry_after"):
                counts["wn3_successful_retries"] += 1
            receipts = request["wn3_receipts"]
            block = urls.get((info["panel_sha256"], request["url"]))
            if (block is None or file.name != "receipt.json" and not re.fullmatch(r"hindcasts-(gauges|cemaden)-[0-9]{2}\.jsonl\.gz", file.name)
                    or request.get("recovery_for") or not isinstance(receipts, list) or len(receipts) != 6):
                raise ValueError("Origem ou formato inválido de recibos WeatherNext 3")
            received = utc(request["retrieved_at"])
            if received > decision:
                raise ValueError("Recibo anterior ao recebimento dos dados")
            for j, signature in enumerate(receipts):
                end = received.replace(minute=0, second=0, microsecond=0) + (2+j)*HOUR
                if not since <= end-HOUR < LOCK:
                    continue
                if not received <= decision < end-HOUR:
                    counts["late"] += 1
                    continue
                if signature is not None and (not isinstance(signature, str)
                                              or not re.fullmatch("[0-9a-f]{64}", signature)):
                    raise ValueError("Assinatura inválida no recibo WeatherNext 3")
                key = block, end
                if key in selected:
                    counts["superseded"] += 1
                    if selected[key][0] == decision:
                        raise ValueError("Recibo duplicado para o mesmo bloco e hora")
                selected[key] = decision, signature
    return selected


def _first(history, sites, attempted, since):
    """Preserva o primeiro retorno histórico por bloco, inclusive incompleto ou divergente."""
    first, latest = {}, {}
    for decision, path, info in history:
        grouped = defaultdict(list)
        for row in read_batch((decision, path, info), Counter()):
            site = sites.get(row["point_id"])
            if not site or site["block"][0] != info["panel_sha256"]:
                continue
            end = utc(row["valid_at"])
            key = site["block"], end
            received = utc(row["retrieved_at"])
            if end+HOUR > received or end-HOUR < since:
                continue
            # O último horário alcançado por qualquer bloco deste painel é
            # só um diagnóstico de atraso. Nunca autoriza trocar um retorno.
            panel = site["block"][0]
            latest[panel] = max(end, latest.get(panel, end))
            if key in attempted:
                grouped[key, received].append(row)
        for (key, received), rows in grouped.items():
            rank = received, decision, path.name
            if key not in first or rank < first[key][0]:
                signature = wn_commit.digest(rows) if len(rows) == 10 else None
                # Só guardar volumes quando o bloco inteiro coincidir. Nunca
                # juntar linhas de duas respostas para completar um bloco.
                values = None
                if signature and signature == attempted[key][1]:
                    values = {r["point_id"]: (r["values"]["p50_mm"], r["values"]["precipitation_mm"])
                              for r in rows}
                first[key] = rank, signature, values
    return first, latest


def _applications(data, files, panels, sites, slots, since, cut, counts):
    """Última fotografia elegível na vizinhança temporal de cada recibo."""
    seen = set()
    for batch in reversed(files["forecasts"]):
        decision, _, info = batch
        source = info["panel_sha256"]
        if panels[source] not in op.NETWORK:
            continue
        # Selecionar em cada lote antes de eliminar repetições. Uma previsão
        # muito posterior ao recibo não pode apagar a contemporânea.
        for meta, row, end, models in extremes.selected(
                {"forecasts": [batch]}, panels, data.parent/"benchmarks", sites, since, cut, counts):
            point = row["point"]
            key = point, end
            block = sites[point]["block"]
            slot = slots.get((block, end))
            if (not slot or block[0] != source or key in seen or abs(decision-slot[0]) > MATCH):
                continue
            seen.add(key)
            path = numeric(row["app"].get("median"), 0)
            value = numeric(models.get("best_match"), 0)
            if "volumes" in row and numeric(row["volumes"].get("best_match"), 0) != value:
                raise ValueError("Volume do Ponto incompatível com os dados arquivados")
            yield key, (path, value)


def assess(data, history, sites, urls, since, cut, counts, *, valid_until=None):
    """Usar os mesmos recibos e o mesmo primeiro retorno nos dois placares."""
    issues = _issues(data, history, since, cut)
    if valid_until is not None:
        # A semana de espera pode confirmar previsões, sem acrescentar tentativas.
        issues = [b for b in issues if since <= b[0] < valid_until]
    selected = _select(issues, urls, since, counts)
    if valid_until is not None:
        selected = {k:v for k,v in selected.items() if k[1]-HOUR < valid_until}
    ready = {key: value for key, value in selected.items() if key[1]+HOUR < cut}
    issued = {key: value for key, value in ready.items() if value[1] is not None}
    first, latest = _first(history, sites, issued, since) if issued else ({}, {})
    cases = Counter()
    verified = {}
    for key in issued:
        if key not in first:
            cases["missing_history"] += 1
            (panel, _), end = key
            if cut.replace(minute=0, second=0, microsecond=0) - end > 24*HOUR:
                cases["outside_lookback"] += 1
            elif panel not in latest or latest[panel] < end:
                cases["awaiting_history"] += 1
            else:
                cases["history_gap"] += 1
        elif first[key][1] is None:
            cases["incomplete"] += 1
        elif first[key][2] is None:
            cases["changed"] += 1
        else:
            verified[key] = first[key]
    pending = sum(signature is not None and key not in ready
                  for key, (_, signature) in selected.items())
    blocks = dict(attempts=len(selected), pending=pending, issued=pending+len(issued),
                  ready=len(ready), mature_receipts=len(issued), verified=len(verified),
                  missing_receipt=sum(sig is None for _, sig in selected.values()),
                  incomplete=cases["incomplete"], changed=cases["changed"],
                  missing_history=cases["missing_history"],
                  awaiting_history=cases["awaiting_history"], history_gap=cases["history_gap"],
                  outside_lookback=cases["outside_lookback"],
                  verified_rate=ratio(len(verified), len(issued)))
    return ready, verified, blocks


def history_status(blocks, counts):
    lines = []
    failures = counts.get("wn3_failed_requests", 0)
    retries = counts.get("wn3_successful_retries", 0)
    if failures or retries:
        lines += [f'A coleta em grupos de dez locais registrou respostas recuperadas na segunda '
                  f'tentativa ({retries}) e falhas finais ({failures}, incluindo '
                  f'{counts.get("wn3_failed_retries", 0)} após repetição). '
                  'As falhas sem resposta ficam fora da contagem de recibos por hora.', ""]
    if blocks["missing_history"]:
        lines += [f'Entre os blocos sem histórico, há {blocks["awaiting_history"]} à espera de que o painel '
                  f'alcance a hora avaliada, {blocks["history_gap"]} em horários já alcançados pelo painel '
                  f'e {blocks["outside_lookback"]} fora da janela regular de 24 h. '
                  'A verificação pode começar uma hora após o fim do intervalo. A coleta nacional tem '
                  'rodadas de seis em seis horas, sujeitas à cota disponível.', ""]
    return lines


def report(data, cut):
    if cut.utcoffset() is None:
        raise ValueError("Corte sem fuso horário")
    cut = min(cut.astimezone(s.UTC), LOCK)
    since = cut - timedelta(days=30)
    counts = Counter()
    files, panels = batches(data, since-8*HOUR, cut, counts)
    sites, groups, urls = _panels()
    history = [b for b in files["hindcasts"] if panels[b[2]["panel_sha256"]] in op.NETWORK]
    ready, verified, blocks = assess(data, history, sites, urls, since, cut, counts)
    apps = dict(_applications(data, files, panels, sites, ready, since, cut, counts)) if ready else {}
    gauges = op.observations(files, panels, sites, since, cut, counts) if ready else {}
    common, outside, channels = [], [], Counter()
    measured_total = without_app = verified_measured = 0
    for key in ready:
        block, end = key
        for point in groups[block]:
            site = sites[point]
            mm, channel = measured(gauges, point, site["network"], end, site)
            if mm is None:
                continue
            measured_total += 1
            path, value = apps.get((point, end), (None, None))
            without_app += path is None or value is None
            verified_measured += key in verified
            if key not in verified or path is None or value is None:
                outside.append(mm)
                continue
            p50, mean = verified[key][2][point]
            common.append(dict(site=point, end=end, mm=mm, path=path, point=value,
                               wn3_p50=p50, wn3_mean=mean))
            channels[channel] += 1
    n = len(common)
    return dict(schema=1, status="forward_receipts_only", publish_allowed=False,
                since=s.iso(since), as_of=s.iso(cut), blocks=blocks, counts=counts,
                opportunities=10*len(ready), measured=measured_total,
                measured_without_both_apps=without_app, verified_measured=verified_measured,
                common_n=n, coverage=ratio(n, 10*len(ready)), channels=channels,
                sites=len({r["site"] for r in common}), hours=len({r["end"] for r in common}),
                events=wn_reference._events([r["mm"] for r in common]),
                events_outside_common=wn_reference._events(outside), scores=wn_reference._scores(common))


def markdown(result):
    b = result["blocks"]
    n = result["common_n"]
    lines = ["## WeatherNext 3 · recibos de consultas antecipadas", "",
             "O laboratório guarda assinaturas dos blocos futuros e confere cada uma com o histórico público posterior. "
             "O relógio do coletor registra quando a consulta foi gravada. Ele não comprova a hora "
             "de publicação pelo fornecedor nem a publicação prévia do recibo no GitHub.", "",
             f'Há {b["issued"]} recibos de dez estações por hora, com {b["pending"]} pendentes. '
             f'Faltou recibo em {b["missing_receipt"]} tentativas. '
             f'Dos {b["mature_receipts"]} recibos com prazo vencido, {b["verified"]} coincidiram '
             f'por inteiro, {b["changed"]} divergiram, {b["incomplete"]} tinham retorno incompleto '
             f'e {b["missing_history"]} ficaram sem histórico.', "",
             *history_status(b, result["counts"]),
             "Usamos a primeira resposta histórica recebida ao menos uma hora após o fim do intervalo. "
             "O Caminho e o Ponto usam a última rodada do mesmo painel a até 30 minutos do recibo, "
             "arquivada antes do início da hora. **Há forte risco de viés** ao reter apenas blocos "
             "inalterados. Uma mudança em qualquer estação elimina o bloco inteiro. "
             "Este ensaio fica separado da comparação retrospectiva e não seleciona o modelo do aplicativo.", ""]
    if b["ready"]:
        lines += [f'Dos {result["opportunities"]} horários de estação com prazo vencido, '
                  f'{result["measured"]} tinham medição e {n} entraram na comparação '
                  f'({paired.pct(result["coverage"])}). '
                  f'Ficaram de fora {result["events_outside_common"]["rain"]} chuvas observadas, '
                  f'incluindo {result["events_outside_common"]["heavy"]} fortes.', ""]
    if not n:
        return "\n".join(lines + ["Ainda sem pares confirmados com medição e os dois aplicativos.", ""])
    lines += [f'Nos pares comuns houve {result["events"]["rain"]} horas com pelo menos 0,2 mm '
              f'e {result["events"]["heavy"]} com pelo menos 6 mm. Os limites se aplicam ao volume. '
              "O P50 é o volume mediano. As leituras do Cemaden são provisórias.", "",
              "| Fonte | Erro absoluto médio (mm) | Falsos ≥ 0,2 | Perdas ≥ 0,2 | Falsos ≥ 6 | Perdas ≥ 6 |",
              "|---|---:|---:|---:|---:|---:|"]
    for name, score in result["scores"].items():
        rain, heavy = score["rain"], score["heavy"]
        lines.append(f'| {wn_reference.LABELS[name]} | {paired.fmt(score["mae"], 3)} | '
                     f'{rain["false_alarms"]} | {rain["misses"]} | '
                     f'{heavy["false_alarms"]} | {heavy["misses"]} |')
    return "\n".join(lines) + "\n"
