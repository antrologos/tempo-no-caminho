/* O mesmo cursor escolhe a hora nos dois gráficos, sem misturar as unidades.
   Séries são quebradas nas lacunas, nas trocas de fonte e no início da previsão. */
function drawChart(svg, { times, t, now, rows, clock, field, wn, place }) {
  const w = svg.parentElement.clientWidth;
  if (!w || !times.length) return;
  const rain = field === 'rain',
    hasChance = rain && times.some((x) => x >= now);
  const offset = hasChance ? 98 : 0,
    top = offset + 27,
    bottom = top + (rain ? 76 : 110),
    height = bottom + 30;
  const step = w / times.length,
    X = (i) => (i + 0.5) * step,
    index = times.indexOf(t),
    xp = X(index);
  const color = '#165fc9',
    gray = '#75879b',
    ink = '#182536',
    muted = '#51627a';
  const values = times.map((ts) => rows.get(ts) || { t: ts });
  const data = values.map((p) => p[field]),
    ranges = values.map((p) => (p.t >= now ? p.ranges?.[field] : null));
  const nums = [...data, ...ranges.flat()].filter(Number.isFinite);
  const lo = rain || !nums.length ? 0 : Math.floor(Math.min(...nums) - 0.3);
  const hi = rain
    ? Math.max(1, Math.ceil(Math.max(...nums)))
    : Math.max(lo + 1, Math.ceil(Math.max(...nums) + 0.3));
  const Y = (v) => bottom - ((bottom - top) * (v - lo)) / (hi - lo);
  let s = '';
  const rect = (x, y, width, h, c, r = 0) => {
    s +=
      '<rect x="' +
      x +
      '" y="' +
      y +
      '" width="' +
      width +
      '" height="' +
      h +
      '" fill="' +
      c +
      '" rx="' +
      r +
      '"/>';
  };
  const label = (x, y, text, anchor = 'start', size = 12, c = muted, b = 560) => {
    s +=
      '<text x="' +
      x +
      '" y="' +
      y +
      '" text-anchor="' +
      anchor +
      '" fill="' +
      c +
      '" font-weight="' +
      b +
      '" font-size="' +
      size +
      '">' +
      text +
      '</text>';
  };
  const line = (a, b, y, z, c, dash = '') => {
    s +=
      '<path d="M' +
      a +
      ' ' +
      b +
      ' L' +
      y +
      ' ' +
      z +
      '" fill="none" stroke="' +
      c +
      '" stroke-dasharray="' +
      dash +
      '"/>';
  };
  function run(get, plot) {
    let pts = [],
      prev;
    for (let i = 0; i <= values.length; i++) {
      const p = values[i],
        v = p && get(p, i);
      if (v == null || (prev && (prev.origin !== p.origin || prev.t < now !== p.t < now))) {
        if (pts.length) plot(pts);
        pts = [];
      }
      if (v != null) pts.push([i, v]);
      prev = p;
    }
  }
  function curve(pts, ystep) {
    const past = times[pts[0][0]] < now,
      c = past ? gray : color;
    if (pts.length > 1)
      s +=
        '<polyline points="' +
        pts.map(([i, v]) => [X(i), ystep(v)]).join(' ') +
        '" fill="none" stroke="' +
        c +
        '" stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="' +
        (past ? '4 3' : '') +
        '"/>';
    for (const [i, v] of pts)
      if (i === index || pts.length === 1)
        s +=
          '<circle cx="' +
          X(i) +
          '" cy="' +
          ystep(v) +
          '" r="3.8" fill="' +
          c +
          '" stroke="white" stroke-width="1.2"/>';
  }
  const lanes = hasChance
    ? [
        [25, 84],
        [top, bottom]
      ]
    : [[top, bottom]];
  const nowIndex = times.indexOf(now);
  const rollover = times.findIndex((ts) => clock.date(ts) !== clock.date(times[0]));
  const nights = times.map((ts) => Solar.position(place.lat, place.lon, ts + HOUR / 2)?.night);
  for (const [a, b] of lanes) {
    nights.forEach((night, i) => {
      if (night) rect(i * step, a, step, b - a, '#f0f3f7');
    });
    rect(index * step, a, step, b - a, '#ffdf6977', 2);
    for (const y of [a, (a + b) / 2, b]) line(0, y, w, y, '#d7e0e9', y === a || y === b ? '' : '3 4');
    if (rollover > 0) line(rollover * step, a, rollover * step, b, '#556e90', '1 2');
    if (nowIndex >= 0) line(nowIndex * step, a, nowIndex * step, b, muted, '4 3');
  }
  if (hasChance) {
    label(0, 16, 'Chance de chover', 'start', 14, ink, 720);
    label(w, 16, '0 a 100%', 'end');
    const yp = (v) => 84 - 0.59 * v;
    if (wn) {
      values.forEach((p, i) => {
        if (p.t >= now && p.prob)
          rect(
            X(i) - step * 0.39,
            yp(p.prob[1]),
            step * 0.78,
            Math.max(2, yp(p.prob[0]) - yp(p.prob[1])),
            i === index ? color : '#5f91e3',
            2
          );
      });
    } else
      run(
        (p) => (p.t >= now && Number.isFinite(p.chance) ? p.chance : null),
        (pts) => curve(pts, yp)
      );
    values.forEach((p, i) => {
      if (p.t >= now && !(wn ? p.prob : Number.isFinite(p.chance))) label(X(i), 61, '–', 'middle', 11);
    });
    if (nowIndex >= 7 && index >= nowIndex) label(step * nowIndex * 0.5, 59, 'Já passou', 'middle', 12);
  }
  label(0, offset + 17, rain ? 'Quantidade em 1 hora' : meta[field][0], 'start', 14, ink, 720);
  label(w, offset + 17, nums.length ? lo + ' a ' + hi + ' ' + meta[field][1] : 'Sem valores', 'end');
  if (rain) {
    data.forEach((v, i) => {
      if (!Number.isFinite(v)) return;
      const c = times[i] < now ? gray : color;
      if (v > 0)
        rect(X(i) - step * 0.36, Math.min(Y(v), bottom - 2), step * 0.72, Math.max(2, bottom - Y(v)), c, 2);
      else rect(X(i) - 2, bottom - 1, 4, 2, c, 1);
    });
  } else {
    run(
      (p, i) => ranges[i],
      (pts) => {
        const bounds = [
          ...pts.map(([i, r]) => [X(i), Y(r[1])]),
          ...pts
            .slice()
            .reverse()
            .map(([i, r]) => [X(i), Y(r[0])])
        ];
        s += '<polygon points="' + bounds.join(' ') + '" fill="#d5e7fa" fill-opacity=".9"/>';
      }
    );
    if (field === 'dir')
      data.forEach((v, i) => {
        if (Number.isFinite(v)) rect(X(i) - 2, Y(v) - 2, 4, 4, times[i] < now ? gray : color, 2);
      });
    else
      run(
        (p) => (Number.isFinite(p[field]) ? p[field] : null),
        (pts) => curve(pts, Y)
      );
  }
  data.forEach((v, i) => {
    if (!Number.isFinite(v)) label(X(i), (top + bottom) / 2 + 3, '–', 'middle');
  });
  for (const [a, b] of lanes) line(xp, a, xp, b + 1, ink);
  const wide = clock.hour(t).length > 3,
    rx = wide ? 27 : 19,
    bx = Math.max(rx, Math.min(w - rx, xp));
  for (let i = 0; i < times.length; i += w < 380 ? 5 : 4) {
    const x = Math.max(16, X(i));
    if (Math.abs(x - bx) > rx + 20) label(x, bottom + 21, clock.hour(times[i]), 'middle', 11);
  }
  rect(bx - rx, bottom + 5, 2 * rx, 23, ink, 6);
  label(bx, bottom + 22, clock.hour(t), 'middle', 13, 'white', 700);
  svg.setAttribute('viewBox', '0 0 ' + w + ' ' + height);
  svg.innerHTML = s;
  const hasPast = times[0] < now,
    hasFuture = times.at(-1) >= now;
  const key = (color, txt) => '<span><i style="background:' + color + '"></i>' + txt + '</span>';
  $('legend').innerHTML =
    (hasPast ? key(gray, 'Estimativa passada') : '') +
    (hasFuture ? key(color, 'Previsão') : '') +
    (!rain && ranges.some(Boolean) ? key('#d5e7fa', 'Cenários ' + (wn ? 'WeatherNext' : 'GFS')) : '') +
    (nowIndex >= 0 ? '<span>┊ Agora</span>' : '') +
    (data.some((x) => !Number.isFinite(x)) ? '<span>– Sem dados</span>' : '');
}
