/* O exemplo de lab.test_lightning.example foi regravado como HDF5 v108
   com track_order, strings fixas, gzip e shuffle. Os atributos extras forçam
   armazenamento denso na raiz e em flash_quality_flag, como nos arquivos reais.
   Resultados esperados conferidos em lab.lightning.parse. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const read = name => fs.readFileSync(path.join(__dirname, '..', 'src', name+'.js'),'utf8');
const decode = new Function(read('vendor/glm-hdf5')+'\n'+read('glm-decode')+'\nreturn decodeGlm;')();
const file = require('node:zlib').gunzipSync(fs.readFileSync(path.join(__dirname,'fixtures','glm.nc.gz')));
const key = 'GLM-L2-LCFA/2027/001/00/OR_GLM-L2-LCFA_G19_s20270010004400_e20270010005000_c20270010005030.nc';
const start = Date.parse('2027-01-01T00:04:40Z'), t = start/1000;
const run = (input=file,k=key,at=start,begin=start-540000)=>decode(Uint8Array.from(input).buffer,k,at,begin);
assert.deepEqual(run(),{flashes:[[t+16,-23.5,-42.25],[t-1,-23,-45.78]],rejected:4,degraded:false});
assert.deepEqual(run(file,key,start,start).flashes,[[t+16,-23.5,-42.25]]);
assert.throws(()=>run(file.subarray(0,-1)));
assert.throws(()=>run(file,key.replace('5030.nc','5050.nc')));
assert.throws(()=>run(file,key,start-20000));
for(const field of ['Realtime','2027-01-01T00:04:40Z','good_quality_qf','degrees_north','seconds since']){
  const corrupt = Buffer.from(file), i = corrupt.indexOf(field);
  assert.ok(i>=0);
  corrupt[i]=88;
  assert.throws(()=>run(corrupt),field);
}
console.log('OK · leitor GLM, qualidade, intervalo em inteiro sem sinal, virada UTC, recorte e arquivos incompatíveis.');
