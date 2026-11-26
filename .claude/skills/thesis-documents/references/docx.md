# Word documents

For deliverables the supervisor opens in Word. The general `docx` skill covers
the library; this file covers what this project has already learned the hard way.

## Build it with a script, then look at it

Write a Node script using `docx` (npm, preinstalled), run it, then **render the
result and read every page**. A `.docx` that has never been opened is not
finished — tables, bullets and heading spacing all render differently from how
they look in the source.

```bash
node mkdoc.js out.docx
```

## Rendering on this machine

LibreOffice is **not** installed and the skill's `soffice.py` helper fails here
(it uses `AF_UNIX`, which Windows lacks). `pdftoppm` is absent too. What works:

```powershell
# Word via COM: statistics only. This part works and returns in seconds.
$w = New-Object -ComObject Word.Application; $w.Visible = $false
$d = $w.Documents.Open($src, $false, $true)
$d.ComputeStatistics(2)          # pages;  0 = words;  $d.Tables.Count
$d.Close(0); $w.Quit()
```

**Do not ask Word to export the PDF.** Both `ExportAsFixedFormat($out, 17)` and
`SaveAs2($out, 17)` hang indefinitely here — tried twice, two different code
paths, same result, with `DisplayAlerts = 0` set. The statistics come back first,
so a single script appears to work and then never returns.

The hang is worse than a failure, because the stranded `WINWORD.EXE` keeps a lock
on the source file, so the **next rebuild fails with `EBUSY`** and the document
cannot be replaced. Stopping the background task does not release it.

**`$w.Quit()` does not end the process either**, even on a run that never touches
the PDF export. Every COM session here leaves a `WINWORD.EXE` behind, so end it
explicitly after each one:

```powershell
Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force
```

The sandbox may refuse that, on the grounds that it could discard the user's own
unsaved work. Before asking them to close Word, check whether the process is
actually Claude's: an instance created by `New-Object -ComObject` has an **empty
`MainWindowTitle`** and a `StartTime` matching the call.

```powershell
Get-Process WINWORD | Select-Object Id, StartTime, MainWindowTitle | Format-List
```

If it is headless and its start time is yours, say so and ask to end it — the
user may not have Word open at all, in which case the whole concern is moot. This
project's user does not use Word interactively.

What to do instead, in order:

1. Get the page, word and table counts from the statistics call above. Then
   `$d.Close(0)` and stop.
2. Verify the structure from the XML — heading order, column widths summing to
   the content width (9360 for Letter with 1-inch margins), no `w:val="solid"`
   shading, no literal `•`, no unparsed `**` markers. See `verification.md`.
3. `pandoc -t plain file.docx` and read it, and `pandoc -s -o preview.html` then
   dump each table cell with its character count to catch a cell that will wrap
   to an unreasonable height. (Note: `--embed-resources` does not exist in the
   pandoc 2.12 installed here; it is `--self-contained`.)
4. Send the file to the user with `SendUserFile` and name what you could not
   check. Row heights and heading spacing are not verifiable here, and saying so
   is better than implying the pages were read. The page count *is* trustworthy —
   it comes from Word's own layout engine, not from a guess.

The browser pane cannot stand in for this: it renders a local `file://` document
as a static snapshot, and the page tools refuse to act on that tab.

```bash
# then render the PDF to images with PyMuPDF in the project venv
C:/Users/kinet/xiangqi-venv/Scripts/python.exe -c "
import pymupdf
d = pymupdf.open('out.pdf')
for i, p in enumerate(d, 1): p.get_pixmap(dpi=100).save(f'pg-{i:02d}.png')"
```

Then read the images. This also gives a true page count, which no amount of
inspecting the `.docx` will.

## Strip folder entries from the archive

Word has refused a `.docx` containing ZIP folder entries when the file is opened
through a cloud co-editing service — **and this project lives in OneDrive**. The
`zip -d out.docx '*/'` line in the general skill fails silently on this machine.
Use Python and verify afterwards:

```python
import zipfile, shutil
zin = zipfile.ZipFile(src)
names = [n for n in zin.namelist() if not n.endswith('/')]
with zipfile.ZipFile(src + '.tmp', 'w', zipfile.ZIP_DEFLATED) as zout:
    for n in names:
        zout.writestr(zin.getinfo(n), zin.read(n))
zin.close(); shutil.move(src + '.tmp', src)
```

Then reopen it in Word to confirm it still loads and paginates the same.

## Library footguns

- **Page size defaults to A4.** For US Letter:
  `page: { size: { width: 12240, height: 15840 } }` (DXA, 1440 = 1 inch).
- **Tables need dual widths.** `columnWidths` on the table *and* `width` on every
  cell, both `WidthType.DXA`. Percentages break in Google Docs. The column widths
  must sum to the content width — Letter with 1-inch margins gives **9360**.
- **Shading:** `ShadingType.CLEAR`, never `SOLID`, which renders black.
- **Lists:** a `numbering` config with `LevelFormat.BULLET`. Never a literal `•`.
- **Headings:** set `font`, `before`, `after` and `keepNext` on **every** level in
  `styles.default`. The built-in styles set none of them.
- **No `\n`.** Separate `Paragraph` objects.
- **`PageBreak` goes inside a `Paragraph`.**

## Layout for this project

Settings are in [`typography.md`](typography.md). Beyond those:

- **Run-in bold labels** suit assessment documents: a bold lead-in
  (`Cost:`, `What it would answer:`, `Limitation:`) then the sentence. It lets a
  supervisor skim for the limitation without reading the whole entry.
- **Page breaks before major parts.** They cost a part-empty page, which is
  normal in a report and worth the navigability.
- **A summary table near the front** — what exists, what each item costs — so the
  reader can decide how much to read.
- **Close with the questions** only the reader can answer.

## Writing for a supervisor

The audience is a professor who reads English as a second language and knows the
field better than the document does.

- **Keep every technical term** and explain each once, in the sentence itself.
- **Prefer short sentences to simple words.** The vocabulary can be precise; the
  syntax should not be tangled.
- **Front-load the answer.** Each section's first sentence says what the section
  concludes.
- **Say what is not possible, and why**, with the number: "their Populationer ran
  on 90 V100 GPUs, 78 of them generating self-play — one epoch of that exceeds
  this project's entire compute budget."
- **End with questions, not a summary.** A supervisor reading a status document
  wants to know what is being asked of them.
