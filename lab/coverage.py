"""Disponibilidade instrumental, independentemente da previsão ou da ocorrência de chuva."""
from collections import Counter, defaultdict
from datetime import timedelta
import argparse
from pathlib import Path

from . import cemaden, sources as s
from .collect import HOUR, atomic, encode
from .science.archive import batches, hour_matches, numeric, read_batch, utc

FIELDS = ("precipitation_mm", "temperature_c", "dew_point_c", "relative_humidity_pct",
          "wind_speed_kmh", "gust_kmh")
GROUP_NAMES = {"original": "Painel original", "extra": "Ampliação"}


def panel():
    points = {}
    for network, group, sites in (("INMET", "original", s.stations()),
                                  ("Cemaden", "original", cemaden.points()),
                                  ("Cemaden", "extra", cemaden.extra_points())):
        for point in sites:
            if point["point_id"] in points:
                raise ValueError("ponto duplicado")
            points[point["point_id"]] = dict(point, network=network, group=group)
    return points


def _recovery_requests(info, begin, end, counts):
    """Contar tentativas por hora válida, mesmo quando o servidor devolve 404."""
    found = set()
    for items, error in ((info["requests"], False), (info["errors"], True)):
        for request in items:
            if not request.get("recovery"):
                continue
            stamp = utc(request["valid_at"])
            if begin < stamp <= end:
                counts["wis2_recovery_attempts"] += 1
                if error:
                    counts["wis2_recovery_errors"] += 1
                elif request.get("status") == 404:
                    counts["wis2_recovery_not_found"] += 1
                elif request.get("records"):
                    found.add((request["wmo_id"], stamp))
    return found


def _rain(values):
    mm = numeric(values.get("precipitation_mm"), 0)
    return mm if mm is not None and mm <= 500 else None


def _cemaden_summary(manifests, cutoff):
    """Contar consultas das últimas 24 h, separadas das horas medidas."""
    groups = {key: dict(batches=0, responses=0, no_recent_measurement=0,
                        transport_errors=0, other_errors=0, interrupted=0, pending=0,
                        without_response=0, last_without_response=None) for key in GROUP_NAMES}
    for decision, group, info in manifests:
        if not cutoff-24*HOUR < decision <= cutoff:
            continue
        g = groups[group]
        g["batches"] += 1
        g["responses"] += len(info["requests"])
        errors = Counter(e["reason"] for e in info["errors"])
        # O coletor salva uma resposta mesmo quando o sensor não tem leituras recentes.
        g["no_recent_measurement"] += errors.pop("sem medição recente", 0)
        if errors.pop("coleta interrompida", 0):
            g["interrupted"] += 1
            g["pending"] += sum(e["pending"] for e in info["errors"]
                                if e["reason"] == "coleta interrompida")
        transport = sum(errors.pop(reason, 0) for reason in (
            "URLError", "TimeoutError", "ConnectionError", "ConnectionResetError",
            "ConnectionRefusedError", "ConnectionAbortedError", "BrokenPipeError"))
        other = sum(errors.values())
        g["transport_errors"] += transport
        g["other_errors"] += other
        if not info["requests"] and (transport or other):
            g["without_response"] += 1
            # Os lotes vêm em ordem de decisão, inclusive os que não têm linhas.
            g["last_without_response"] = s.iso(decision)
    return groups


