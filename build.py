#!/usr/bin/env python3
"""Monta o site em docs/: um index.html com o CSS, o JavaScript e a fonte embutidos,
mais o manifesto, o service worker e os ícones. Uso: python3 build.py"""
import base64, json, pathlib, shutil, sys

root = pathlib.Path(__file__).parent
src = root / 'src'
PARTS = ('app.1.js', 'rain-guide.js', 'vendor/tz.js', 'vendor/zones.js', 'solar.js', 'journey.js', 'app.1b.js', 'app.1c.js', 'snapshots.js', 'nearby.js', 'visibility.js', 'glm.js', 'lightning.js', 'app.1d.js', 'app.1e.js', 'short.js', 'app.1f.js', 'app.2.js', 'weathernext.js', 'wn-depart.js', 'wnchart.js', 'compare.js', 'radar.js', 'camera.js', 'vehicle.js', 'deviation.js', 'places-br.js', 'places.js', 'app.3.js')

font = base64.b64encode((src / 'fonts' / 'overpass-latin-wght-normal.woff2').read_bytes()).decode()
css = (src / 'styles.css').read_text(encoding='utf-8').replace('__FONT__', font)
css += (src / 'radar.css').read_text(encoding='utf-8')
css += (src / 'resumo.css').read_text(encoding='utf-8')
css += (src / 'camera.css').read_text(encoding='utf-8')
css += (src / 'wn-depart.css').read_text(encoding='utf-8')
css += (src / 'wnchart.css').read_text(encoding='utf-8')
js = ''.join((src / f).read_text(encoding='utf-8') for f in PARTS)
for table in ('municipios', 'universidades'):
    data = json.loads((src / 'data' / (table + '.json')).read_bytes())
    marker = '/*__' + table.upper() + '__*/[]'
    assert js.count(marker) == 1
    js = js.replace(marker, json.dumps(data, ensure_ascii=False, separators=(',', ':')))
assert '</script' not in js.lower(), 'o JavaScript não pode conter a marca de fechamento de script'
html = (src / 'template.html').read_text(encoding='utf-8').replace('/*__CSS__*/', css).replace('/*__JS__*/', js)

out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'docs'
out.mkdir(parents=True, exist_ok=True)
(out / 'index.html').write_text(html, encoding='utf-8')
worker = ('vendor/glm-hdf5.js', 'glm-decode.js', 'glm-worker.js')
(out / 'glm-worker.js').write_text('\n'.join((src / f).read_text(encoding='utf-8') for f in worker), encoding='utf-8')
for f in ('manifest.webmanifest', 'sw.js', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png'):
    shutil.copy(src / f, out / f)
(out / '.nojekyll').write_text('', encoding='utf-8')
print(out, f'index.html {len(html.encode()) / 1024:.0f} kB')

# Tempo no Ponto usa escopo de instalação próprio e compartilha a base científica.
import hashlib
# Só o aviso de mudança fica no endereço anterior. O aplicativo não é mais
# servido abaixo do escopo das instalações antigas do Caminho.
legacy = out / 'ponto'
legacy.mkdir(exist_ok=True)
for name in ('index.html', 'instalar.html', 'android.html'):
    shutil.copy(src/'legacy-point/index.html', legacy/name)
shutil.copy(src/'legacy-point/sw.js', legacy/'sw.js')
point = (root/'dist' if len(sys.argv) == 1 else out.parent/(out.name + '-apps')) / 'ponto'
point.mkdir(parents=True, exist_ok=True)
point_src = src / 'ponto'
for name in ('manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'maskable.png'):
    shutil.copy(point_src/name, point/name)
# Uma entrada nova evita o HTML anterior mesmo no primeiro acesso pelo Chrome.
install = (point_src/'instalar.html').read_text(encoding='utf-8').replace(
    '/*__INSTALL__*/', (point_src/'install.js').read_text(encoding='utf-8'))
for name in ('instalar.html', 'android.html'):
    (point/name).write_text(install, encoding='utf-8')
# A versão antiga do SW guarda manifest.webmanifest mesmo com parâmetros.
# Este endereço alternativo leva a identidade corrigida ao primeiro acesso.
shutil.copy(point_src/'manifest.webmanifest', point/'instalar.webmanifest')
for name in ('maplibre-gl.js', 'maplibre-gl.css', 'LICENSE.txt'):
    vendor = root/'node_modules'/'maplibre-gl'
    source = (vendor if name == 'LICENSE.txt' else vendor/'dist') / name
    if not source.exists():
        source = root/'dist'/'ponto'/name
    if source.resolve() != (point/name).resolve():
        shutil.copy(source, point/name)
parts = ['ponto/install.js','vendor/tz.js','solar.js','places-br.js','rain-guide.js','weathernext.js',
         'ponto/time.js','ponto/weather.js','ponto/observations.js','ponto/layers.js',
         'ponto/climate.js','ponto/charts.js','ponto/recent.js','ponto/cache.js','ponto/keys.js','ponto/main.js']
point_js = '\n'.join((src/f).read_text(encoding='utf-8') for f in parts)
for table in ('municipios','universidades'):
    data = json.loads((src/'data'/(table + '.json')).read_bytes())
    point_js = point_js.replace('/*__' + table.upper() + '__*/[]',json.dumps(data,ensure_ascii=False,separators=(',',':')))
assert '</script' not in point_js.lower()
point_css = (point_src/'style.css').read_text(encoding='utf-8').replace('__FONT__',font)
content = (point_src/'index.html').read_text(encoding='utf-8').replace('/*__CSS__*/',point_css).replace('/*__JS__*/',point_js.lstrip())
(point/'index.html').write_text(content,encoding='utf-8')
digest = hashlib.sha256()
for name in ['index.html','manifest.webmanifest','icon-192.png','icon-512.png','maskable.png','maplibre-gl.css','maplibre-gl.js']:
    digest.update((point/name).read_bytes())
sw=(point_src/'sw.js').read_text(encoding='utf-8')
digest.update(sw.encode())
(point/'sw.js').write_text(sw.replace('__VERSION__',digest.hexdigest()[:16]),encoding='utf-8')
print(point, f'index.html {len(content.encode()) / 1024:.0f} kB')
