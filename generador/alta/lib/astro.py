"""Posición del sol (fórmulas de la NOAA): altura y acimut en grados para una fecha, una hora UTC y un lugar."""
import numpy as np

DIAS = [(1, 17), (2, 16), (3, 16), (4, 15), (5, 15), (6, 11), (7, 17), (8, 16), (9, 15), (10, 15), (11, 14), (12, 10)]  # día medio de cada mes (Klein)
def desfase(mes):
    """Minutos que hay que sumar a la hora UTC para tener la hora oficial peninsular (verano de abril a octubre)."""
    return 120 if 4 <= mes <= 10 else 60

def sol(anio, mes, dia, minutos_utc, lat, lon):
    """minutos_utc puede ser un array. Devuelve (altura, acimut) en grados; acimut desde el norte hacia el este."""
    m = np.asarray(minutos_utc, float)
    a, b = (anio, mes) if mes > 2 else (anio - 1, mes + 12)
    A = a // 100; B = 2 - A + A // 4
    jd = int(365.25 * (a + 4716)) + int(30.6001 * (b + 1)) + dia + B - 1524.5 + m / 1440.0
    T = (jd - 2451545.0) / 36525.0
    L0 = np.mod(280.46646 + T * (36000.76983 + T * 0.0003032), 360)
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T); Mr = np.radians(M)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    C = np.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + np.sin(2 * Mr) * (0.019993 - 0.000101 * T) + np.sin(3 * Mr) * 0.000289
    om = 125.04 - 1934.136 * T
    lam = L0 + C - 0.00569 - 0.00478 * np.sin(np.radians(om))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = np.radians(eps0 + 0.00256 * np.cos(np.radians(om)))
    dec = np.arcsin(np.sin(eps) * np.sin(np.radians(lam)))
    y = np.tan(eps / 2) ** 2; L0r = np.radians(L0)
    eot = 4 * np.degrees(y * np.sin(2 * L0r) - 2 * e * np.sin(Mr) + 4 * e * y * np.sin(Mr) * np.cos(2 * L0r) - 0.5 * y * y * np.sin(4 * L0r) - 1.25 * e * e * np.sin(2 * Mr))
    tst = np.mod(m + eot + 4 * lon, 1440); ha = np.radians(tst / 4 - 180)
    la = np.radians(lat)
    cz = np.clip(np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.cos(ha), -1, 1)
    alt = 90 - np.degrees(np.arccos(cz))
    az = np.degrees(np.arctan2(np.sin(ha), np.cos(ha) * np.sin(la) - np.tan(dec) * np.cos(la))) + 180
    return alt, np.mod(az, 360)
