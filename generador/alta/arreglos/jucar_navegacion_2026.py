#!/usr/bin/env python3
"""Contreras y Benagéber: navegación al día con la resolución de la Presidencia de la Confederación Hidrográfica del Júcar de
30-10-2026 (sustituye a las de 2005, 2006, 2011, 2014 y 2021), su anexo I y el impreso de declaración responsable de 2026.
Cambia el bloque de navegación de las normas, la línea corta de «hoy» y la de EMBS, y deja al día archivos.json y embalses.json.
Se puede repetir. Uso: python3 jucar_navegacion_2026.py [--escribe]"""
import sys, json, re
APP = "/home/user/mi-pantano"
sys.path.insert(0, APP + "/generador")
import brazos
REV = "02-01-2027"
URL = "https://www.chj.es/es-es/ciudadano/tramitesysolicitudes/Documents/Resoluci%c3%b3nNAVEGACI%c3%93N_CHJ30octubre2026.pdf"
F = "Resolución de la Presidencia de la Confederación de 30 de octubre de 2026 sobre navegación, su anexo I de prohibiciones y limitaciones ({}) y el impreso de declaración responsable de 2026"
MOTOR = ("desde el 31‑12‑2026 está prohibido en toda la cuenca el motor de explosión convencional. Valen el eléctrico y los que la norma llama «ecológicos»: cuatro tiempos, o dos tiempos de inyección, "
         "que cumplan la norma EPA o las directivas europeas 2013/53 o 94/25 según su año de fabricación. Un fueraborda moderno de cuatro tiempos normalmente entra; lleva los papeles, porque hay que poder justificarlo.")
COMUN = [
    "DECLARACIÓN RESPONSABLE para cualquier embarcación a vela, remo o motor, sea cual sea su eslora. Se presenta en la Confederación al menos 15 días antes de empezar (un mes si va en papel) y vale "
    "de un mes a un año, lo que se pida; se paga un canon proporcional a los meses. Pescar desde la orilla no la necesita.",
    "PATO (float tube): aquí sí cuenta como embarcación para navegar. La resolución nombra los «patos» entre lo que necesita declaración y el impreso los trae como una clase más (remo, vela, motor y pato). "
    "Las tablas de paddle surf y de kitesurf no llevan matrícula, pero sí necesitan declaración.",
    "Solo de día, entre la salida y la puesta del sol. Velocidad máxima de 16 nudos (30 km/h). Hay que llevar al menos un remo por si falla el motor. Seguro de daños a terceros para las de motor y las de vela "
    "de más de 4 m, y el título que pida la embarcación.",
    "Motos de agua, esquí acuático y carreras de velocidad a motor: prohibidos en toda la cuenca.",
    "Al salir del agua hay que revisar, limpiar y secar la embarcación y todo lo que se haya mojado.",
]
LIBRE = ("En la declaración se elige una sola zona. Con la de zona libre se navega en {} y en los demás embalses libres de la Confederación ({}…), pero no en los de mejillón cebra (Alarcón, Tous, Forata, Sichar…). "
         "Una embarcación que haya estado en aguas con mejillón cebra no puede pasar a zona libre sin acabar su periodo, limpiarse y desinfectarse (anexo V) y presentar dos fotos con fecha de la limpieza "
         "en las que se vea la matrícula; las que vienen de otra cuenca tienen que desinfectarse al entrar y al salir y solo pueden ir a aguas de su misma clase.")
FIN = "La norma es reciente: esta resolución sustituye a las de 2005, 2006, 2011, 2014 y 2021. Es lo que he leído en ella y en su impreso; confírmalo al presentar la declaración."
E = {
    "contreras": dict(
        hoy="remo, vela y motor limpio; a más de 300 m de la presa", f=F.format("Contreras, código T"),
        p=["Contreras es ZONA LIBRE de mejillón cebra, y su única limitación propia en el anexo (código T) es no acercarse a menos de 300 m de la presa: es el círculo rojo del mapa.",
           "MOTOR: se puede navegar a remo, a vela y a motor, pero " + MOTOR,
           LIBRE.format("Contreras", "Benagéber, Loriguilla, Bellús")] + COMUN + [FIN]),
    "benageber": dict(
        hoy="remo, vela y motor limpio; a más de 200 m de la presa", f=F.format("Benagéber, código P"),
        p=["Remo, vela y motor eléctrico, sí.",
           "MOTOR DE EXPLOSIÓN (código P del anexo): " + MOTOR,
           "Prohibido acercarse a menos de 200 m de la presa (círculo rojo del mapa) y a menos de 300 m del aliviadero de superficie.",
           "MEJILLÓN CEBRA: el impreso de 2026 pone Benagéber en la ZONA LIBRE. Pero el texto de su fila en el anexo I, tal como lo he podido leer, empieza con «Confinamiento de embarcaciones», "
           "que es lo propio de las zonas con mejillón. No he podido aclarar cuál de las dos cosas vale: pregúntalo al presentar la declaración.",
           LIBRE.format("Benagéber", "Contreras, Loriguilla, Bellús")] + COMUN + [FIN]),
}
for ide, X in E.items():
    p, d, v, b, Z, alt = brazos.lee(APP, ide)
    N = d["normas"]; nav = N["bloques"][0]; assert nav["t"].startswith("Navegación: Confederación Hidrográfica del Júcar"), nav["t"]
    antes = (N.get("hoy"), nav.get("f"), len(nav["p"]))
    nav["f"] = X["f"]; nav["url"] = URL; nav["p"] = X["p"]; N["hoy"] = X["hoy"]; N["rev"] = REV
    print(ide, "| antes:", antes, "| ahora:", N["hoy"], "|", len(nav["p"]), "párrafos | presaR", d.get("presaR"))
    if "--escribe" in sys.argv:
        ver = brazos.escribe(p, d, {})
        a = json.load(open(p + "archivos.json")); EJ = json.load(open(APP + "/embalses.json"))
        EJ["e"][ide]["v"] = ver; EJ["e"][ide]["mb"] = round(sum(a["t"]) / 1e6, 1)
        open(APP + "/embalses.json", "w", encoding="utf-8").write(json.dumps(EJ, ensure_ascii=False, separators=(",", ":")))
        t = open(APP + "/index.html", encoding="utf-8").read()
        m = re.search(r'(\{id:"%s",[^\n]*?nv:")[^"]*(")' % ide, t); assert m
        t = t[:m.start()] + m.group(1) + X["hoy"] + m.group(2) + t[m.end():]
        open(APP + "/index.html", "w", encoding="utf-8").write(t)
        print("   escrito; v", ver, "mb", EJ["e"][ide]["mb"])
if "--escribe" not in sys.argv:
    print("sin escribir (previo)")
