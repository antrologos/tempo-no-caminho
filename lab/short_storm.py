"""Sinal binário de 6 mm em cada uma de duas horas futuras, sem consultas de rede."""
from datetime import timedelta
from statistics import median

from . import lightning
from .science.archive import numeric, utc


MODEL = "forte-2h-v1"
LEVEL = 6.
MIN = timedelta(minutes=1)
HOURS = (1, 2)


def _valid_image(name, source, decision):
    if source.get("status") != "received":
        return False
    times = [utc(s) for s in source.get("ends", ())]
    if len(times) != 3 or not decision - 20*MIN <= times[2] <= decision:
        return False
    gaps = [b-a for a, b in zip(times, times[1:])]
    if name == "radar":
        return MIN <= gaps[0] <= 15*MIN and gaps[0] == gaps[1]
    return all(9*MIN <= d <= 11*MIN for d in gaps)


def _image(image, hour):
    """Usar o mesmo campo nas duas integrais. A diferença isola a segunda hora."""
    rates = image["rates"]
    if (len(rates) != 3 or numeric(rates[-1], 0) is None or rates[-1] > 500
            or numeric(image["persistence"]["60"], 0) != rates[-1]):
        return None
    flow = image["motion"]
    amount = None
    if (image["status"]["60"] == "ok" and numeric(flow["60"], 0) is not None
            and flow["60"] <= 500):
        if hour == 1:
            amount = flow["60"]
        elif image["status"]["120"] == "ok" and numeric(flow["120"], 0) is not None:
            if 0 <= flow["120"] - flow["60"] <= 500:
                amount = flow["120"] - flow["60"]
    recent = median(rates) if all(numeric(x, 0) is not None and x <= 500 for x in rates) else None
    return dict(motion=amount, recent=recent, latest=rates[-1])


def _estimate(images, gauge):
    # Primeiro o movimento validado, depois a taxa mediana dos três quadros.
    for method in ("motion", "recent"):
        for name in ("radar", "goes"):
            value = images.get(name, {}).get(method)
            if value is not None:
                if gauge is not None:
                    value = (value + gauge) / 2
                return value, name + "_" + method
    return (gauge, "gauge") if gauge is not None else (None, None)


def _alarm(value, support):
    if value is None:
        return None
    # Hipótese para a primeira hora. A presença de raios não equivale a mm.
    return value >= (LEVEL/2 if support else LEVEL)


def forecast(row, hour, sources, gauge=None, flashes=None):
    """Usa unicamente insumos anteriores ao início, sem receber o volume futuro."""
    if hour not in HOURS:
        raise ValueError("Hora de previsão inválida")
    images = {}
    for name in sources:
        image = _image(row[name], hour)
        if image is not None:
            images[name] = image
    value, method = _estimate(images, gauge)
    baseline = gauge
    if baseline is None:
        for name in ("goes", "radar"):
            if name in images:
                baseline = images[name]["latest"]
                break
    support = hour == 1 and flashes is not None and flashes > 0
    result = dict(method=method, mm=value, alarm=_alarm(value, support),
                  persistence=_alarm(baseline, False))
    # As comparações de contribuição são condicionadas à disponibilidade da fonte.
    if flashes is not None and hour == 1:
        result["without_glm"] = _alarm(value, False)
    if "radar" in images:
        no_radar = {k: v for k, v in images.items() if k != "radar"}
        result["without_radar"] = _alarm(_estimate(no_radar, gauge)[0], support)
    if method and method.endswith("_motion"):
        still = {k: dict(v, motion=None) for k, v in images.items()}
        result["without_motion"] = _alarm(_estimate(still, gauge)[0], support)
    return result


def issue(meta, rows, decision):
    """Previsões para anexar ao registro antes do fechamento da emissão."""
    sources = [k for k in ("goes", "radar") if _valid_image(k, meta[k], decision)]
    glm = meta["glm"]
    complete = (glm["status"] == "received" and glm.get("received") == lightning.SLOTS
                and decision-15*MIN <= utc(glm["latest"]) <= utc(glm["generated"]) <= decision)
    blu = meta["blu"]
    predictions = {}
    for point, row in rows.items():
        gauge = None
        native = blu["rows"].get(point)
        if (native and blu.get("status") == "received"
                and decision-15*MIN <= utc(native["end"]) <= utc(blu["retrieved"]) <= decision
                and numeric(native["mm"].get("15"), 0) is not None and native["mm"]["15"] <= 500):
            gauge = 4 * native["mm"]["15"]
        flashes = row.get("flashes") if complete else None
        predictions[point] = {str(h): forecast(row, h, sources, gauge, flashes) for h in HOURS}
    return dict(model=MODEL, rows=predictions)


