// Cartões de longe, assados das próprias malhas de roblox/malhas: cor com recorte e normal, para o cartão receber a
// luz do sol como a árvore receberia. Hemisfério reduzido ao anel que se vê do chão: 8 rumos por árvore, 4 por rasteira.
// uso: node roblox/cartoes.mjs [--png pasta]     Rode antes roblox/converter.mjs.
import { readFileSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { zstdCompressSync, zstdDecompressSync } from 'node:zlib'
import assert from 'node:assert/strict'

const LADO = 1024, SS = 4
const ler = f => zstdDecompressSync(Buffer.from(readFileSync(f, 'utf8'), 'base64'))
process.chdir(new URL('..', import.meta.url).pathname)
const caminho = n => `roblox/malhas/${n}.txt`

function malha(nome) {
  const b = ler(caminho(nome))
  assert.equal(b.readUInt32LE(0), 0x334d4600)
  const n = b.readUInt32LE(4), t = b.readUInt32LE(8)
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), UV = new Float32Array(n * 2), I = new Uint16Array(t * 3)
  for (let i = 0; i < n; i++) {
    const k = 12 + i * 15
    for (let j = 0; j < 3; j++) P[i * 3 + j] = b.readInt16LE(k + j * 2) * .0013
    UV[i * 2] = b.readUInt16LE(k + 9) / 65535; UV[i * 2 + 1] = b.readUInt16LE(k + 11) / 65535
    let x = b[k + 13] / 127.5 - 1, z = b[k + 14] / 127.5 - 1, y = 1 - Math.abs(x) - Math.abs(z)
    if (y < 0) [x, z] = [(1 - Math.abs(z)) * (x < 0 ? -1 : 1), (1 - Math.abs(x)) * (z < 0 ? -1 : 1)]
    const l = Math.hypot(x, y, z); N[i * 3] = x / l; N[i * 3 + 1] = y / l; N[i * 3 + 2] = z / l
  }
  for (let i = 0; i < t; i++) for (let j = 0; j < 3; j++) I[i * 3 + j] = b.readUInt16LE(12 + n * 15 + i * 7 + 2 * j)
  return { n, t, P, N, UV, I }
}

