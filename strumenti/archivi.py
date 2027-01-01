"""Archivi di Final Fantasy XIII (PS3): elenchi 'filelist' e contenitori 'white_img'.

Un elenco contiene, per ogni file, una riga di testo 'posizione:dimensione:compresso:percorso'
con i numeri in esadecimale e la posizione in settori da 2048 byte. Le righe sono divise in
blocchi compressi con zlib.
"""
import struct
import zlib
from collections import namedtuple

SETTORE = 2048
Voce = namedtuple("Voce", "codice posizione dimensione compresso percorso")


def _tabelle(b):
    info, dati, n = struct.unpack_from("<III", b, 0)
    if not 12 + 8 * n == info < dati <= len(b):
        raise SystemExit("Elenco in un formato non previsto: serve la versione PS3 di Final Fantasy XIII.")
    return info, dati, n, (dati - info) // 12


def leggi_elenco(b):
    info, dati, n, m = _tabelle(b)
    blocchi = []
    for i in range(m):
        _, c, o = struct.unpack_from("<III", b, info + 12 * i)
        blocchi.append(zlib.decompress(b[dati + o:dati + o + c]))
    voci = []
    for i in range(n):
        codice, c, p = struct.unpack_from("<IHH", b, 12 + 8 * i)
        riga = blocchi[c][p:blocchi[c].index(b"\0", p)].decode("latin1")
        pos, dim, comp, percorso = riga.split(":", 3)
        voci.append(Voce(codice, int(pos, 16) * SETTORE, int(dim, 16), int(comp, 16), percorso))
    return voci


def aggiorna_elenco(b, nuovi):
    """Riscrive l'elenco. nuovi = {percorso: (posizione, dimensione, compresso)}"""
    info, dati, n, m = _tabelle(b)
    voci = [list(struct.unpack_from("<IHH", b, 12 + 8 * i)) for i in range(n)]
    tab = [struct.unpack_from("<III", b, info + 12 * i) for i in range(m)]
    grezzi = [b[dati + o:dati + o + c] for _, c, o in tab]
    mancano, per_blocco = set(nuovi), {}
    for i, (_, c, p) in enumerate(voci):
        per_blocco.setdefault(c, []).append((p, i))
    for c in range(m):
        testo, fuori, letto, spostate = zlib.decompress(grezzi[c]), bytearray(), 0, {}
        cambiato = False
        for p, _ in sorted(per_blocco.get(c, [])):
            if p in spostate:
                continue
            fuori += testo[letto:p]
            letto = testo.index(b"\0", p)
            riga = testo[p:letto].decode("latin1")
            percorso = riga.split(":", 3)[3]
            spostate[p] = len(fuori)
            if percorso in nuovi:
                pos, dim, comp = nuovi[percorso]
                riga = f"{pos // SETTORE:x}:{dim:x}:{comp:x}:{percorso}"
                mancano.discard(percorso)
                cambiato = True
            fuori += riga.encode("latin1")
        fuori += testo[letto:]
        if cambiato:
            if len(fuori) >= 65536:
                raise SystemExit("Un blocco dell'elenco e' diventato troppo grande.")
            for p, i in per_blocco[c]:
                voci[i][2] = spostate[p]
            grezzi[c] = zlib.compress(bytes(fuori), 9)
            tab[c] = (len(fuori), len(grezzi[c]), 0)
    if mancano:
        raise SystemExit("File non presenti nell'elenco: " + ", ".join(sorted(mancano)[:5]))
    r = bytearray(b[:12])
    for v in voci:
        r += struct.pack("<IHH", *v)
    o = 0
    for c in range(m):
        r += struct.pack("<III", tab[c][0], len(grezzi[c]), o)
        o += len(grezzi[c])
    return bytes(r) + b"".join(grezzi)


def leggi_grezzo(f, v):
    f.seek(v.posizione)
    d = f.read(v.compresso)
    if len(d) != v.compresso:
        raise SystemExit(f"{v.percorso}: archivio tagliato")
    return d


def leggi_file(f, v):
    d = leggi_grezzo(f, v)
    if v.compresso != v.dimensione:
        d = zlib.decompress(d)
    if len(d) != v.dimensione:
        raise SystemExit(f"{v.percorso}: dimensione inattesa")
    return d


def _pieno(n):
    return (n + SETTORE - 1) // SETTORE * SETTORE


def sistema(voci, grandezza, file_nuovi):
    """Decide dove scrivere i file nuovi: al posto del vecchio se ci stanno, altrimenti in coda.

    Ritorna (scritture, valori per l'elenco, nuova grandezza dell'archivio).
    """
    per_nome = {v.percorso: v for v in voci}
    scritture, valori, fine = [], {}, _pieno(grandezza)
    for percorso, d in file_nuovi.items():
        v = per_nome[percorso]
        c = zlib.compress(d, 9) if v.dimensione != v.compresso else d
        if len(c) >= len(d):
            c = d
        posto = _pieno(v.compresso)
        if _pieno(len(c)) <= posto:
            pos = v.posizione
            scritture.append((pos, c.ljust(posto, b"\0")))
        else:
            pos, fine = fine, fine + _pieno(len(c))
            scritture.append((pos, c.ljust(_pieno(len(c)), b"\0")))
        valori[percorso] = (pos, len(d), len(c))
    return scritture, valori, fine if any(p >= grandezza for p, _ in scritture) else grandezza
