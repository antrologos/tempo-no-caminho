"""Monta a previsão local servida dentro do Tempo no Caminho."""
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
APP = SRC / 'ponto'
MAP = ROOT / 'node_modules' / 'maplibre-gl'
SCRIPTS = (
    'ponto/install.js', 'vendor/tz.js', 'solar.js', 'ponto/places-br.js', 'ponto/rain-guide.js',
    'weathernext.js', 'ponto/time.js', 'ponto/weather.js', 'ponto/observations.js',
    'ponto/layers.js', 'ponto/climate.js', 'ponto/charts.js', 'ponto/recent.js',
    'ponto/cache.js', 'ponto/week.js', 'ponto/keys.js', 'ponto/google.js',
    'ponto/point-map.js', 'ponto/main.js',
)


def build_point(out, font):
    if not (MAP / 'dist' / 'maplibre-gl.js').is_file():
        raise SystemExit('Execute npm install na raiz do repositório para instalar o MapLibre.')
    js = '\n'.join((SRC / part).read_text(encoding='utf-8') for part in SCRIPTS)
    for table in ('municipios', 'universidades'):
        marker = '/*__' + table.upper() + '__*/[]'
        if js.count(marker) != 1:
            raise ValueError(f'Marcador inválido para o catálogo {table}.')
        data = json.loads((SRC / 'data' / f'{table}.json').read_bytes())
        js = js.replace(marker, json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    if '</script' in js.lower():
        raise ValueError('Marca de fechamento de script no JavaScript.')
    css = (APP / 'style.css').read_text(encoding='utf-8').replace('__FONT__', font)
    html = (APP / 'index.html').read_text(encoding='utf-8').replace('/*__CSS__*/', css).replace('/*__JS__*/', js.lstrip())

    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(html, encoding='utf-8')
    shutil.copy(APP / 'icon.svg', out)
    shutil.copy(MAP / 'LICENSE.txt', out)
    for name in ('maplibre-gl.css', 'maplibre-gl.js'):
        shutil.copy(MAP / 'dist' / name, out)