function folha(textura, lista, cw, ch, vistas) {
  const cor = Buffer.alloc(LADO * LADO * 4), nor = Buffer.alloc(LADO * LADO * 4), medidas = {}
  const cols = Math.floor(LADO / cw)
  lista.forEach((nome, qual) => {
    const m = malha(nome)
    let raio = 0, y0 = 1e9, y1 = -1e9
    for (let i = 0; i < m.n; i++) {
      raio = Math.max(raio, Math.hypot(m.P[i * 3], m.P[i * 3 + 2])); y0 = Math.min(y0, m.P[i * 3 + 1]); y1 = Math.max(y1, m.P[i * 3 + 1])
    }
    // Uma margem de dois pixels impede que a célula vizinha vaze no filtro.
    const folga = 1 + 4 / cw
    const larg = Math.max(2 * raio, (y1 - y0) * cw / ch) * folga, alto = larg * ch / cw
    const base = y0 - (alto - (y1 - y0)) * .5 * (2 / ch) * 2
    // Onde o machado bate: centro e raio do tronco a 2,3 studs do chão, para o corte ficar colado na casca.
    const tr = [0, 0, 0, 0]
    for (let i = 0; i < m.n; i++) if (Math.abs(m.P[i * 3 + 1] - 2.3) < 1.6 && Math.hypot(m.P[i * 3], m.P[i * 3 + 2]) < 1.8) { tr[0] += m.P[i * 3]; tr[1] += m.P[i * 3 + 2]; tr[2]++ }
    const tx = tr[0] / (tr[2] || 1), tz = tr[1] / (tr[2] || 1)
    for (let i = 0; i < m.n; i++) if (Math.abs(m.P[i * 3 + 1] - 2.3) < 1.6 && Math.hypot(m.P[i * 3], m.P[i * 3 + 2]) < 1.8) tr[3] += Math.hypot(m.P[i * 3] - tx, m.P[i * 3 + 2] - tz)
    medidas[nome] = { q: qual, t: [tx, tz, tr[3] / (tr[2] || 1)].map(v => +v.toFixed(3)), l: +larg.toFixed(3), a: +alto.toFixed(3), b: +base.toFixed(3) }
    const centro = y0 + (y1 - y0) * .62
    for (let v = 0; v < vistas; v++) {
      const w = cw * SS, h = ch * SS, Z = new Float32Array(w * h).fill(-1e9), C = new Float32Array(w * h * 3), M = new Float32Array(w * h * 3)
      const a = v * 2 * Math.PI / vistas, s = Math.sin(a), c = Math.cos(a)
      const el = 9 * Math.PI / 180, se = Math.sin(el), ce = Math.cos(el)
      // direita, cima e para a câmera, com a câmera um pouco acima do horizonte
      const X = i => m.P[i * 3] * c - m.P[i * 3 + 2] * s, F = i => m.P[i * 3] * s + m.P[i * 3 + 2] * c
      for (let t = 0; t < m.t; t++) {
        const id = [0, 1, 2].map(j => m.I[t * 3 + j])
        const q = id.map(i => [(X(i) / larg + .5) * w, (1 - (m.P[i * 3 + 1] - base) / alto) * h, F(i) * ce + m.P[i * 3 + 1] * se])
        const area = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1])
        if (Math.abs(area) < 1e-6) continue
        const x0 = Math.max(0, Math.floor(Math.min(q[0][0], q[1][0], q[2][0]))), xf = Math.min(w - 1, Math.ceil(Math.max(q[0][0], q[1][0], q[2][0])))
        const yA = Math.max(0, Math.floor(Math.min(q[0][1], q[1][1], q[2][1]))), yf = Math.min(h - 1, Math.ceil(Math.max(q[0][1], q[1][1], q[2][1])))
        for (let y = yA; y <= yf; y++) for (let x = x0; x <= xf; x++) {
          const px = x + .5, py = y + .5
          const e0 = ((q[1][0] - px) * (q[2][1] - py) - (q[2][0] - px) * (q[1][1] - py)) / area
          const e1 = ((q[2][0] - px) * (q[0][1] - py) - (q[0][0] - px) * (q[2][1] - py)) / area
          const e2 = 1 - e0 - e1
          if (e0 < -1e-4 || e1 < -1e-4 || e2 < -1e-4) continue
          const z = e0 * q[0][2] + e1 * q[1][2] + e2 * q[2][2], k = y * w + x
          if (z <= Z[k]) continue
          const mix = (A, n, j) => e0 * A[id[0] * n + j] + e1 * A[id[1] * n + j] + e2 * A[id[2] * n + j]
          const tx = Math.min(1023, Math.max(0, Math.floor(mix(m.UV, 2, 0) * 1024))), ty = Math.min(1023, Math.max(0, Math.floor(mix(m.UV, 2, 1) * 1024)))
          const o = (ty * 1024 + tx) * 4
          if (textura[o + 3] < 110) continue
          Z[k] = z
          let nx = mix(m.N, 3, 0), ny = mix(m.N, 3, 1), nz = mix(m.N, 3, 2)
          let vx = nx * c - nz * s, vz = nx * s + nz * c
          if (vz < 0) { vx = -vx; ny = -ny; vz = -vz } // folha de duas faces
          // Metade da normal vem do volume da copa: a luz desenha a massa, não cada folha.
          const wx = (e0 * X(id[0]) + e1 * X(id[1]) + e2 * X(id[2])), wy = mix(m.P, 3, 1) - centro
          const r = Math.hypot(wx, wy, raio * .7) || 1
          const n3 = [vx * .5 + wx / r * .6, ny * .5 + wy / r * .6, vz * .5 + raio * .7 / r * .6], l = Math.hypot(...n3)
          for (let j = 0; j < 3; j++) M[k * 3 + j] = n3[j] / l
          // Oclusão: o miolo e a parte de trás da copa recebem menos céu.
          const fundo = Math.max(0, Math.min(1, (z + raio * .7) / (raio * 1.7)))
          const ao = .58 + .42 * fundo
          for (let j = 0; j < 3; j++) C[k * 3 + j] = Math.pow(textura[o + j] / 255, 2.2) * ao
        }
      }
      const cel = qual * vistas + v, ox = (cel % cols) * cw, oy = Math.floor(cel / cols) * ch
      assert(oy + ch <= LADO, nome)
      for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
        let q = 0; const r = [0, 0, 0], nn = [0, 0, 0]
        for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) {
          const k = (y * SS + j) * w + x * SS + i
          if (Z[k] < -1e8) continue
          q++
          for (let u = 0; u < 3; u++) { r[u] += C[k * 3 + u]; nn[u] += M[k * 3 + u] }
        }
        const o = ((oy + y) * LADO + ox + x) * 4
        if (!q) continue
        const l = Math.hypot(...nn) || 1
        for (let u = 0; u < 3; u++) { cor[o + u] = Math.round(255 * Math.pow(r[u] / q, 1 / 2.2)); nor[o + u] = Math.round(127.5 * (1 + nn[u] / l)) }
        // Folha fina não some: a cobertura é reforçada, como no alpha-to-coverage com mip.
        cor[o + 3] = Math.min(255, Math.round(255 * Math.min(1, q / (SS * SS) * 1.9)))
        nor[o + 3] = 255
      }
    }
  })
  // Silhueta: seis faixas com largura própria. O cartão deixa de ser um retângulo quase todo vazio e o preenchimento cai.
  lista.forEach((nome, qual) => {
    medidas[nome].v = Array.from({ length: vistas }, (_, v) => {
      const cel = qual * vistas + v, ox = (cel % cols) * cw, oy = Math.floor(cel / cols) * ch, F = 6
      const linhas = Array.from({ length: ch }, (_, y) => {
        let a = cw, b = -1
        for (let x = 0; x < cw; x++) if (cor[((oy + y) * LADO + ox + x) * 4 + 3] > 20) { a = Math.min(a, x); b = Math.max(b, x) }
        return [a, b]
      })
      const cheias = linhas.map((l, y) => l[1] < 0 ? -1 : y).filter(y => y >= 0)
      const t = Math.max(0, cheias[0] - 1), f = Math.min(ch, cheias.at(-1) + 2)
      const corte = Array.from({ length: F + 1 }, (_, k) => Math.round(t + (f - t) * k / F))
      const faixa = Array.from({ length: F }, (_, k) => {
        let a = cw, b = -1
        for (let y = corte[k]; y < corte[k + 1]; y++) { a = Math.min(a, linhas[y][0]); b = Math.max(b, linhas[y][1]) }
        return b < 0 ? [cw / 2, cw / 2] : [Math.max(0, a - 1), Math.min(cw, b + 2)]
      })
      // Cada linha: y, esquerda e direita, em fração da célula.
      const pts = corte.map((y, k) => {
        const viz = [faixa[k - 1], faixa[k]].filter(Boolean)
        return [y / ch, Math.min(...viz.map(q => q[0])) / cw, Math.max(...viz.map(q => q[1])) / cw].map(q => +q.toFixed(4))
      })
      return { o: [ox / LADO, oy / LADO, cw / LADO, ch / LADO], p: pts }
    })
  })
  dilatar(cor, nor)
  return { cor, nor, medidas }
}
// Espalha a cor da borda para dentro do vazio: sem isso o filtro traz um contorno preto.
function dilatar(cor, nor) {
  const cheio = new Uint8Array(LADO * LADO)
  for (let i = 0; i < cheio.length; i++) cheio[i] = cor[i * 4 + 3] > 0 ? 1 : 0
  for (let passo = 0; passo < 10; passo++) {
    const novos = []
    for (let y = 0; y < LADO; y++) for (let x = 0; x < LADO; x++) {
      const i = y * LADO + x
      if (cheio[i]) continue
      let q = 0; const s = [0, 0, 0, 0, 0, 0]
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const X = x + dx, Y = y + dy, k = Y * LADO + X
        if (X < 0 || Y < 0 || X >= LADO || Y >= LADO || !cheio[k]) continue
        q++
        for (let j = 0; j < 3; j++) { s[j] += cor[k * 4 + j]; s[j + 3] += nor[k * 4 + j] }
      }
      if (q) novos.push([i, s.map(v => v / q)])
    }
    for (const [i, s] of novos) { cheio[i] = 1; for (let j = 0; j < 3; j++) { cor[i * 4 + j] = s[j]; nor[i * 4 + j] = s[j + 3] } }
  }
  for (let i = 0; i < cheio.length; i++) { if (!cheio[i]) { cor[i * 4] = 70; cor[i * 4 + 1] = 92; cor[i * 4 + 2] = 48; nor[i * 4] = nor[i * 4 + 1] = 128; nor[i * 4 + 2] = 255 } nor[i * 4 + 3] = 255 }
}
function metade(b) {
  const L = LADO / 2, r = Buffer.alloc(L * L * 4)
  for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) for (let j = 0; j < 4; j++) {
    const o = (y * 2 * LADO + x * 2) * 4 + j
    r[(y * L + x) * 4 + j] = (b[o] + b[o + 4] + b[o + LADO * 4] + b[o + LADO * 4 + 4]) / 4
  }
  return r
}
// A folha das novas ocupa três fileiras: só elas vão para o jogo.
const fileiras = (b, px) => b.subarray(0, LADO * px * 4)
const salvar = (nome, b) => { const t = zstdCompressSync(b, { params: { 100: 19 } }).toString('base64'); writeFileSync(`roblox/malhas/${nome}.txt`, t); console.log(nome, t.length) }