def _score():
    return dict(hits=0, false=0, misses=0, correct_dry=0)


def _add(score, alarm, rain):
    if rain:
        score["hits" if alarm else "misses"] += 1
    else:
        score["false" if alarm else "correct_dry"] += 1


def _empty():
    return dict(closed=0, measured=0, observed_events=0, available=0, evaluated=0,
                events_without_signal=0, candidate=_score(), sources={}, comparisons={})


def new_window():
    groups = {k: _empty() for k in ("wet", "below", "missing")}
    return dict(_empty(), by_previous_hour=groups)


def add(window, forecast, observed, *, previous=None, **references):
    """Estratificar após a previsão pela hora encerrada no início de cada janela."""
    group = "missing" if numeric(previous, 0) is None else "wet" if previous >= .2 else "below"
    for key in ("persistence", "without_motion", "without_glm", "without_radar"):
        references[key] = forecast.get(key)
    _record(window, forecast, observed, references)
    _record(window["by_previous_hour"][group], forecast, observed, references)


def _record(window, forecast, observed, references):
    """Uma estação e hora. Cada referência é comparada só na sua interseção."""
    window["closed"] += 1
    alarm = forecast["alarm"]
    if alarm is not None:
        window["available"] += 1
        name = forecast["method"]
        window["sources"][name] = window["sources"].get(name, 0) + 1
    if numeric(observed, 0) is None:
        return
    wet = observed >= LEVEL
    window["measured"] += 1
    window["observed_events"] += int(wet)
    if alarm is None:
        window["events_without_signal"] += int(wet)
        return
    window["evaluated"] += 1
    _add(window["candidate"], alarm, wet)
    for key, baseline in references.items():
        if baseline is None:
            continue
        if key not in window["comparisons"]:
            window["comparisons"][key] = dict(pairs=0, reference=_score(), candidate=_score(),
                                              rescued=0, lost=0, avoided_false=0, added_false=0)
        comparison = window["comparisons"][key]
        comparison["pairs"] += 1
        _add(comparison["reference"], baseline, wet)
        _add(comparison["candidate"], alarm, wet)
        if baseline != alarm:
            if wet:
                comparison["rescued" if alarm else "lost"] += 1
            else:
                comparison["added_false" if alarm else "avoided_false"] += 1


def windows():
    return {str(h): new_window() for h in HOURS}


def markdown(report):
    lines = ["", "## Chuva forte em cada uma das duas próximas horas", "",
             f"Emissões com o teste {MODEL} · {report['issues']}. Cada hora exige pelo menos 6 mm. "
             "A segunda hora começa 60 minutos após o início da primeira. Os sinais são experimentais.",
             "", "| Painel | Hora | Medições / encerradas | Pares com sinal calculado | "
             "Acertos | Falsos | Perdas | Fortes sem previsão |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for area, hours in report["scores"].items():
        label = "Brasil" if area == "national" else "Blumenau"
        for h, entry in hours.items():
            score = entry["candidate"]
            values = " | ".join(str(score[k]) if entry["evaluated"] else "—"
                                for k in ("hits", "false", "misses"))
            lines.append(f"| {label} | {h} | {entry['measured']} / {entry['closed']} | "
                         f"{entry['evaluated']} | {values} | {entry['events_without_signal']} |")
    lines += ["", "O [JSON](nowcast.json) detalha a comparação com a persistência e a contribuição "
              "das fontes em `short_storm`. O recorte `by_previous_hour` separa as horas com e sem chuva "
              "anterior e as sem medição anterior, somente após a emissão. "
              "[Método e limites](https://github.com/antrologos/"
              "tempo-no-caminho/blob/main/lab/SHORT_STORM.md)", ""]
    return lines
