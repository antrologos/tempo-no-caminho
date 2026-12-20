"""Regra categórica experimental de chuva intensa. Não estima porcentagens."""
from math import exp

from .route_eval import probability
from .science.archive import CORE, numeric

HEAVY = 6.
ALERT = .30
SHOWERS = (80, 81, 82, 95, 96, 99)
CODES = (0, 1, 2, 3, 45, 48, 51, 53, 55, 56, 57, 61, 63, 65, 66, 67,
         71, 73, 75, 77, 85, 86, *SHOWERS)
METHODS = {"app": "Caminho · 30%", "volume": "Algum modelo ≥ 6 mm",
           "storm": "Caminho + sinal convectivo", "without_cape": "Sem CAPE",
           "without_moisture": "Sem umidade", "without_showers": "Sem pancadas e trovoadas"}
JOINT = {"storm": METHODS["storm"], "joint": "Com raios e movimento",
         "without_glm": "Sem exigir raios", "without_goes": "Sem exigir movimento"}


def atmosphere(values):
    """Umidade e instabilidade do MESMO modelo e hora. Campos ausentes ficam nulos."""
    t = numeric(values.get("temperature_c"), -90)
    td = numeric(values.get("dew_point_c"), -100)
    cape = numeric(values.get("cape_jkg"), 0)
    code = numeric(values.get("weather_code"))
    # Magnus sobre água líquida. Admitir 0,2 °C de tolerância de arredondamento.
    rh = None
    if t is not None and td is not None and td <= t + .2 and t <= 60:
        rh = min(1., exp(17.625*(td/(243.04+td) - t/(243.04+t))))
    return dict(mm=numeric(values.get("precipitation_mm"), 0), cape_jkg=cape,
                dew_point_c=td, relative_humidity=rh, code=code if code in CODES else None)


def predict(raw, p6, equal):
    """Contar modelos com os critérios conjuntos, sem cruzar campos de famílias diferentes."""
    fields = {key: atmosphere(raw.get(key, {})) for key in CORE}
    volumes = [m["mm"] for m in fields.values()]
    maximum = max(volumes) if None not in volumes else None
    app = probability(p6)
    reference = probability(equal)
    signals = dict(app=None if app is None else app >= ALERT,
                   equal=None if reference is None else reference >= ALERT,
                   volume=None if maximum is None else maximum >= HEAVY)
    conditions = []
    for m in fields.values():
        c, rh, code = m["cape_jkg"], m["relative_humidity"], m["code"]
        conditions.append(dict(cape=None if c is None else c >= 1000,
                               moisture=None if rh is None else rh >= .70 and m["dew_point_c"] >= 16,
                               showers=None if code is None else code in SHOWERS))
    support = {}
    for skip in (None, "cape", "moisture", "showers"):
        key = "without_" + skip if skip else "storm"
        checks = [[v for name, v in row.items() if name != skip] for row in conditions]
        n = None if any(None in row for row in checks) else sum(map(all, checks))
        support[key] = n
        signals[key] = None if app is None or n is None else signals["app"] or n >= 2
    return dict(fields=fields, maximum_mm=maximum, app_p6=app, equal_p6=reference,
                signals=signals, support=support)


def joint(prediction, nowcast):
    """Regra condicional registrada antes da hora. Um núcleo local pode reforçar um voto."""
    base = prediction["signals"]["storm"]
    votes = prediction["support"]["storm"]
    flashes = nowcast.get("flashes")
    goes = nowcast.get("goes") or {}
    motion = numeric((goes.get("motion") or {}).get("60"), 0)
    persistence = numeric((goes.get("persistence") or {}).get("60"), 0)
    if (base is None or type(flashes) is not int or flashes < 0
            or (goes.get("status") or {}).get("60") != "ok"
            or motion is None or persistence is None or max(motion, persistence) > 500):
        return None
    lightning = flashes > 0
    incoming = motion >= 1 and motion > persistence
    return dict(storm=base, joint=base or (votes >= 1 and lightning and incoming),
                without_glm=base or (votes >= 1 and incoming),
                without_goes=base or (votes >= 1 and lightning))
