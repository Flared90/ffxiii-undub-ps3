#!/usr/bin/env python3
"""Undub di Final Fantasy XIII (PS3): base asiatica, testi europei.

La versione asiatica ha le voci giapponesi, il labiale giusto e i testi in
inglese. Questo programma sostituisce testi e immagini inglesi con quelli della
lingua scelta, presi dalla versione europea. Le copie originali non vengono
modificate: in uscita ci sono solo gli archivi cambiati.
"""
import argparse
import os
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ztr
from archivi import aggiorna_elenco, leggi_elenco, leggi_file, leggi_grezzo, sistema

LINGUE = {"it": "italiano", "fr": "francese", "gr": "tedesco", "sp": "spagnolo"}

# Tre battute che in giapponese si sentono, ma che nei testi italiani sono vuote
SCENA = "txtres/event/ev_hang_270/txtres_us.ztr"
AGGIUNTE = {
    "$ehang270_030mq": b"Nah, per me basta cos\x85\xcb.\0\1Maqui",
    "$ehang270_032yj": b"Basta quando lo diciamo noi.\0\1Yuj",
    "$ehang270_034mq": b"Ahi!\0\1Maqui",
}


class Gioco:
    """Una copia estratta del gioco. lato = 'c' (asiatica) oppure 'u' (europea)."""

    def __init__(self, cartella, lato):
        self.lato, self.dati = lato, None
        for c in (cartella, os.path.join(cartella, "PS3_GAME")):
            if os.path.isdir(os.path.join(c, "USRDIR", "white_data")):
                self.dati = os.path.join(c, "USRDIR", "white_data")
        nome = f"sys/filelist{lato}.ps3.bin"
        if not self.dati or not os.path.exists(os.path.join(self.dati, nome)):
            quale = "asiatica" if lato == "c" else "europea"
            raise SystemExit(f"{cartella}: non sembra la versione {quale} (manca {nome})")
        with open(os.path.join(self.dati, nome), "rb") as f:
            self.elenco = f.read()
        self.nome_archivio = f"sys/white_img{lato}.ps3.bin"
        self.archivio = open(os.path.join(self.dati, self.nome_archivio), "rb")
        self.voci = leggi_elenco(self.elenco)
        self.per_nome = {v.percorso: v for v in self.voci}

    def leggi(self, percorso):
        return leggi_file(self.archivio, self.per_nome[percorso])

    def zone(self):
        """{numero: (nome dell'elenco, nome dell'archivio)}"""
        inizio, fine, r = "zone/filelist_z", f"{self.lato}.ps3.bin", {}
        for p in self.per_nome:
            if p.startswith(inizio) and p.endswith(fine):
                n = p[len(inizio):-len(fine)]
                a = f"zone/white_z{n}{self.lato}_img.ps3.bin"
                if os.path.exists(os.path.join(self.dati, a)):
                    r[n] = (p, a)
        return r


def nella_lingua(percorso, l):
    return percorso.replace(".us.", f".{l}.").replace("_us.", f"_{l}.")


def adatta_scheda(us, tradotta, l):
    """Scheda grafica tradotta, ma con i nomi interni e i codici che si aspetta la base."""
    b, lingua = bytearray(tradotta), b"_" + l.encode()
    i = us.find(b"_us")
    while i >= 0:
        if b[i:i + 3] == lingua:
            b[i:i + 3] = b"_us"
        i = us.find(b"_us", i + 3)
    i = us.find(b"SEDB")
    while i >= 0:
        b[i + 0x18:i + 0x1C] = us[i + 0x18:i + 0x1C]
        i = us.find(b"SEDB", i + 4)
    return bytes(b)


def immagini(asia, eu, l):
    nuovi = {}
    for p in asia.per_nome:
        if not ("_us.ps3" in p or ".us.ps3" in p) or p.startswith(("sound", "db")):
            continue
        q = nella_lingua(p, l)
        if q not in eu.per_nome:
            continue
        a, b = asia.leggi(p), eu.leggi(q)
        if not p.endswith("imgb"):
            if len(a) != len(b):
                print("  lascio in inglese, struttura diversa:", p)
                continue
            b = adatta_scheda(a, b, l)
        if a != b:
            nuovi[p] = b
    return nuovi


def testi(voci_a, leggi_a, voci_e, leggi_e, l, aggiunte):
    europei, nuovi = {v.percorso: v for v in voci_e}, {}
    for v in voci_a:
        q = v.percorso[:-len("_us.ztr")] + f"_{l}.ztr"
        if not v.percorso.endswith("_us.ztr") or q not in europei:
            continue
        b = leggi_e(europei[q])
        if aggiunte and l == "it" and v.percorso == SCENA:
            ident, righe = ztr.leggi(b)
            righe = [AGGIUNTE[i] if i in AGGIUNTE and r.startswith(b"\0\1") else r for i, r in zip(ident, righe)]
            b = ztr.crea(b[:8], ident, righe)
        if b != leggi_a(v):
            nuovi[v.percorso] = b
    return nuovi


