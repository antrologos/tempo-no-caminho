"""Recorte histórico do WeatherNext 3. Sem --check ou --extract, só simula."""
import argparse
import os
from pathlib import Path

from .. import sources as s
from ..collect import atomic, encode
from .adapter import GROUP, HOUR, PREFIX, check_request, cycle, mm

BUCKET = "weathernext_3_0_0_statistics"
ORIGIN = f"gs://{BUCKET}/{PREFIX}/{GROUP}"
FIELD = "total_precipitation_1hr"
FIELDS = {f"{FIELD}_{stat}": ("precipitation_mm" if stat == "mean" else f"{stat}_mm")
          for stat in ("mean", "p10", "p25", "p50", "p75", "p90")}
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "direct" / "statistics"


class InvalidRequest(ValueError):
    """Apenas mensagens locais, sem respostas ou detalhes de autenticação."""


def store():
    """Usar o login de usuário do gcloud fora do projeto. Nenhuma chave no comando."""
    from obstore.store import GCSStore

    config = Path(os.environ["APPDATA"]) if os.name == "nt" else Path.home() / ".config"
    adc = (config / "gcloud/application_default_credentials.json").resolve()
    if not adc.is_file() or adc.is_relative_to(Path(__file__).resolve().parents[2]):
        raise InvalidRequest("Configure o login ADC local do gcloud fora do repositório.")
    if any(os.environ.get("GOOGLE_" + name) for name in (
            "BASE_URL", "BUCKET", "BUCKET_NAME", "SKIP_SIGNATURE", "BEARER_TOKEN",
            "SERVICE_ACCOUNT", "SERVICE_ACCOUNT_PATH", "SERVICE_ACCOUNT_KEY", "APPLICATION_CREDENTIALS")):
        raise InvalidRequest("Use uma sessão limpa com o login ADC padrão do gcloud.")
    return GCSStore(bucket=BUCKET, prefix=PREFIX, application_credentials=str(adc),
                    retry_config={"max_retries": 0})


def read_rows(ds, init, point, leads):
    """O prazo h identifica o fim do acumulado de uma hora, em UTC."""
    import numpy as np

    stamp = np.datetime64(init.replace(tzinfo=None))
    run = ds.sel(init_time=stamp)
    limit = run["max_lead_hours"].values
    if (run["is_processed"].item() != 1 or limit.ndim or limit.dtype.kind != "m"
            or np.isnat(limit) or limit < np.timedelta64(leads[-1], "h")):
        raise InvalidRequest("Rodada incompleta ou prazo indisponível em res_0p1.")
    for name in FIELDS:
        variable = run[name]
        if set(variable.dims) != {"lead_time", "lat", "lon"} or variable.attrs.get("units") != "m":
            raise InvalidRequest("Dimensões ou unidades de precipitação incompatíveis.")
    # Seleção exata da rodada e dos prazos. Só a posição permite aproximação.
    site = run[list(FIELDS)].sel(lat=point["latitude"], lon=point["longitude"] % 360,
                                 method="nearest", tolerance=0.0501)
    subset = site.sel(lead_time=np.array(leads, dtype="timedelta64[h]"))
    data = {key: mm(subset[name].values, "m") for name, key in FIELDS.items()}
    rows = []
    for i, h in enumerate(leads):
        values = {name: series[i] for name, series in data.items()}
        quantiles = [v for k, v in values.items() if k != "precipitation_mm" and v is not None]
        if quantiles != sorted(quantiles):
            raise InvalidRequest("Percentis fora de ordem.")
        n = sum(v is not None for v in values.values())
        end = init + h * HOUR
        rows.append({"point_id": point["point_id"], "latitude": point["latitude"],
                     "longitude": point["longitude"], "grid_lat": float(site.lat),
                     "grid_lon": (float(site.lon) + 180) % 360 - 180,
                     "init_time": s.iso(init), "available_at": None, "lead_hours": h,
                     "interval_start": s.iso(end-HOUR), "valid_at": s.iso(end),
                     "duration_minutes": 60, "values": values,
                     "quality": "ok" if n == len(FIELDS) else "partial" if n else "missing"})
    return rows


