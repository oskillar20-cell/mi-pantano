#!/bin/bash
# Vuelve a montar un embalse después de recalcular su fondo (fondo.py): capas, sol, temperatura, ficha, paquete y estructuras.
# Uso: ./rehace.sh <id>      Deja el registro de cada paso en dat/<id>/<paso>.out y una línea por paso en dat/<id>/rehace.log
cd /home/user/alta
i=$1; L=dat/$i/rehace.log; : > $L
paso() { n=$1; shift; echo "$(date -u +%T) $n" >> $L; "$@" > dat/$i/$n.out 2>&1; r=$?; echo "$(date -u +%T) $n fin $r" >> $L; [ $r -eq 0 ] || exit $r; }
paso monta_a python3 monta_a.py $i
paso monta_b python3 monta_b.py $i
paso monta_c python3 monta_c.py $i
paso sol python3 monta_sol.py $i
paso temp python3 monta_temp.py $i
paso monta_d python3 monta_d.py $i fotos,datos,mini,paq,lista
paso estr python3 monta_estr.py $i
paso lista python3 monta_d.py $i lista      # estr.json ha cambiado: la lista de archivos (tamaños y huellas) se hace al final
echo "$(date -u +%T) TODO BIEN" >> $L