def readings(root, points, end, cutoff, counts, *, cemaden_manifests=None):
    """Última revisão conhecida no corte. Prioridade do instrumento sobre a retransmissão."""
    begin = end - 720*HOUR
    files, names = batches(root, begin, cutoff + timedelta(microseconds=1), counts)
    direct, archive, recovered = {}, {}, set()
    for kind, prefix, csv in (("inmet", "inmet-wis2-", s.STATIONS),
                              ("cemaden", "cemaden-", s.CEMADEN),
                              ("ghcnh", "ghcnh-gauges-", s.STATIONS)):
        for batch in files[kind]:
            if not batch[1].name.startswith(prefix):
                continue
            extra = kind == "cemaden" and batch[1].name.startswith("cemaden-extra-")
            if names[batch[2]["panel_sha256"]] != (s.EXTRA if extra else csv).name:
                raise ValueError("painel incorreto para a fonte")
            if kind == "cemaden" and cemaden_manifests is not None:
                cemaden_manifests.append((batch[0], "extra" if extra else "original", batch[2]))
            delayed = _recovery_requests(batch[2], begin, end, counts) if kind == "inmet" else set()
            for row in read_batch(batch, counts):
                site = points.get(row["point_id"])
                if (not site or site["group"] != ("extra" if extra else "original") or
                        site["network"] != ("Cemaden" if kind == "cemaden" else "INMET") or
                        any(row.get(field) != site[field] for field in ("latitude", "longitude", "uf", "region"))):
                    raise ValueError("ponto incompatível com o painel de origem")
                stamp = utc(row["valid_at"])
                if not begin < stamp <= end:
                    continue
                if (not hour_matches(row, stamp, required=True) or stamp > utc(row["retrieved_at"])
                        or stamp != utc(row["observed_at"])):
                    counts["invalid_interval"] += 1
                    continue
                station = {"inmet": site.get("inmet_id") or site.get("wmo_id"),
                           "cemaden": site["station_id"], "ghcnh": site.get("archive_id")}[kind]
                if (not station or station != row["station_id"] or
                        (kind != "cemaden" and row.get("wmo_id") != site.get("wmo_id"))):
                    raise ValueError("identidade de estação inconsistente")
                key = site["point_id"], stamp
                if kind == "inmet":
                    # Só a revisão vigente pode contribuir para a cobertura.
                    recovered.discard(key)
                    if (row["wmo_id"], stamp) in delayed:
                        recovered.add(key)
                records = archive if kind == "ghcnh" else direct
                if key in records:
                    counts["revisions"] += 1
                values = row["values"]
                if row.get("wind_average_minutes") != 10:
                    values.pop("wind_speed_kmh", None)
                records[key] = (row["quality"], values)
    data = defaultdict(dict)
    for key in direct.keys() | archive.keys():
        pid, stamp = key
        quality, values = direct.get(key, ("missing", {}))
        fields = {k: numeric(values.get(k)) for k in FIELDS}
        rain = _rain(values)
        fields["from_recovery"] = rain is not None and key in recovered
        if rain is None and quality != "rejected" and key in archive:
            rain = _rain(archive[key][1])
            fields["from_archive"] = rain is not None
        fields["precipitation_mm"] = rain
        if fields["precipitation_mm"] is None:
            fields["gap"] = ("rejected" if quality == "rejected" else
                             "empty" if quality == "missing" else "missing_field")
        data[pid][stamp] = fields
    return data


def site_stats(site, series, end, hours):
    recent = {t: v for t, v in series.items() if end-hours*HOUR < t <= end}
    valid = {t: v["precipitation_mm"] for t, v in recent.items() if v.get("precipitation_mm") is not None}
    gaps = Counter(v["gap"] for v in recent.values() if "gap" in v)
    gaps["no_report"] = hours - len(recent)
    if sum(gaps.values()) + len(valid) != hours or gaps["no_report"] < 0:
        raise ValueError(f'contagem de horas inconsistente em {site["point_id"]}')
    return {"gaps": gaps, **{k: site[k] for k in ("point_id", "region", "uf", "network", "group", "name")},
            "expected": hours, "reported": len(valid), "missing": hours-len(valid),
            "dry": sum(mm == 0 for mm in valid.values()),
            "trace": sum(0 < mm < .2 for mm in valid.values()),
            "wet": sum(mm >= .2 for mm in valid.values()),
            "from_archive": sum(bool(recent[t].get("from_archive")) for t in valid),
            "from_recovery": sum(bool(recent[t].get("from_recovery")) for t in valid),
            "latest": s.iso(max(valid)) if valid else None,
            "fields": {k: sum(v.get(k) is not None for v in recent.values()) for k in FIELDS[1:]}}