def copia(sorgente, dest, scritture, grandezza):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(sorgente, "rb") as f, open(dest, "wb") as g:
        shutil.copyfileobj(f, g, 1 << 24)
        for pos, d in sorted(scritture):
            fine = g.seek(0, 2)
            if pos > fine:
                g.write(b"\0" * (pos - fine))
            g.seek(pos)
            g.write(d)
        if g.seek(0, 2) != grandezza:
            raise SystemExit(f"{dest}: grandezza inattesa")


def controlla(originale, voci_prima, creato, voci_dopo, nuovi):
    """Rilegge l'archivio creato: ogni file e' quello nuovo oppure identico all'originale."""
    with open(originale, "rb") as a, open(creato, "rb") as b:
        for p, q in zip(voci_prima, voci_dopo):
            if p.percorso != q.percorso:
                raise SystemExit("Verifica fallita: ordine dell'elenco")
            bene = leggi_file(b, q) == nuovi[q.percorso] if q.percorso in nuovi \
                else q == p and leggi_grezzo(b, q) == leggi_grezzo(a, p)
            if not bene:
                raise SystemExit(f"Verifica fallita: {q.percorso}")


def crea(asia, eu, uscita, l, aggiunte=True):
    dest = os.path.join(uscita, "PS3_GAME", "USRDIR", "white_data")
    if os.path.abspath(dest) in (os.path.abspath(asia.dati), os.path.abspath(eu.dati)):
        raise SystemExit("La cartella di uscita deve essere diversa dalle copie originali.")
    principali = immagini(asia, eu, l)
    print(f"immagini: {len(principali)}")
    principali.update(testi(asia.voci, lambda v: leggi_file(asia.archivio, v),
                            eu.voci, lambda v: leggi_file(eu.archivio, v), l, aggiunte))
    zone_eu = eu.zone()
    for n, (elenco_a, arch_a) in sorted(asia.zone().items()):
        if n not in zone_eu:
            continue
        elenco_e, arch_e = zone_eu[n]
        va, ve = leggi_elenco(asia.leggi(elenco_a)), leggi_elenco(eu.leggi(elenco_e))
        pa = os.path.join(asia.dati, arch_a)
        with open(pa, "rb") as fa, open(os.path.join(eu.dati, arch_e), "rb") as fe:
            nuovi = testi(va, lambda v: leggi_file(fa, v), ve, lambda v: leggi_file(fe, v), l, aggiunte)
        if not nuovi:
            continue
        scritture, valori, grandezza = sistema(va, os.path.getsize(pa), nuovi)
        principali[elenco_a] = aggiorna_elenco(asia.leggi(elenco_a), valori)
        copia(pa, os.path.join(dest, arch_a), scritture, grandezza)
        controlla(pa, va, os.path.join(dest, arch_a), leggi_elenco(principali[elenco_a]), nuovi)
        print(f"zona {n}: {len(nuovi)} testi")
    pa = os.path.join(asia.dati, asia.nome_archivio)
    scritture, valori, grandezza = sistema(asia.voci, os.path.getsize(pa), principali)
    elenco = aggiorna_elenco(asia.elenco, valori)
    # il gioco tiene due copie uguali dell'archivio principale: sys e sys2
    for s in ("sys", "sys2"):
        if os.path.isdir(os.path.join(asia.dati, s)):
            fuori = os.path.join(dest, s, os.path.basename(pa))
            copia(pa, fuori, scritture, grandezza)
            with open(os.path.join(dest, s, f"filelist{asia.lato}.ps3.bin"), "wb") as f:
                f.write(elenco)
            controlla(pa, asia.voci, fuori, leggi_elenco(elenco), principali)
    print(f"archivio principale: {len(principali)} file cambiati")
    print("Fatto: tutti gli archivi sono stati riletti e verificati.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("asiatica", help="cartella della versione asiatica (contiene PS3_GAME)")
    p.add_argument("europea", help="cartella della versione europea (contiene PS3_GAME)")
    p.add_argument("uscita", help="cartella per gli archivi nuovi")
    p.add_argument("--lingua", choices=sorted(LINGUE), default="it", help="lingua dei testi (default: it)")
    p.add_argument("--senza-aggiunte", action="store_true", help="non aggiunge le tre battute mancanti in italiano")
    a = p.parse_args()
    crea(Gioco(a.asiatica, "c"), Gioco(a.europea, "u"), a.uscita, a.lingua, not a.senza_aggiunte)


if __name__ == "__main__":
    main()
