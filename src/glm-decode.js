/* Leitor de um intervalo de 20 s do GOES-19 GLM. Rodar no worker apenas para
   arquivos do catálogo NOAA. Mesma convenção de lab/lightning.py::parse. */
function decodeGlm(buffer, key, startMs, windowStartMs){
  function check(ok){
    if(!ok) throw new Error('Produto GLM inválido ou incompatível');
  }
  check(buffer instanceof ArrayBuffer && buffer.byteLength >= 96 && buffer.byteLength <= 4_000_000);
  const view = new DataView(buffer);
  check(view.getUint32(0) === 0x89484446 && view.getUint32(4) === 0x0d0a1a0a);
  const version = view.getUint8(8);
  check([0,2,3].includes(version) && Number(view.getBigUint64(version === 0 ? 40 : 28,true)) === buffer.byteLength);
  check(Number.isSafeInteger(startMs) && Number.isSafeInteger(windowStartMs) && windowStartMs <= startMs);
  const name = key.split('/').pop();
  check(/^OR_GLM-L2-LCFA_G19_s\d{14}_e\d{14}_c\d{14}\.nc$/.test(name));
  const file = new glmHdf.File(buffer,name);

  // jsfive lê atributos compactos. O NetCDF também usa armazenamento denso
  // para os atributos globais e os códigos de qualidade. O índice por nome
  // é uma árvore B v2 do tipo 8 com referências de 8 bytes (HDF5 III.A.2).
  class AttributeIndex extends glmHdf.BTreeV2 {
    _parse_record(buf,offset,size){
      check(size === 17 && new DataView(buf).getUint8(offset+8) === 0);
      return buf.slice(offset,offset+8);
    }
  }
  function attributes(obj){
    const compact = obj.attrs;
    const d = obj._dataobjects, info = d.find_msg_type(21)[0];
    if(!info) return compact;
    const p = info.get('offset_to_message');
    check(view.getUint8(p) === 0 && view.getUint8(p+1) === 3);
    const base = view.getBigUint64(p+4,true), index = view.getBigUint64(p+12,true);
    if(base === 0xffffffffffffffffn) return compact;
    check(base < buffer.byteLength && index < buffer.byteLength && view.getUint8(Number(index)+5) === 8);
    const heap = new glmHdf.FractalHeap(buffer,Number(base));
    const tree = new AttributeIndex(buffer,Number(index));
    const attrs = Object.assign(Object.create(null),compact);
    check(heap.nobjects <= 128 && tree.header.get('total_nrecords') === heap.nobjects);
    for(const id of tree.iter_records()){
      const attr = Object.create(d);
      attr.fh = heap.get_data(id);
      // A lista de dimensões contém referências ao arquivo de origem.
      const raw = new DataView(attr.fh);
      check(raw.getUint8(0) === 3);
      const label = new TextDecoder().decode(attr.fh.slice(9,8+raw.getUint16(2,true)));
      if(label === 'DIMENSION_LIST') continue;
      const [k,v] = attr.unpack_attribute(0);
      check(k === label && !(k in attrs));
      attrs[k] = v;
    }
    return attrs;
  }
  const meta = attributes(file);
  check(meta.platform_ID === 'G19' && meta.production_data_source === 'Realtime' &&
    meta.dataset_name === name && meta.time_coverage_start.endsWith('Z') && meta.time_coverage_end.endsWith('Z') &&
    Date.parse(meta.time_coverage_start) === startMs && Date.parse(meta.time_coverage_end) === startMs+20000);

  function series(field,n){
    const data = file.get(field), shape = data.shape;
    check(n === null ? shape.length === 0 : shape.length === 1 && shape[0] === n);
    check(/^[<>][iuf][1248]$/.test(data.dtype));
    const values = data.value;
    check(values.length === (n ?? 1));
    return {data,values};
  }
  const scalar = k => series(k,null).values[0];
  const lon = series('lon_field_of_view_bounds',2).values, lat = series('lat_field_of_view_bounds',2).values;
  check(Math.min(...lon) <= -130.2 && Math.max(...lon) >= -31 && Math.min(...lat) <= -50 && Math.max(...lat) >= 50 &&
    Math.abs(scalar('nominal_satellite_subpoint_lon')+75.2) < .5 && Math.abs(scalar('nominal_satellite_subpoint_lat')) < .5);
  const count = scalar('flash_count'), nav = scalar('percent_navigated_L1b_events'), loss = scalar('percent_uncorrectable_L0_errors');
  check(Number.isInteger(count) && count >= 0 && count <= 50000 && nav > 0 && nav <= 1 && loss >= 0 && loss < 1);

  function unpack(field,units){
    const {data,values} = series(field,count), attr = attributes(data);
    if(units) check(attr.units === units);
    else {
      const match = /^seconds since (\d{4}-\d\d-\d\d)[ T](\d\d:\d\d:\d\d(?:\.\d+)?)Z?$/.exec(attr.units);
      check(match && Date.parse(match[1]+'T'+match[2]+'Z') === startMs);
    }
    if(field === 'flash_quality_flag') check(attr.flag_meanings.split(/\s+/)[0] === 'good_quality_qf' && attr.flag_values[0] === 0);
    const number = v => Array.isArray(v) ? v[0] : v;
    const scale = number(attr.scale_factor ?? 1), add = number(attr.add_offset ?? 0);
    check(Number.isFinite(scale) && scale > 0 && Number.isFinite(add));
    const dtype = data.dtype, missing = number(attr._FillValue);
    const unsigned = attr._Unsigned === 'true' && dtype[1] === 'i';
    const wrap = 2 ** (8*Number(dtype[2]));
    return values.map(x=>x === missing ? NaN : ((unsigned && x < 0 ? x+wrap : x)*scale+add));
  }
  const ids = series('flash_id',count).values;
  const qf = unpack('flash_quality_flag','1'), lats = unpack('flash_lat','degrees_north');
  const lons = unpack('flash_lon','degrees_east'), offsets = unpack('flash_time_offset_of_last_event');
  const rad = Math.PI/180, bound = Math.cos(55*rad);
  const inside = (a,b)=>Math.abs(a)<=50 && b>=-130.2 && b<=-31 && Math.cos(a*rad)*Math.cos((b+75.2)*rad)>=bound;
  // round(x,3) no Python resolve empates pelo milésimo par.
  function round(x){
    const n = x*1000, floor = Math.floor(n);
    return (n-floor === .5 && floor%2 === 0 ? floor : Math.round(n))/1000;
  }
  const seen = new Set(), flashes = [];
  let rejected = 0;
  for(let i=0;i<count;i++){
    const t = offsets[i], a = lats[i], b = lons[i];
    if(qf[i] !== 0 || !(t >= -5 && t < 20 && Math.abs(a)<=90 && Math.abs(b)<=180)){
      rejected++;
      continue;
    }
    check(Number.isInteger(ids[i]) && !seen.has(ids[i]));
    seen.add(ids[i]);
    const stamp = Math.floor(startMs/1000+t);
    if(stamp*1000 >= windowStartMs && inside(a,b) && inside(round(a),round(b))) flashes.push([stamp,round(a),round(b)]);
  }
  return {flashes,rejected,degraded:nav < 1 || loss > 0};
}