def summary(sites):
    result = {k: sum(r[k] for r in sites) for k in
              ("expected", "reported", "missing", "dry", "trace", "wet", "from_archive", "from_recovery")}
    n = result["reported"]
    largest = max(sites, key=lambda r: r["reported"])
    gaps = {k: sum(r["gaps"].get(k, 0) for r in sites)
            for k in ("no_report", "empty", "missing_field", "rejected")}
    if sum(gaps.values()) != result["missing"]:
        raise ValueError("contagem das lacunas não confere")
    return {**result, "gaps": gaps, "sites": len(sites), "active": sum(bool(r["reported"]) for r in sites),
            "at_least_75pct": sum(r["reported"]*4 >= r["expected"]*3 for r in sites),
            "ufs": sorted({r["uf"] for r in sites if r["reported"]}),
            "coverage_pct": round(n*100/result["expected"], 2),
            "largest_site": largest["point_id"] if n else None,
            "largest_share_pct": round(100*largest["reported"]/n, 2) if n else None,
            "fields": {k: sum(r["fields"][k] for r in sites) for k in FIELDS[1:]}}


def report(root, now, end=None, *, start=None):
    if start is not None and (start.utcoffset() is None or start > now or end is not None):
        raise ValueError("início da coleta inválido ou posterior ao relatório")
    # A coleta pode atravessar a hora cheia. O corte das medições fica
    # ancorado no início da rodada e o de disponibilidade, na geração.
    reference = (start or now).astimezone(s.UTC)
    end = end or (reference-2*HOUR).replace(minute=0, second=0, microsecond=0)
    if end > now-2*HOUR or end.minute or end.second or end.microsecond:
        raise ValueError("fim inválido ou recente demais")
    points, counts = panel(), Counter()
    manifests = []
    data = readings(root, points, end, now, counts, cemaden_manifests=manifests)
    result = {"cutoff": s.iso(now), "end": s.iso(end), "checks": counts}
    result["cemaden_collection"] = _cemaden_summary(manifests, now)
    if start is not None:
        result["start"] = s.iso(start)
    result["hourly"] = []
    for i in reversed(range(24)):
        t = end - i*HOUR
        for network in sorted({p["network"] for p in points.values()}):
            ids = [key for key, p in points.items() if p["network"] == network]
            available = sum(data[key].get(t, {}).get("precipitation_mm") is not None for key in ids)
            result["hourly"].append({"end":s.iso(t), "network":network, "reported":available,
                                     "expected":len(ids), "missing":len(ids)-available})
    for hours in (24, 720):
        stats = [site_stats(p, data[k], end, hours) for k, p in points.items()]
        total = summary(stats)
        distinct = {key: set() for key in GROUP_NAMES}
        for pid, series in data.items():
            distinct[points[pid]["group"]].update(t for t, v in series.items()
                if end-hours*HOUR < t <= end and v["precipitation_mm"] is not None)
        total["unique_hours"] = len(set().union(*distinct.values()))
        groups = {field: {name: summary([r for r in stats if r[field] == name])
                          for name in sorted({r[field] for r in stats})}
                  for field in ("network", "group", "region", "uf")}
        for key, stamps in distinct.items():
            groups["group"][key]["unique_hours"] = len(stamps)
        result[str(hours)] = {"first_end": s.iso(end-(hours-1)*HOUR), "total": total,
                              "sites": stats, **groups}
    return result


