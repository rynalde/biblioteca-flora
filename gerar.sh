#!/bin/bash
# Gera a coleção inteira, ou só as partes pedidas. uso: ./gerar.sh [ciclo variants nativas novas]
# BLENDER=/caminho/do/blender   PILLOW=/pasta/com/pillow   VEZES=2
cd "$(dirname "$0")" || exit 1
export BLENDER=${BLENDER:-blender} PYTHONPATH=$PWD:${PILLOW:-$PWD/.pillow}
command -v "$BLENDER" > /dev/null || { echo "Blender não encontrado. Defina BLENDER=/caminho/do/blender" >&2; exit 1; }
mkdir -p registros ciclo nativas novas variants
rodar() {
  local s=$1 log=registros/$1${3:+-$3}.log
  "$BLENDER" -b --factory-startup --python-use-system-env --python-exit-code 1 -P "$s.py" ${2:+-- $2} > "$log" 2>&1 || { echo "ERRO em $s.py, veja $log" >&2; return 1; }
  echo "$s.py ${3:+($3) }pronto"
}
parte() {
  case $1 in
    ciclo) rodar ciclo && rodar ciclo --troncos troncos && rodar mostrar_ciclo && rodar verificar_ciclo ;;
    variants) rodar variants && rodar verify ;;
    nativas) rodar nativas && rodar nativas "--leve nativas-leve" leve && rodar pranchas_nativas && rodar margem_nativas && rodar verificar_nativas ;;
    novas) rodar novas && rodar novas --troncos troncos ;;
    *) echo "parte desconhecida: $1" >&2; return 1 ;;
  esac
}
export -f rodar parte
# build.py faz as três árvores de base e as texturas que as outras partes leem.
rodar build || exit 1
[ $# -eq 0 ] && set -- ciclo variants nativas novas
printf '%s\n' "$@" | xargs -P"${VEZES:-2}" -I{} bash -c 'parte {}'
