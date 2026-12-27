// Roda src/client inteiro no Luau de linha de comando, com a API do Roblox simulada em roblox.luau: pega erro de
// execução e confere peça, medida e posição. Não substitui ver no Studio. Precisa do Luau no PATH ou em LUAU.
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { zstdDecompressSync } from 'node:zlib'
import { tmpdir } from 'node:os'
const R = new URL('..', import.meta.url).pathname
const demo = readFileSync(R + 'src/client/init.client.luau', 'utf8')
const cat = JSON.parse(readFileSync(R + 'malhas/Catalogo.txt', 'utf8'))
const usados = Object.keys(cat).filter(n => demo.includes(`"${n}"`))
const lua = v => Array.isArray(v) ? `{${v.map(lua)}}` : v && typeof v === 'object' ? `{${Object.entries(v).map(([k, x]) => `[${JSON.stringify(k)}]=${lua(x)}`)}}` : JSON.stringify(v)
const bruto = n => zstdDecompressSync(Buffer.from(readFileSync(`${R}malhas/${n}.txt`, 'utf8'), 'base64'))
let s = readFileSync(R + 'testes/roblox.luau', 'utf8')
for (const n of usados) s += `DADOS[${JSON.stringify(n)}]=buffer.fromstring("${[...bruto(n)].map(b => '\\' + String(b).padStart(3, '0')).join('')}")\n`
for (const n of ['Ciclo', 'Nativas', 'ImpArvores', 'ImpArvoresN', 'ImpNovas', 'ImpNovasN', 'ImpRasteiras']) s += `DADOS.${n}=buffer.create(${bruto(n).length})\n`
s += `JSON_.Catalogo=${lua(cat)}\nJSON_.ImpMedidas=${lua(JSON.parse(readFileSync(R + 'malhas/ImpMedidas.txt', 'utf8')))}\n`
for (const n of ['Malha', 'Superficie', 'Cartoes', 'Flora']) s += `MODULOS.${n}=function(script)\n${readFileSync(`${R}src/client/${n}.luau`, 'utf8')}\nend\n`
s += `(function(script)\n${demo}\nend)(SCRIPT)\nCONFERIR(${usados.length})\n`
const pasta = mkdtempSync(tmpdir() + '/flora-')
writeFileSync(pasta + '/t.luau', s)
try { process.stdout.write(execFileSync(process.env.LUAU ?? 'luau', [pasta + '/t.luau'])) } finally { rmSync(pasta, { recursive: true }) }
