# Final Fantasy XIII – Japanese undub (PS3)

[Italiano](README.md) · **English**

A program that creates a PS3 version of *Final Fantasy XIII* with **Japanese voices and lip sync** and
**Italian text** (or French, German, Spanish).

> ## ⚠️ You need your own original copies
> You must own **both original versions** of the game for PS3:
>
> - the **Asian** version (BCAS25005), with Japanese voices and English text: this is the base;
> - the **European** version, which provides the Italian text and images.
>
> The files must be extracted from **your own** copies. There are **no game files** here: no text,
> audio, executables or keys. Please do not ask for them.

## How it works

An undub usually starts from the European version and replaces its voices. This one does **the
opposite**: the Asian version already has the Japanese voices, lip sync and movies in place, so only the
text has to change.

From the European version the program takes:

- the **text**: dialogue, menus and scene subtitles;
- the **images with writing**: for example the tutorials and some menu effects.

It puts them **in place of the English ones**, so the game shows them when the language is English. In
Italian it also adds three lines by Maqui and Yuj that can be heard in Japanese but are empty in the
Italian text.

## Requirements

- Python 3.8 or later, with no other libraries;
- the two versions extracted to folders, each containing `PS3_GAME`;
- free space for a copy of the Asian archives that change (several GB).

There is no need to modify `EBOOT.BIN`: the original Asian one is used.

## How to use it

**1. Create the new archives:**

```
python strumenti\undub_ffxiii.py ASIAN EUROPEAN RESULT
```

`ASIAN` and `EUROPEAN` are the folders of the two games, `RESULT` is a new folder. The program does not
modify the originals, and at the end it reads everything again to check it.

For another language add `--lingua`:

| Code | Language |
|---|---|
| `it` | Italian (default) |
| `fr` | French |
| `gr` | German |
| `sp` | Spanish |

**2. Merge the files.** Make a copy of the Asian version and copy the `PS3_GAME` folder found in `RESULT`
over it, replacing the files. It contains only the archives that changed.

**3. Rebuild the game** in the format you normally use. To recognise it in the list, you can add
`[UNDUB]` to the title in `PARAM.SFO`.

**4. Set the language to English:** that is where the new text is.

## The programs

| File | What it is for |
|---|---|
| `undub_ffxiii.py` | The one to run: it chooses the files to change and creates the archives |
| `archivi.py` | Reads and rewrites the `white_img` archives and their `filelist` lists |
| `ztr.py` | Reads and rewrites the `.ztr` text files |

The messages are in Italian. The main archive holds more than 15,000 files. When a translated text takes
more space than the English one, it goes to the end of the archive and the list is updated with the new
position, so no other file moves.

## Good to know

- The game made with this method has been tested in Italian on a PS3 emulator. The other languages have
  not been tested.
- The archives produced by the program were compared with the ones from that version: they are identical.
  The code that chooses text and images has been tidied up since then, so if you notice something odd,
  please report it.
- The automatic tests use a fake game: `python -m unittest discover test`

## Legal notes

Free, non-profit fan project, not affiliated with or endorsed by Square Enix. *Final Fantasy* and all
game content belong to their respective owners.
