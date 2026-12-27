// Confere roblox/malhas sem o Studio: formato, medidas do catálogo, troncos dentro das árvores e cartões dentro da folha.
import { readFileSync, readdirSync } from 'node:fs'
import { zstdDecompressSync } from 'node:zlib'
import assert from 'node:assert/strict'
const P = new URL('../malhas/', import.meta.url).pathname
const ler = n => zstdDecompressSync(Buffer.from(readFileSync(`${P}${n}.txt`, 'utf8'), 'base64'))
const cat = JSON.parse(readFileSync(P + 'Catalogo.txt', 'utf8'))
const pontos = b => Array.from({ length: b.readUInt32LE(4) }, (_, i) => [0, 2, 4].map(j => b.readInt16LE(12 + i * 15 + j)))
for (const [nome, c] of Object.entries(cat)) {
  const b = ler(nome), n = b.readUInt32LE(4), t = b.readUInt32LE(8), p = pontos(b)
  assert(b.readUInt32LE(0) === 0x334d4600 && b.length === 12 + n * 15 + t * 7 && t === c.tri, nome)
  // Teto da EditableMesh.
  assert(t <= 20000 && n <= 60000, `${nome}: malha grande demais`)
  for (let i = 0; i < t * 3; i++) assert(b.readUInt16LE(12 + n * 15 + Math.floor(i / 3) * 7 + i % 3 * 2) < n, nome)
  for (let j = 0; j < 3; j++) {
    let a = 1e9, z = -1e9; for (const q of p) { a = Math.min(a, q[j]); z = Math.max(z, q[j]) }
    assert(Math.abs((z - a) * .0013 - c.tam[j]) < .004 && Math.abs((z + a) / 2 * .0013 - c.centro[j]) < .004, `${nome}: medida`)
  }
}
let troncos = 0
for (const nome of Object.keys(cat).filter(n => n.endsWith('_Tronco'))) {
  const arvore = new Set(pontos(ler(nome.slice(0, -7))).map(String)), fora = pontos(ler(nome)).filter(q => !arvore.has(String(q))).length
  assert.equal(fora, 0, `${nome}: ${fora} vértices fora da árvore`); troncos++
}
for (const n of ['Ciclo', 'Nativas', 'ImpArvores']) assert.equal(ler(n).length, 1024 * 1024 * 4, n)
const imp = JSON.parse(readFileSync(P + 'ImpMedidas.txt', 'utf8')); let cartoes = 0
for (const g of Object.values(imp)) for (const [n, m] of Object.entries(g)) for (const v of m.v) {
  assert(cat[n] && v.p.length === 7 && v.o.every(x => x >= 0) && v.o[0] + v.o[2] <= 1.0001 && v.o[1] + v.o[3] <= 1.0001, n); cartoes++
}
console.log(`${Object.keys(cat).length} malhas, ${troncos} troncos e ${cartoes} cartões conferidos`, readdirSync(P).length, 'arquivos')