def execute(opt):
    if opt.check:
        if any(value is not None for value in (opt.init, opt.point, opt.lead, opt.hours)):
            raise InvalidRequest("Use --check sozinho para conferir apenas os metadados.")
        import obstore
        obstore.head(store(), f"{GROUP}/zarr.json")
        print(f"Metadados acessíveis em {ORIGIN}. Nenhuma rodada verificada.")
        return
    if not opt.init or not opt.point or opt.lead is None:
        raise InvalidRequest("Informe --init, --point e --lead.")
    hours = 1 if opt.hours is None else opt.hours
    if not 1 <= hours <= 24:
        raise InvalidRequest("Escolha de 1 a 24 horas consecutivas.")
    points = {p["point_id"]: p for panel in (s.STATIONS, s.CEMADEN, s.EXTRA, s.POINTS)
              for p in s.read_panel(panel)}
    if opt.point not in points:
        raise InvalidRequest("Ponto fora dos painéis do laboratório.")
    point = points[opt.point]
    leads = list(range(opt.lead, opt.lead + hours))
    try:
        init = cycle(opt.init)
        check_request(init, [(point, h) for h in leads], s.now())
    except (ValueError, OverflowError):
        raise InvalidRequest("Confira a rodada UTC, os prazos e o recuo mínimo de uma hora.") from None
    if not opt.extract:
        print(f"Simulação sem rede. {ORIGIN}, {opt.point}, {s.iso(init)}, +{leads[0]} a +{leads[-1]} h.")
        return
    import xarray as xr
    from zarr.storage import ObjectStore

    with xr.open_zarr(ObjectStore(store(), read_only=True), group=GROUP, consolidated=True,
                      chunks=None, decode_timedelta=True) as ds:
        rows = read_rows(ds, init, point, leads)
    data = encode({"schema": 1, "kind": "hindcast", "eligible_for_prospective": False,
                   "origin": ORIGIN, "field": FIELD, "input_units": "m", "rows": rows,
                   "retrieved_at": s.iso(s.now()), "license": "https://creativecommons.org/licenses/by/4.0/",
                   "attribution": "Google DeepMind WeatherNext 3. Recorte e conversão para mm."})
    output = OUTPUT / (s.digest(data) + ".json")
    atomic(output, data)
    print(output)


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Consultar só os metadados via ADC")
    mode.add_argument("--extract", action="store_true", help="Ler o recorte via ADC e salvar localmente")
    cli.add_argument("--init", help="Hora inicial em UTC, por exemplo 2026-10-01T00:00Z")
    cli.add_argument("--point", help="Código de um ponto, por exemplo IN81609")
    cli.add_argument("--lead", type=int, help="Prazo até o fim da primeira hora, em horas")
    cli.add_argument("--hours", type=int, help="Número de horas consecutivas, de 1 a 24")
    try:
        execute(cli.parse_args(args))
    except InvalidRequest as exc:
        cli.error(str(exc))
    except ImportError:
        cli.error("Instale as dependências de lab/direct/requirements.txt.")
    except Exception as exc:
        # Bibliotecas de nuvem podem incluir credenciais ou caminhos em suas mensagens.
        if (type(exc).__name__ in {"PermissionDeniedError", "UnauthenticatedError"}
                or isinstance(exc, PermissionError) or getattr(exc, "code", None) in (401, 403)):
            cli.error("Acesso negado (401/403). Confira o login ADC e a autorização do WeatherNext.")
        if isinstance(exc, KeyError):
            cli.error("Ciclo, variável, posição ou prazo indisponível no arquivo.")
        cli.error("Falha de leitura ou gravação. Confira o login ADC, o arquivo e a pasta local.")


if __name__ == "__main__":
    main()
