# Data format specification guide

The `run` command walks the selection once and reads every selected file, and every file inside compressed archives, on the customer's machine. It writes `spec.json`, `profile.json`, the PDF and a private cache; `spec.json` is the second part of the PDF. There is no file limit and no separate profile step. This guide lists the configuration file, the optional visual check and the method behind each figure.

## Commands

```
datacard.py run --source <root> [--source <root> ...] --output <report> [--config <file>] [--answers <file>]
                [--workers N] [--parse-seconds S] [--archive-seconds S] [--max-archive-bytes N] [--max-archive-ratio N]
datacard.py spec-sample --spec-dir <report> --n 60
datacard.py render --profile <report>/profile.json --answers <report>/answers.json --spec <report>/spec.json --output <report>/TGDC-Data-Card.pdf
```

`run` uses `<report>/spec-config.json` and `<report>/answers.json` when they exist; `--config` and `--answers` name other files. It writes `<report>/TGDC-Data-Card.pdf` at the end of every finished run. `render` only writes the PDF again after `answers.json` changed; it needs the `profile.json` and `spec.json` of the same run and refuses files that count different selections.

`run` prints progress to stderr every 1,000 files. If it stops, the same command resumes: finished files are kept in `spec-cache.private.sqlite` and a file is read again only when its size or modification time changed. A result that was cut short (a time limit, a size limit, a missing extraction tool, an archive that was only partly readable) is read again when the limits, the available extraction tools or the mailbox folders of the configuration changed since; results that were complete are kept. The cache holds file names, folder names and hashes, so it stays private. A run with a new `spec-config.json` reuses the cache and takes minutes. Numeric options must not be negative.

Exit codes: 0 done, 2 invalid input or configuration, 3 stopped early (run the same command again).

## spec-config.json

Every key is optional. Keys that are missing leave the matching rows out of the PDF. The agent writes the file from the customer's answers.

```json
{
  "company": "Example Works SRL",
  "sector_line": "Construction contractor (water, sewerage, irrigation)",
  "month": "October 2026",
  "scope": "full archive",
  "mailboxes": [
    {"root": "/absolute/path/inside/a/selected/root/mail-1", "label": "Mailbox 1 (owner, Gmail)"},
    {"root": "/absolute/path/inside/a/selected/root/mail-2", "label": "Mailbox 2 (co-owner, Yahoo)"}
  ],
  "project_roots": ["/absolute/path/inside/a/selected/root/projects"],
  "project_depth": 1,
  "stages": {
    "title": "project milestones",
    "items": [
      {"name": "tender documents", "patterns": ["caiet de sarcini", "licitatie"]},
      {"name": "contract", "patterns": ["contract"]}
    ],
    "thresholds": [4, 5, 6]
  },
  "bill_of_quantities_patterns": ["deviz", "lista de cantitati"],
  "drawing_patterns": ["plansa", "desen"],
  "schematic_patterns": ["schema"],
  "revision_tokens": ["pth", "dtac"],
  "limits": {"max_archive_bytes": 20000000000, "max_archive_ratio": 200}
}
```

- `company`, `sector_line`, `month` form the title block. They are shown as written.
- `scope` is `full archive` when the selection is the customer's full archive and `sample` when it is only a sample of it. It is written to `spec.json` as given and not shown in the PDF.
- `mailboxes[].root` is a folder (or one `.mbox` file) inside a selected root. Everything below it belongs to that mailbox. A root that holds no `.eml` or `.mbox` file is treated as an ordinary folder. `label` is shown in the PDF; write it in English as a short generic description (at most 60 characters, for example `Mailbox 1 (owner, Gmail)`), never with a person name, a client name, an e-mail address or a link. The run rejects longer labels, addresses and links.
- `project_roots` and `project_depth` define projects: a project is the folder `project_depth` levels below a project root (default 1).
- `stages.items` lists the customer's own stages in order. `name` is shown in the PDF: English, generic and at most 60 characters, like a mailbox label. `patterns` are keywords, in the language of the archive, that identify the stage in file and folder names. A stage counts as documented for a project when any file below the project matches one of its patterns. `thresholds` defaults to ceil(n/2), ceil(n/2)+1, ceil(n/2)+2 for n stages, none above n. `title` is `project milestones` or `lifecycle stages`.
- `bill_of_quantities_patterns`, `drawing_patterns`, `schematic_patterns` are keywords for file and folder names. Matching ignores case and diacritics and uses whole words. A keyword of five or more letters also matches the start of a longer word (for example `contract` matches `contractul`). Without `drawing_patterns` and `schematic_patterns`, a default list of common words in English, Romanian, German, French, Italian, Spanish, Polish and Dutch is used (for example `drawing`, `plan`, `plansa`, `sectiune`, `Zeichnung`, `Grundriss`, `tavola`, `plano`, `rysunek`, `tekening` and, for schematics, `schema`, `Schaltplan`). Words the customer gives replace the defaults of that kind, so a customer whose archive uses `plan` for other documents should list its own drawing words.
- `revision_tokens` are extra words, such as design-phase codes, that are removed from drawing file names before versions are compared. The built-in tokens are `rev`, `r01`, `v2`, `ver`, `version`, `ed`, `phase`, dates and copy markers.
- `limits` overrides the archive caps. The command-line options win over the file.

