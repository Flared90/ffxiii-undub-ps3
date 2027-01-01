"""Testi ZTR di Final Fantasy XIII: lettura e scrittura (compressione a dizionario)."""
import collections
import struct


def _dizionario(b, p):
    n = struct.unpack_from(">I", b, p)[0]
    p += 4
    d = {b[p + i]: (b[p + i + 1], b[p + i + 2]) for i in range(0, n, 3)}
    memo = {}

    def espandi(c):
        if c not in memo:
            memo[c] = espandi(d[c][0]) + espandi(d[c][1]) if c in d else bytes([c])
        return memo[c]
    return p + n, espandi


def leggi(b):
    """(identificativi, righe) di un file .ztr"""
    n, dim_id, nb = struct.unpack_from(">III", b, 8)
    inizi = struct.unpack_from(f">{nb}I", b, 20)
    p = 20 + 4 * nb
    dove = [struct.unpack_from(">BBH", b, p + 4 * i) for i in range(n)]
    p += 4 * n
    ident = b""
    while len(ident) < dim_id:
        q, espandi = _dizionario(b, p)
        parte, serve = b"", min(4096, dim_id - len(ident))
        while len(parte) < serve:
            parte += espandi(b[q])
            q += 1
        ident += parte
        p = q
    blocchi = []
    for i in range(nb):
        s = p + inizi[i]
        e = p + inizi[i + 1] if i + 1 < nb else len(b)
        blocchi.append((*_dizionario(b, s), e) if s < len(b) else None)
    righe = []
    for c, salta, simbolo in dove:
        q, espandi, e = blocchi[c]
        q += simbolo
        t = espandi(b[q])[salta:]
        q += 1
        while b"\0\0" not in t:
            if q >= e:
                if c + 1 >= len(blocchi) or not blocchi[c + 1]:
                    break
                c += 1
                q, espandi, e = blocchi[c]
            t += espandi(b[q])
            q += 1
        righe.append(t.split(b"\0\0")[0])
    return [x.decode("latin1") for x in ident[:dim_id].split(b"\0")[:n]], righe


def _comprimi(dati):
    s, usati = list(dati), set(dati)
    liberi, voci = [c for c in range(1, 256) if c not in usati], []
    esp = {c: bytes([c]) for c in range(256)}
    while liberi:
        conta, ultimo = collections.Counter(), {}
        for i in range(len(s) - 1):
            p = (s[i], s[i + 1])
            if ultimo.get(p) == i - 1 and p[0] == p[1]:
                ultimo[p] = -9
                continue
            conta[p] += 1
            ultimo[p] = i
        if not conta:
            break
        p, n = max(conta.items(), key=lambda x: (x[1], -x[0][0], -x[0][1]))
        if n - 3 < 1:
            break
        k = liberi.pop(0)
        voci.append((k,) + p)
        esp[k] = esp[p[0]] + esp[p[1]]
        o, i = [], 0
        while i < len(s):
            if i + 1 < len(s) and (s[i], s[i + 1]) == p:
                o.append(k)
                i += 2
            else:
                o.append(s[i])
                i += 1
        s = o
    return struct.pack(">I", 3 * len(voci)) + b"".join(map(bytes, sorted(voci))), bytes(s), esp


def crea(intestazione, ident, righe):
    """Solo per testi brevi: fino a 4096 byte di testo."""
    idb = b"".join(i.encode("latin1") + b"\0" for i in ident)
    testo, inizi = b"", []
    for r in righe:
        inizi.append(len(testo))
        testo += r + b"\0\0"
    if len(idb) > 4096 or len(testo) > 4096:
        raise ValueError("testo troppo lungo per questo strumento")
    dz_id, sim_id, _ = _comprimi(idb)
    dz, sim, esp = _comprimi(testo)
    pos, dove, j = 0, [], 0
    for k, c in enumerate(sim):
        while j < len(inizi) and inizi[j] < pos + len(esp[c]):
            dove.append((0, inizi[j] - pos, k))
            j += 1
        pos += len(esp[c])
    blocco = dz + sim
    return (intestazione + struct.pack(">III", len(ident), len(idb), 2) + struct.pack(">II", 0, len(blocco))
            + b"".join(struct.pack(">BBH", *x) for x in dove) + dz_id + sim_id + blocco)