const arvores = ['Babacu_FrutosMaduros', 'Coqueiro_FrutosMaduros', 'Arariba_Adulto', 'Bananeira_FrutosMaduros']
const novas = ['Sumauma_Adulto', 'Acai_FrutosMaduros', 'Pequi_FrutosMaduros', 'Buriti_FrutosMaduros', 'Mandacaru_FrutosMaduros', 'Juazeiro_FrutosMaduros']
const rasteiras = ['Junco', 'Aninga', 'Salsa', 'GramaTapete', 'Vedelia', 'Dormideira', 'CapimForquilha', 'Chanana', 'Heliconia', 'PimentaMacaco', 'CanelaVelho', 'Ninfeia'].map(n => n + '_Grupo')
const A = folha(ler('roblox/malhas/Ciclo.txt'), arvores, 128, 256, 8)
const B = folha(ler('roblox/malhas/Ciclo.txt'), novas, 128, 192, 4)
const R = folha(ler('roblox/malhas/Nativas.txt'), rasteiras, 128, 128, 4)
const png = process.argv.indexOf('--png')
if (png > 0) for (const [n, b] of [['A', A.cor], ['An', A.nor], ['B', B.cor], ['R', R.cor]]) execFileSync('magick', ['-size', '1024x1024', '-depth', '8', 'rgba:-', `${process.argv[png + 1]}/imp${n}.png`], { input: b })
salvar('ImpArvores', A.cor); salvar('ImpArvoresN', metade(A.nor)); salvar('ImpNovas', fileiras(B.cor, 576)); salvar('ImpNovasN', metade(B.nor).subarray(0, 512 * 288 * 4)); salvar('ImpRasteiras', metade(R.cor))
writeFileSync('roblox/malhas/ImpMedidas.txt', JSON.stringify({ arvores: A.medidas, novas: Object.fromEntries(Object.entries(B.medidas).map(([n, m]) => [n, { ...m, v: m.v.map(v => ({ ...v, o: [v.o[0], +(v.o[1] * LADO / 576).toFixed(5), v.o[2], +(v.o[3] * LADO / 576).toFixed(5)] })) }])), rasteiras: R.medidas }))
const area = m => { let s = 0, n = 0; for (const k in m) for (const v of m[k].v) { n++; for (let i = 0; i < v.p.length - 1; i++) s += (v.p[i + 1][0] - v.p[i][0]) * (v.p[i][2] - v.p[i][1] + v.p[i + 1][2] - v.p[i + 1][1]) / 2 } return (100 * s / n).toFixed(0) + '%' }
console.log('área desenhada do cartão: árvores', area(A.medidas), 'novas', area(B.medidas), 'rasteiras', area(R.medidas))
