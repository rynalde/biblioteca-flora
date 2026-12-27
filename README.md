# Biblioteca de flora

Plantas do Brasil geradas por código no Blender, com folha por folha modelada. São 165 modelos `.glb`: 29 espécies, mais palha, toco e troncos caídos.

![Sumaúma, açaí, buriti, pequi, juazeiro e mandacaru](galeria/arvores.jpg)
![Ciclo de vida de araribá, babaçu, bananeira e coqueiro](galeria/ciclo.jpg)
![Doze nativas do Maranhão](galeria/nativas.jpg)
![Plantas baixas e troncos](galeria/baixas.jpg)

| pasta | o que tem | gerador |
|---|---|---|
| raiz | araribá, babaçu e bananeira de base | `build.py` |
| [`ciclo/`](ciclo) | araribá, babaçu, bananeira e coqueiro do broto à planta seca, com folhas, flores, frutos, cachos e troncos soltos ([tabela](ciclo/catalogo.csv)) | `ciclo.py` |
| [`variants/`](variants) | nove variações das três de base ([imagem](galeria/variacoes.jpg)) | `variants.py` |
| [`nativas/`](nativas) | doze rasteiras, arbustos e plantas de água, em três tamanhos ([tabela](nativas/catalogo.csv)) | `nativas.py` |
| [`novas/`](novas) | sumaúma, açaí, pequi, buriti, mandacaru, juazeiro, tucum, capim-dourado, xique-xique, cipó, vitória-régia, aguapé, capim alagado, palha e troncos caídos, toco com cogumelos | `novas.py` |

Os modelos estão em metros, com o pé no chão e a textura embutida. As folhas têm uma face só: ative a exibição dos dois lados no seu programa. Os `_Folha_Caindo_Animada` trazem a queda da folha como animação; o resto é parado.

## Gerar

Precisa do Blender 5.3, do bash e do Pillow instalado para o Python do Blender:

```sh
/pasta/do/blender/5.3/python/bin/python3.13 -m pip install --target .pillow pillow   # uma vez
BLENDER=/caminho/do/blender ./gerar.sh               # tudo
BLENDER=/caminho/do/blender ./gerar.sh novas ciclo   # só estas partes
```

O script refaz os `.glb` e também grava `.fbx`, `.blend` e fotos, que ficam fora do Git. No fim reimporta os modelos de `ciclo`, `variants` e `nativas` e confere triângulos, medidas e textura. `VEZES` muda quantos Blenders rodam juntos (o padrão é 2).

Para refazer uma espécie só de `novas.py`:

```sh
PYTHONPATH=.pillow blender -b --python-use-system-env -P novas.py -- Acai Pequi
```

## Criar uma planta

Escreva uma função em `novas.py` e acrescente o nome em `SPECIES`. As peças prontas são `limb` (tronco e galho em curva), `leaflet`, `fingers`, `sprig`, `feather` e `fan` (folhas) e `oval` (fruto). O último número de cada peça é a casa de cor do atlas `ciclo/Ciclo.png`.

## Roblox

A branch [`roblox`](../../tree/roblox) traz a adaptação para o Roblox: FBX em studs, malha compacta e cartões para ver a mata de longe.

## Créditos

A seleção das doze nativas usa a [Flora e Funga do Brasil, Jardim Botânico do Rio de Janeiro](https://doi.org/10.15468/1mtkaw), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Nome aceito e ocorrência no Maranhão vêm de lá; porte, forma e agrupamento são interpretação artística.

## Licença

[MIT](LICENSE).
