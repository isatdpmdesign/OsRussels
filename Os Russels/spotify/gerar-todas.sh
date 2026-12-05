#!/usr/bin/env bash
# Regera todas as capas. Título vem do texto do YouTube; ajustes de quebra/foco abaixo.
cd "$(dirname "$0")"
declare -A TIT=( [1]="O lugar que|ficou vazio" [5]="O que as|mãos sabem" )
declare -A FOCO=( [1]=0.3 )
for f in ../youtube/imagens/cap*.jpg; do
  n=$((10#$(basename "$f" .jpg | tr -dc 0-9)))
  t=${TIT[$n]:-$(sed -n '/## Título/{n;p}' "../youtube/textos/cap$(printf %02d $n).md" | sed -E 's/.*Capítulo [0-9]+: (.*) \| .*/\1/')}
  python3 gerar-capa.py --cap $n --titulo "$t" --foco ${FOCO[$n]:-0.5}
done
