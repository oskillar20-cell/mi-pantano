#!/bin/bash
# Cola: prepara y clasifica el satélite de varios embalses, uno detrás de otro. Uso: ./cola.sh id1 id2 ...
cd /home/user/alta
for i in "$@"; do
  echo "$(date -u +%F\ %T) empieza $i" >> cola.log
  ./corre_todo.sh $i; r=$?; echo "$(date -u +%F\ %T) acaba $i (salida $r)" >> cola.log
done
