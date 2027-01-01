# Final Fantasy XIII – Undub giapponese (PS3)

**Italiano** · [English](README.en.md)

Un programma che crea una versione PS3 di *Final Fantasy XIII* con **voci e labiale giapponesi** e
**testi in italiano** (o in francese, tedesco, spagnolo).

> ## ⚠️ Servono le tue copie originali
> Devi possedere **entrambe le versioni originali** del gioco per PS3:
>
> - la versione **asiatica** (BCAS25005), con voci giapponesi e testi inglesi: è la base;
> - la versione **europea**, da cui si prendono testi e immagini in italiano.
>
> I file vanno estratti dalle **tue** copie. Qui **non c'è nessun file del gioco**: né testi, né
> audio, né eseguibili, né chiavi. Per favore non chiederli.

## Come funziona

Di solito un undub parte dalla versione europea e ne sostituisce le voci. Qui si fa **il contrario**:
la versione asiatica ha già voci, labiale e filmati giapponesi a posto, quindi basta cambiare i testi.

Il programma prende dalla versione europea:

- i **testi**: dialoghi, menu e sottotitoli delle scene;
- le **immagini con scritte**: per esempio i tutorial e alcuni effetti dei menu.

Li mette **al posto di quelli inglesi**, quindi il gioco li mostra quando la lingua è l'inglese. In
italiano aggiunge anche tre battute di Maqui e Yuj che in giapponese si sentono, ma che nei testi italiani sono vuote.

## Cosa serve

- Python 3.8 o più recente, senza altre librerie;
- le due versioni estratte in cartelle, ognuna con dentro `PS3_GAME`;
- spazio libero per una copia degli archivi asiatici che cambiano (diversi GB).

Non serve modificare `EBOOT.BIN`: si usa quello originale asiatico.

## Come si usa

**1. Crea gli archivi nuovi:**

```
python strumenti\undub_ffxiii.py ASIATICA EUROPEA RISULTATO
```

`ASIATICA` ed `EUROPEA` sono le cartelle dei due giochi, `RISULTATO` una cartella nuova. Il programma
non modifica gli originali e alla fine rilegge tutto per controllarlo.

Per un'altra lingua aggiungi `--lingua`:

| Codice | Lingua |
|---|---|
| `it` | italiano (predefinita) |
| `fr` | francese |
| `gr` | tedesco |
| `sp` | spagnolo |

**2. Unisci i file.** Fai una copia della versione asiatica e copiaci sopra la cartella `PS3_GAME` che
trovi in `RISULTATO`, sostituendo i file. Contiene solo gli archivi cambiati.

**3. Ricrea il gioco** nel formato che usi di solito. Se vuoi riconoscerlo nella lista, puoi
aggiungere `[UNDUB]` al titolo in `PARAM.SFO`.

**4. Imposta l'inglese** come lingua: è lì che si trovano i testi italiani.

## I programmi

| File | A cosa serve |
|---|---|
| `undub_ffxiii.py` | È quello da avviare: sceglie i file da cambiare e crea gli archivi |
| `archivi.py` | Legge e riscrive gli archivi `white_img` e i loro elenchi `filelist` |
| `ztr.py` | Legge e riscrive i testi `.ztr` |

Nell'archivio principale ci sono più di 15.000 file. Un testo italiano che occupa più spazio di quello
inglese viene messo in fondo all'archivio, e l'elenco viene aggiornato con la nuova posizione: così
nessun altro file si sposta.

## Da sapere

- Il gioco creato con questo metodo è stato provato in italiano sull'emulatore PS3. Le altre lingue
  non sono state provate.
- Gli archivi prodotti dal programma sono stati confrontati con quelli di quella versione: sono identici.
  Da allora la scelta di testi e immagini è stata riscritta più ordinata, quindi se noti qualcosa di
  strano segnalalo.
- Le prove automatiche usano un gioco finto: `python -m unittest discover test`

## Note legali

Progetto amatoriale e gratuito, non affiliato né approvato da Square Enix. *Final Fantasy* e tutti i
contenuti del gioco appartengono ai rispettivi proprietari.
