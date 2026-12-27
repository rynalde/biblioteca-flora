// Compara duas pastas de malhas compactas pelo conjunto de triângulos: o Blender muda a ordem dos vértices entre execuções.
// uso: node roblox/testes/comparar.mjs <pasta A> <pasta B>
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { zstdDecompressSync } from 'node:zlib'
const [A, B] = process.argv.slice(2)
const ler = f => zstdDecompressSync(Buffer.from(readFileSync(f, 'utf8'), 'base64'))
// Centro e cor de cada triângulo; casa com o mais próximo da grade vizinha, para o arredondamento não contar como diferença.
function centros(b) {
  const n = b.readUInt32LE(4), t = b.readUInt32LE(8), r = []
  for (let i = 0; i < t; i++) {
    const c = [0, 0, 0, 0, 0]
    for (let j = 0; j < 3; j++) { const k = 12 + b.readUInt16LE(12 + n * 15 + i * 7 + j * 2) * 15; for (let q = 0; q < 3; q++) c[q] += b.readInt16LE(k + q * 2) / 3; c[3] += b.readUInt16LE(k + 9) / 3; c[4] += b.readUInt16LE(k + 11) / 3 }
    r.push(c)
  }
  return r
}
let iguais = 0, ruins = 0
for (const f of readdirSync(A).filter(f => f.endsWith('.txt') && existsSync(`${B}/${f}`) && !/^(Imp|Ciclo|Nativas|Catalogo)/.test(f))) {
  const a = centros(ler(`${A}/${f}`)), b = centros(ler(`${B}/${f}`)), grade = new Map(), G = 8
  for (const c of b) { const k = c.slice(0, 3).map(v => Math.floor(v / G)).join(); grade.has(k) ? grade.get(k).push(c) : grade.set(k, [c]) }
  let faltam = Math.abs(a.length - b.length)
  for (const c of a) {
    const g = c.slice(0, 3).map(v => Math.floor(v / G)); let achou = false
    for (let x = -1; x < 2 && !achou; x++) for (let y = -1; y < 2 && !achou; y++) for (let z = -1; z < 2 && !achou; z++) {
      const l = grade.get([g[0] + x, g[1] + y, g[2] + z].join()); if (!l) continue
      const i = l.findIndex(d => Math.abs(d[0] - c[0]) < 3 && Math.abs(d[1] - c[1]) < 3 && Math.abs(d[2] - c[2]) < 3 && Math.abs(d[3] - c[3]) < 40 && Math.abs(d[4] - c[4]) < 40)
      if (i >= 0) { l.splice(i, 1); achou = true }
    }
    if (!achou) faltam++
  }
  if (faltam) { ruins++; console.log(`${f}: ${faltam} de ${a.length} triângulos sem par`) } else iguais++
}
console.log(`${iguais} iguais, ${ruins} diferentes`)
process.exitCode = ruins ? 1 : 0
