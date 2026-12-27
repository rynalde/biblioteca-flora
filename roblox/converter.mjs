// GLB para a malha compacta em studs (1 m = 3,57), em roblox/malhas. A textura vai à parte, uma por atlas.
// uso: node roblox/converter.mjs [nome ...]     Lê ciclo/, novas/ e nativas-leve/ (./gerar.sh nativas). Precisa do ImageMagick.
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { zstdCompressSync } from 'node:zlib'
import assert from 'node:assert/strict'

process.chdir(new URL('..', import.meta.url).pathname)
const METRO = 3.57, PASSO = .0013, SAIDA = 'roblox/malhas/'
const pedidos = process.argv.slice(2)
assert(existsSync('nativas-leve'), 'Falta nativas-leve/: rode ./gerar.sh nativas')
mkdirSync(SAIDA, { recursive: true })
const gravar = (nome, b) => { const t = zstdCompressSync(b, { params: { 100: 19 } }).toString('base64'); assert(t.length < 1000000, nome); writeFileSync(SAIDA + nome + '.txt', t) }
for (const [nome, png] of [['Ciclo', 'ciclo/Ciclo.png'], ['Nativas', 'nativas/Nativas.png']])
  gravar(nome, execFileSync('magick', [png, '-depth', '8', 'rgba:-'], { maxBuffer: 5e6 }))

const arq = SAIDA + 'Catalogo.txt', catalogo = pedidos.length && existsSync(arq) ? JSON.parse(readFileSync(arq, 'utf8')) : {}
for (const [pasta, textura] of [['ciclo', 'Ciclo'], ['novas', 'Ciclo'], ['nativas-leve', 'Nativas']])
  for (const f of readdirSync(pasta).filter(f => f.endsWith('.glb') && !f.includes('Animada')).sort()) {
    const nome = f.slice(0, -4)
    if (!pedidos.length || pedidos.includes(nome)) catalogo[nome] = { textura, ...converter(nome, readFileSync(`${pasta}/${f}`)) }
  }
writeFileSync(arq, JSON.stringify(catalogo))
console.log(Object.keys(catalogo).length, 'modelos no catálogo')

function converter(nome, glb) {
  const fim = 20 + glb.readUInt32LE(12), json = JSON.parse(glb.subarray(20, fim)), d = glb.subarray(fim + 8)
  const { attributes: a, indices } = json.meshes[0].primitives[0]
  const campo = (id, largura) => {
    const ac = json.accessors[id], v = json.bufferViews[ac.bufferView]
    assert.equal(ac.componentType, largura === 2 ? 5123 : 5126, nome)
    const ini = (v.byteOffset ?? 0) + (ac.byteOffset ?? 0), passo = v.byteStride ?? largura
    return (i, j = 0) => largura === 2 ? d.readUInt16LE(ini + i * passo) : d.readFloatLE(ini + i * passo + j * 4)
  }
  const P = campo(a.POSITION, 12), N = campo(a.NORMAL, 12), UV = campo(a.TEXCOORD_0, 8), I = campo(indices, 2)
  const n = json.accessors[a.POSITION].count, t = json.accessors[indices].count / 3
  assert(n < 65536 && Number.isInteger(t), nome)
  const b = Buffer.alloc(12 + n * 15 + t * 7), mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]
  b.writeUInt32LE(0x334d4600); b.writeUInt32LE(n, 4); b.writeUInt32LE(t, 8)
  for (let i = 0; i < n; i++) {
    const k = 12 + i * 15
    for (let j = 0; j < 3; j++) { const v = P(i, j) * METRO; mn[j] = Math.min(mn[j], v); mx[j] = Math.max(mx[j], v); b.writeInt16LE(Math.round(v / PASSO), k + j * 2) }
    b.fill(255, k + 6, k + 9)
    for (let j = 0; j < 2; j++) b.writeUInt16LE(Math.round(Math.max(0, Math.min(1, UV(i, j))) * 65535), k + 9 + j * 2)
    let x = N(i, 0), y = N(i, 1), z = N(i, 2); const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= s; z /= s
    if (y < 0) [x, z] = [(1 - Math.abs(z)) * (x < 0 ? -1 : 1), (1 - Math.abs(x)) * (z < 0 ? -1 : 1)]
    b[k + 13] = Math.round(127.5 * (1 + x)); b[k + 14] = Math.round(127.5 * (1 + z))
  }
  for (let i = 0; i < t; i++) for (let j = 0; j < 3; j++) { const v = I(i * 3 + j); assert(v < n); b.writeUInt16LE(v, 12 + n * 15 + i * 7 + 2 * j) }
  gravar(nome, b)
  return { tri: t, tam: mx.map((v, j) => +(v - mn[j]).toFixed(3)), centro: mx.map((v, j) => +((v + mn[j]) / 2).toFixed(3)) }
}