Never invent a value. A question the customer skips is a key left out.

## Optional visual check (calibration)

The drawing count is a heuristic: pages larger than A4 count as drawings, and an A4 or Letter page counts when it holds many vector paths and little text, or when its file or folder name matches a drawing keyword. A visual check on a small sample corrects the totals.

1. Ask the customer for explicit consent. Explain that the agent host will process about 60 low-resolution page images. If the customer declines, stop here: the estimate of individual views is left out.
2. Run `spec-sample --spec-dir <report> --n 60`. It writes `calibration.private/sample-001.png` and so on, plus `index.private.json`, which lists for each image whether it is a candidate (counted as a drawing by the rules) or not. The index holds no file names.
3. View each image. Count: candidates that are really drawing sheets, other pages that are really drawing sheets, drawings among them that are schematics or diagrams, and for every true drawing sheet the number of separate views (plans, sections, details, elevations).
4. Write the counts into `spec-config.json` and run `run` again:

```json
"calibration": {
  "sampled": {"candidates": 30, "non_candidates": 30},
  "true_drawings_among_candidates": 27,
  "drawings_among_non_candidates": 1,
  "schematics": 4,
  "views_per_sheet": [1, 2, 2, 3, 1, 2]
}
```

`views_per_sheet` lists at least one count.

The sheet total becomes (all candidate pages x share of true drawings among sampled candidates) + (all other pages x share of true drawings among sampled other pages). Breakdowns by size, location and file type are scaled by the same factor, file counts are not scaled. The views estimate is the corrected total times the mean views per sheet; the range is the 10th to 90th percentile of 1,000 bootstrap means with a fixed seed.

The images, `index.private.json` and `calibration.private/` stay on the machine and are never shared.

## Method notes

