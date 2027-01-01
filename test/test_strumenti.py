"""Prove con un gioco finto: nessun dato di Final Fantasy. Avvio: python -m unittest discover test"""
import contextlib
import io
import os
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "strumenti"))
import ztr
from archivi import SETTORE, leggi_elenco, leggi_file
from undub_ffxiii import Gioco, crea


def archivio(file):
    """(elenco, contenitore) da {percorso: dati}"""
    img, righe, voci = b"", b"", b""
    for i, (p, d) in enumerate(file.items()):
        c = zlib.compress(d, 9)
        c = c if len(c) < len(d) else d
        voci += struct.pack("<IHH", i, 0, len(righe))
        righe += f"{len(img) // SETTORE:x}:{len(d):x}:{len(c):x}:{p}".encode() + b"\0"
        img += c.ljust((len(c) + SETTORE - 1) // SETTORE * SETTORE, b"\0")
    z, info = zlib.compress(righe, 9), 12 + len(voci)
    return struct.pack("<III", info, info + 12, len(file)) + voci + struct.pack("<III", len(righe), len(z), 0) + z, img


def gioco(cartella, lato, principali, zona):
    d = os.path.join(cartella, "PS3_GAME", "USRDIR", "white_data")
    ez, iz = archivio(zona)
    e, i = archivio({**principali, f"zone/filelist_z001{lato}.ps3.bin": ez})
    for s in ("sys", "sys2"):
        os.makedirs(os.path.join(d, s))
        for n, x in ((f"filelist{lato}.ps3.bin", e), (f"white_img{lato}.ps3.bin", i)):
            with open(os.path.join(d, s, n), "wb") as f:
                f.write(x)
    os.makedirs(os.path.join(d, "zone"))
    with open(os.path.join(d, "zone", f"white_z001{lato}_img.ps3.bin"), "wb") as f:
        f.write(iz)
    return cartella


class Undub(unittest.TestCase):
    def test_gioco_intero(self):
        lungo = os.urandom(9000)
        with tempfile.TemporaryDirectory() as t:
            a = gioco(os.path.join(t, "a"), "c",
                      {"sound/voce.scd": b"voce giapponese", "txtres/menu/txtres_us.ztr": b"english",
                       "gui/logo_us.ps3.imgb": b"logo en", "gui/logo_us.ps3.xgr": b"xx logo_us\0 1"},
                      {"txtres/ev/txtres_us.ztr": b"hello", "chr/a.bin": b"uguale" * 50})
            e = gioco(os.path.join(t, "e"), "u",
                      {"sound/voce.scd": b"english voice", "txtres/menu/txtres_it.ztr": lungo,
                       "gui/logo_it.ps3.imgb": b"logo it", "gui/logo_it.ps3.xgr": b"xx logo_it\0 2"},
                      {"txtres/ev/txtres_it.ztr": b"ciao"})
            u = os.path.join(t, "u")
            with contextlib.redirect_stdout(io.StringIO()):
                crea(Gioco(a, "c"), Gioco(e, "u"), u, "it")
            g = Gioco(u, "c")
            self.assertEqual(g.leggi("sound/voce.scd"), b"voce giapponese")
            self.assertEqual(g.leggi("txtres/menu/txtres_us.ztr"), lungo)
            self.assertEqual(g.leggi("gui/logo_us.ps3.imgb"), b"logo it")
            self.assertEqual(g.leggi("gui/logo_us.ps3.xgr"), b"xx logo_us\0 2")
            voci = {v.percorso: v for v in leggi_elenco(g.leggi("zone/filelist_z001c.ps3.bin"))}
            with open(os.path.join(g.dati, "zone", "white_z001c_img.ps3.bin"), "rb") as f:
                self.assertEqual(leggi_file(f, voci["txtres/ev/txtres_us.ztr"]), b"ciao")
                self.assertEqual(leggi_file(f, voci["chr/a.bin"]), b"uguale" * 50)
            g.archivio.close()

    def test_testi_andata_e_ritorno(self):
        ident = ["$uno", "$due", "$tre"]
        righe = [b"Prova prova prova\0\1Snow", b"", b"Un'altra prova"]
        self.assertEqual(ztr.leggi(ztr.crea(b"\0" * 8, ident, righe)), (ident, righe))


if __name__ == "__main__":
    unittest.main()
