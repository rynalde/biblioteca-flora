# Adaptação para o Roblox

O gerador da `main` não muda. Esta pasta leva as plantas para o Roblox em studs (1 m = 3,57 studs), com o pé na origem. Nenhuma passa de 11 mil triângulos.

## Caminho curto: Import 3D

Os 158 arquivos de [`fbx/`](fbx) entram pelo Import 3D do Studio, já em studs e com a textura embutida. Ligue *DoubleSided* na peça, porque as folhas têm uma face só. Os `_Tronco` são o tronco sozinho da árvore de mesmo nome, no mesmo lugar: servem de colisão.

## Malha montada pelo jogo

`malhas/` guarda 149 modelos compactados em texto, e `src/client` monta as peças com EditableMesh e EditableImage. Ligue *Allow Mesh / Image APIs* em Experience Settings > Security.

```sh
rojo build roblox -o flora.rbxlx     # lugar de demonstração: plantas inteiras na frente, cartões atrás
```

```lua
local coco = Flora.nova("Coqueiro_FrutosMaduros", CFrame.new(0, 0, 0), 1)   -- nome, pé, escala
coco.Parent = workspace
```

| arquivo | o que faz |
|---|---|
| `Flora.luau` | cria a planta pelo nome; cópias dividem malha e textura. `Flora.catalogo` tem triângulos, tamanho e centro de cada uma |
| `Malha.luau` | monta uma malha compacta |
| `Superficie.luau` | cor, recorte e rugosidade; `molhar(0..1)` molha todas as plantas de uma vez |
| `Cartoes.luau` | cartões recortados para ver de longe: dez árvores e doze rasteiras, com normal para receber a luz do sol. `Cartoes.vista` escolhe o desenho pelo rumo da câmera |

O carregador e os cartões foram separados do jogo Jirau e ainda não rodaram no Studio neste formato. O Import 3D também não foi testado lá: os FBX foram reimportados e conferidos no Blender. Fora do Studio passam os testes abaixo.

## Gerar de novo

Da raiz do repositório, com o Blender 5.3, o Node 22.15 ou mais novo e o ImageMagick 7:

```sh
./gerar.sh
node roblox/converter.mjs                                   # malhas compactas, texturas e catálogo
node roblox/cartoes.mjs                                     # cartões de longe
blender -b --factory-startup -P roblox/blender/fbx.py       # fbx/
```

As nativas entram em `malhas/` na versão leve, que o `gerar.sh` grava em `nativas-leve/`. Em `fbx/` elas vão completas.

## Testes, sem Studio

```sh
node roblox/testes/malhas.mjs                 # formato, medidas, troncos dentro das árvores
node roblox/testes/cliente.mjs                # roda src/client com a API simulada; precisa do Luau no PATH ou em LUAU
node roblox/testes/comparar.mjs pastaA pastaB # duas gerações têm os mesmos triângulos?
```