def markdown(result):
    day = result["24"]
    t = day["total"]
    start = f'Início da rodada em {result["start"]}. ' if result.get("start") else ""
    out = ["# Cobertura das estações brasileiras", "",
           f'Intervalos de 1 h encerrados de **{day["first_end"]}** até **{result["end"]}** (UTC). '
           f'{start}Relatório gerado em {result["cutoff"]}. Margem de duas horas para transmissão.', "",
           f'**{t["active"]} de {t["sites"]} instrumentos** com pelo menos uma medida de chuva em '
           f'**{len(t["ufs"])} de {len(day["uf"])} UFs**. {t["at_least_75pct"]} instrumentos com 18 horas ou mais. '
           f'Foram {t["reported"]} de {t["expected"]} horas-estação, em {t["unique_hours"]} horários distintos.', "",
           "Cada instrumento pode contribuir uma vez por hora. Um zero explícito conta como medição. "
           "Lacunas ficam fora da avaliação. A cobertura mede disponibilidade naquele ponto, "
           "sem garantir precisão da previsão ou representatividade do estado.", ""]
    if t["reported"]:
        out += [f'Maior participação individual em 24 h de **{t["largest_share_pct"]}%** ({t["largest_site"]}).', ""]
    missing = sorted(set(day["uf"]) - set(t["ufs"]))
    if missing:
        out += ["**Sem medida válida de chuva em 24 h** — " + ", ".join(missing), ""]
    group = {name: day["group"][key] for key, name in GROUP_NAMES.items()}
    for title, table in [("Chuva por região", day["region"]), ("Chuva por rede", day["network"]),
                         ("Chuva por grupo do painel", group),
                         ("Chuva por UF", day["uf"])]:
        out += [f"## {title}", "", "| Recorte | Ativos | Horas medidas | Cobertura | Zero | Traço (abaixo de 0,2 mm) | ≥0,2 mm | Lacunas |",
                "|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, g in [*table.items(), ("Total", t)]:
            out.append(f'| {name} | {g["active"]}/{g["sites"]} | {g["reported"]}/{g["expected"]} | '
                       f'{g["coverage_pct"]}% | {g["dry"]} | {g["trace"]} | {g["wet"]} | {g["missing"]} |')
        out.append("")
    g = t["gaps"]
    out += ["## Onde faltaram medidas nas 24 horas", "",
            f'Das {t["missing"]} lacunas, {g["no_report"]} ficaram sem registro, '
            f'{g["empty"]} vieram sem nenhuma das variáveis monitoradas, '
            f'{g["missing_field"]} tinham outros dados mas faltou a chuva e '
            f'{g["rejected"]} foram rejeitadas pelo controle de qualidade.', ""]
    inactive = [f'{a["name"]} ({a["uf"]})' for a in day["sites"] if not a["reported"]]
    if inactive:
        out += ["**Instrumentos sem volume válido** — " + ", ".join(inactive) + ".", ""]
    outages = [r for r in result["hourly"] if r["missing"] * 2 >= r["expected"]]
    if outages:
        out += ["Horários com pelo menos metade de uma rede sem volume válido. A simultaneidade "
                "merece investigação e por si só não identifica a causa.", "",
                "| Fim UTC | Rede | Sem medida |", "|---|---|---:|"]
        out += [f'| {a["end"]} | {a["network"]} | {a["missing"]}/{a["expected"]} |' for a in outages]
        out.append("")
    if "cemaden_collection" in result:
        out += ["## Coleta do Cemaden por painel", "",
                "Lotes encerrados nas 24 h até o corte do relatório (UTC). Cada resposta processada "
                "corresponde a uma consulta de estação e pode incluir muitas horas. As respostas sem "
                "medição recente já estão no total de respostas. As contagens podem repetir estações entre lotes.", "",
                "| Painel | Lotes | Respostas | Sem medição recente | Erros de transporte | Outros erros | Lotes interrompidos | Consultas pendentes | Lotes sem resposta processada | Último desses lotes (UTC) |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for key, name in GROUP_NAMES.items():
            g = result["cemaden_collection"][key]
            out.append(f'| {name} | {g["batches"]} | {g["responses"]} | '
                       f'{g["no_recent_measurement"]} | {g["transport_errors"]} | {g["other_errors"]} | '
                       f'{g["interrupted"]} | {g["pending"]} | {g["without_response"]} | '
                       f'{g["last_without_response"] or "—"} |')
        out += ["", "Interrupções e pendências exigem registro explícito. Um lote sem resposta processada "
                "teve erro em consultas e nenhuma resposta utilizável. Erros HTTP e de interpretação ficam "
                "em outros erros. Os registros não identificam a causa da interrupção.", ""]
    n = day["network"]["INMET"]
    f = n["fields"]
    out += ["## Outros sensores do INMET", "",
            f'De {n["expected"]} horas-estação previstas por variável, a rede informou '
            f'{f["temperature_c"]} de temperatura, {f["dew_point_c"]} de ponto de orvalho, '
            f'{f["relative_humidity_pct"]} de umidade, {f["wind_speed_kmh"]} de vento médio em 10 min '
            f'e {f["gust_kmh"]} de rajada máxima horária.', "",
            "## Cobertura de chuva em 30 dias", "",
            "O painel original reúne 50 estações do INMET e 40 do Cemaden. A ampliação acrescenta "
            "60 pluviômetros do Cemaden. Para comparar com relatórios anteriores, use o painel original. "
            "As duas redes e os dois grupos representam os mesmos instrumentos sob divisões diferentes. "
            "As horas anteriores à implantação só aparecem quando recuperadas do arquivo. "
            "As repetições da NOAA são removidas.", "",
            "| Rede ou grupo | Ativos | Horas medidas | Cobertura |", "|---|---:|---:|---:|"]
    month = result["720"]
    breakdown = dict(month["network"])
    breakdown.update({name: month["group"][key] for key, name in GROUP_NAMES.items()})
    for name, g in breakdown.items():
        out.append(f'| {name} | {g["active"]}/{g["sites"]} | {g["reported"]}/{g["expected"]} | {g["coverage_pct"]}% |')
    out += ["", "## Disponibilidade de chuva em cada ponto", "",
            "| UF | Estação | Rede | Grupo | ID | 24 h | 30 dias | Último fim UTC em 30 dias |",
            "|---|---|---|---|---|---:|---:|---|"]
    by_id = {site["point_id"]: site for site in month["sites"]}
    for a in sorted(day["sites"], key=lambda site: site["uf"]):
        b = by_id[a["point_id"]]
        out.append(f'| {a["uf"]} | {a["name"]} | {a["network"]} | {GROUP_NAMES[a["group"]]} | {a["point_id"]} | '
                   f'{a["reported"]}/24 | {b["reported"]}/720 | {b["latest"] or "—"} |')
    m = result["720"]["total"]
    checks = result["checks"]
    out += ["", f'Em 30 dias há **{m["reported"]}** horas-estação distintas, das quais '
            f'{m["from_archive"]} complementadas pelo arquivo da NOAA.', "",
            f'Na mesma janela, o INMET teve {checks.get("wis2_recovery_attempts", 0)} buscas de '
            f'boletins atrasados via WIS2. Em {checks.get("wis2_recovery_not_found", 0)} o arquivo '
            f'não foi encontrado e em {checks.get("wis2_recovery_errors", 0)} houve erro. '
            f'Dessas buscas vieram {m["from_recovery"]} medidas de chuva válidas na revisão atual, '
            f'{t["from_recovery"]} delas nas últimas 24 h. As medidas já estão incluídas nos totais.', "",
            "Fontes — [INMET via WIS2](https://registry.opendata.aws/wis2-global-cache/), "
            "[GHCNh/NOAA](https://registry.opendata.aws/noaa-ghcnh/) e "
            "[Cemaden/MCTI](https://mapainterativo.cemaden.gov.br/) (dados provisórios). "
            "Coletas instrumentais programadas a cada duas horas. METAR e os antigos pontos de estrada ficam fora deste quadro.", "",
            "[Dados do painel](coverage.json) · [Placar sazonal](seasonal.md) · [Avaliação experimental](latest.json) · "
            "[Método](https://github.com/antrologos/tempo-no-caminho/tree/main/lab)", ""]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("lab/data"))
    parser.add_argument("--output", type=Path, default=Path("lab/reports"))
    parser.add_argument("--start", type=utc, help="início da rodada em ISO 8601, com fuso horário")
    args = parser.parse_args()
    now = s.now()
    if args.start is not None and args.start > now:
        parser.error("início da rodada posterior à geração do relatório")
    result = report(args.data, now, start=args.start)
    atomic(args.output/"coverage.json", encode(result))
    atomic(args.output/"coverage.md", markdown(result).encode())
    print(result["24"]["total"])
    for r in result["hourly"]:
        if 2*r["missing"] >= r["expected"]:
            print(f'::warning::{r["network"]} sem chuva medida em {r["missing"]} de '
                  f'{r["expected"]} instrumentos às {r["end"]}.')
    for region, g in result["24"]["region"].items():
        if g["coverage_pct"] < 50:
            print(f"::warning::{region} abaixo de 50% de cobertura horária de chuva.")
    if any(not g["active"] for g in result["24"]["region"].values()):
        raise SystemExit("Região sem observação válida de chuva.")


if __name__ == "__main__":
    main()