- Sizes are decimal. One unit is chosen per document from the total volume and used in every volume column, chart and note: GB (10^9 bytes) from a total of 10 GB, as in the reference, MB (10^6 bytes) from 10 MB, KB (10^3 bytes) below. A part in the summary that is smaller than 0.1 of the unit reads in the next smaller unit. GiB appears only in the headline and in "Files as held".
- Every file and every archive member is hashed with SHA-256, streamed, without a size cap. Credential and key files are identified by extension and file name only; they are counted by size and never parsed or kept. Loose files and archive members that Python reads get a SHA-256 checksum (in the private cache), and folders with a credential-like name are not entered. Inside an archive a path counts as credential-like when any folder or file name in it is credential-like (for example `home/.ssh/id_rsa`, `My Passwords/list.txt`, `api_key.txt`, `.gpg`, `.ovpn`). When an external tool unpacks the archive such a member is never written to disk or is deleted unread right after extraction, and it is counted by name and listed size without a checksum.
- Content category comes from the extension, except PDF (text layer of the first page, first three pages inside archives), files with archive signatures and no known extension, and `.json` / `.csv` files inside a mailbox folder, which are per-message metadata.
- Formats: the extension of a file is written in the specification only when it belongs to a known file format of the skill (the table behind the categories). Any other extension, a name fragment after a dot such as a surname or a project, is shown as `(other / irregular extension)`, and a file without a dot as `(no extension)`. Only the numbers of a split archive (`.001`, `.r01`, `.z01`) are kept as they are. The table holds about 3,100 formats. Since release 1.6.0 it covers the native, exchange, template and auxiliary formats of the larger CAD systems (NX, Solid Edge, CATIA, SolidWorks, Inventor, Fusion, AutoCAD, Creo, Rhino and others), BIM, structural, plant, civil, GIS and survey tools, point clouds, CAM, CNC, robot and CMM programs, additive manufacturing, CAE (simulation), electronics and electrical design, chip and FPGA design, embedded firmware, PLC, HMI and SCADA projects. An extension that several unrelated programs share, such as `dat`, `res` or `cfg`, is not given to one of them. The first pages of the card (formats and coverage) name a format by the same table, except credential and key files, which they count without a name; the coverage table shows the 100 largest formats and sums the others in one row. A file of a known format is one file of that format even when it is a ZIP container inside (a Fusion archive `f3z`, a zipped IFC model `ifczip`, as before `docx` or `3mf`): only a file without a known format is opened as an archive by its first bytes. A card of release 1.5.0 counted the members of such a container, so its totals can be a little higher than those of 1.6.0 for the same selection. A report folder of an earlier release can be finished again with 1.6.0: the cache keeps every result except those of these containers, which are read once more. A Creo version number (`bracket.prt.12`, also on layouts, diagrams and manufacturing models) and the HDF5 suffix of a Fluent case or mesh (`wing.cas.h5`) count as the format before them (`prt`, `cas`); a Fluent data file (`.dat.h5`) and other HDF5 files stay irregular, because `.dat` and `.h5` also name common record files. The PDF table shows the 35 largest formats by volume; `formats` in `spec.json` holds the same 35 rows and `all_formats` every row, so that a small format is still counted under its own name.
- Compressed archives: zip, tar, gz, tgz, bz2, xz through Python; 7z, rar, arj, cab and multi-part sets through the first of `7zz`, `7z`, `bsdtar`, `unar` (with its `lsar`) found on PATH. Nesting goes up to depth 5; an archive below that is counted as not opened ("too deep") and its parent as partly readable. An archive stops at 20 GB expanded or 200 times expansion. For the external tools the listing is read first, so an archive whose listed size breaks either limit is not unpacked at all, and a watchdog stops the tool when its temporary folder outgrows the allowance or the disk runs low. Each tool runs in its own process group, which is stopped when the run is stopped. Member paths that are absolute or contain `..` are rejected, and so are symbolic links (counted). Nothing is executed. Archives without a usable tool are counted as not unpacked, with the reason. A header-encrypted archive is counted as password protected. A member that is shorter than the archive lists (a truncated archive) is counted with the bytes found, makes the archive partly readable and is never unique or new content. Volumes of a multi-part archive whose first part is missing are counted as orphan volumes. Unpacked files live in a temporary folder inside the report folder that is removed after each archive; a run that was killed leaves one behind, and the next run removes it before it starts. Only one run can use a report folder at a time.
- New content: an archive member whose hash matches no loose file and no earlier member; nested archives whose contents are counted are not new content.
- Alternative mailbox exports: an `.mbox` file whose message identifiers overlap at least 95% with the folder's `.eml` files, extracted files identical to attachments decoded from the messages, `.txt` and `.html` files identical to decoded bodies, and an archive whose members equal the unpacked export. They are shown as "same messages". Sent and received messages are counted from the sender address against the most frequent recipient address; no address is stored in any output. A message is recognized across files by its Message-ID; a message without one is recognized by its Date, From and Subject headers together with the text of its bodies (as short hashes). Messages that appear in several `.eml` or `.mbox` files of one mailbox are counted once, and an `.mbox` file whose messages are at least 95% in earlier `.mbox` files is shown as an alternative export.
- Mailbox limits: every message of an `.mbox` file is counted. A message gets its own time budget, and a text body is read up to 1 million characters. Messages that start after the archive time limit are counted but not analyzed, and messages whose attachments were skipped or whose size was cut are marked; the mailbox row then says how many messages are not analyzed in full, and the notes of the PDF say so. A mailbox file that could not be read at all is reported in the same way. Run the pass again with a larger `--archive-seconds` to complete the figures.
- Languages: py3langid proposes a language for up to the first 10,000 characters; a common-word list or the script of the text must confirm it. Other text counts as "No language confirmed"; the report names the larger group among those files, scans without a text layer or very short or garbled text, from the counts. Spreadsheets and presentations in the old binary formats (`.xls`, `.ppt`) are not read for text and are not part of the language table.
- Dates: the own date of a document (PDF creation date, Office creation date, e-mail Date header) where known, otherwise the file modification date. Years before 1990 or after the current year are shown as "date not reliable"; a file date before 1970 or after year 9999 counts the same way.
- Sheets: each distinct file content counts once, in the order file archive, e-mail, compressed archives. Page sizes match A4, A3, A2, A1, A0 and the US sizes within 3% in either orientation.
- Hidden entries (names that start with a dot, and on Windows entries marked hidden and files marked system, such as desktop.ini, Thumbs.db and Office lock files), folders with credential-like names (a name part such as password, credential, secret, token, api key, private key, or the Romanian parola as a whole word; a business folder such as Accounts is entered normally) and symbolic links (on Windows also junctions) are not entered and not counted. Their number is stated in the notes. Files with credential-like names or extensions (including `.gpg`, `.pgp` and `.ovpn`; `.asc` is treated as a data grid) are counted and checksummed but never read as documents. The one exception is a `.key` file that starts with the zip signature `PK\x03\x04` (only these four bytes are read, and only when nothing else in the name is credential-like): it is a Keynote presentation, counted as a presentation, checksummed and not parsed. Every other `.key` file stays a credential file. The same rule applies to `.key` members that Python reads inside an archive; members that an extraction tool unpacks are never opened, so they stay credential files.
- Folders from cloud drives must be available offline before the run.
