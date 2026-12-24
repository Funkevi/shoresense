# ShoreSense

Compare beach surveys with satellite images and measured water levels to see which shoreline readings need a closer look.

![Version](https://img.shields.io/badge/version-0.1.1-FF973D) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-1458C8) ![Python](https://img.shields.io/badge/python-3.11.9-1458C8) ![Data](https://img.shields.io/badge/data-real%20field%20surveys-09254A) ![Works offline](https://img.shields.io/badge/works-offline-09254A)

![ShoreSense showing survey line 1337 at Duck, North Carolina, beside the water level and beach profile](docs/images/overview.png)

> [!NOTE]
> This is a research preview for research use only. The repository holds the source code, tests and documentation. There is no app download yet. It does not measure erosion or set safe building distances.

[Demo](#demo) · [Features](#features) · [Screenshots](#screenshots) · [Results](#results) · [Proof](#proof) · [Architecture](#architecture) · [Get started](#get-started) · [Limits](#limits) · [Credits](#credits)

## Demo

![Animated preview of ShoreSense running on three datasets, at double speed](demo/preview.gif)

**[Download the full video](https://github.com/Funkevi/shoresense/raw/main/demo/shoresense-demo.mp4)** (mp4, 3:47, 10 MB, no sound) or see [all 18 screenshots](demo/README.md).

All runs are at Duck, North Carolina. Each compares the waterline in Sentinel-2 images with the beach survey:

| Dates | Data | Crossings compared | Typical gap |
|---|---|---:|---:|
| 12 March 2024, 23 July 2024, 29 August 2025 | The app's own dates | 25 of 30 | 6.8 m |
| 17 May, 7 October, 18 November 2022 | New dates | 29 of 30 | 4.2 m |
| 5 November 2025, 4 May 2026, 19 May 2026 | New dates | 14 of 18 | 5.5 m |

The typical gap is the median distance between the image and the survey. In every comparison the image put the water too far inland.

The app is built for one fixed sample. The other dates ran in separate copies with the sample settings changed and the calculations left as they are.

## Features

- **Three kinds of evidence together.** A satellite image, a tide gauge and a measured beach profile, side by side.
- **Pick a survey line.** See where it sits on the beach, when it was surveyed and where it crosses the water level.
- **Three dates compared.** For each line, see how far the satellite shoreline is from the surveyed one.
- **Clear exclusions.** Pairs taken too far apart in time or place are left out, and the reason is shown.
- **Reviews with history.** Record a decision with a reason. Undo keeps the original entry.
- **Everything traceable.** Each run saves its source files' checksums, exclusions and credits.

## Screenshots

| Dark theme | Full page |
|---|---|
| ![Survey line minus 91 selected in the dark theme](docs/images/analysis.png) | ![The whole ShoreSense page following the system theme](docs/images/system.png) |
| Line −91 was surveyed later in the day, so its dashed time marker moves. | The three-date table, warnings, exports and data credits. |

More: [small screen](docs/images/narrow.png)

## Results

Duck, North Carolina. The satellite shoreline was compared with the surveyed beach on three dates:

| Date | Pairs compared | Average difference | Typical size (median) |
|---|---:|---:|---:|
| 12 March 2024 | 10 | −5.83 m | 5.57 m |
| 23 July 2024 | 10 | −7.78 m | 8.36 m |
| 29 August 2025 | 5 | −7.52 m | 7.37 m |
| **All dates** | **25** | **−6.95 m** | **6.80 m** |

A minus sign means the satellite shoreline was closer to land than the surveyed one. That was true for all 25 pairs, so this is a steady bias and not random scatter. ShoreSense reports it and does not hide it with a correction. Five more August pairs were left out because they were taken more than four hours apart.

**Was the tide gauge timing to blame?** Allowing for it moved the average only from −6.95 m to −7.05 m, so timing alone does not explain the difference. [Bias investigation](docs/VALIDATION.md)

## Proof

These checks run on the real surveys, gauge readings and images, not on made-up data.

| Claim | Evidence | Last run |
|---|---|---|
| The input files are unchanged | Source checksums match the recorded ones, and the saved CSV matches the run | 25 Dec 2026 |
| The three-date table is right | A separate calculation from the source surveys rechecked all 30 rows | 25 Dec 2026 |
| The bias finding holds | All 25 comparisons, their wave readings and their direction were rechecked | 25 Dec 2026 |
| Missing data stays missing | Survey line 517 has no crossing at the reference height, so its result stays empty | 25 Dec 2026 |
| Reviews are safe | 30 records tested: a blank reason is refused, undo keeps history, and the measurements do not change | 25 Dec 2026 |
| Text is readable | Buttons have 6.44:1 contrast in light and 7.83:1 in dark. The WCAG AA minimum is 4.5:1 | 25 Dec 2026 |
| The installed app is the tested app | Packaged and installed program files match the source, and the package passes its integrity check | 25 Dec 2026 |
| Setup is safe | Installing, refusing to overwrite, removing and rolling back all kept the user's reviews and runs | 25 Dec 2026 |

**Overall status:** 25 of 40 acceptance checks are verified, 4 are pending and 11 are blocked by missing outside evidence. See the [full checklist](docs/acceptance.md), the [validation record](docs/VALIDATION.md) and the [build checksums](docs/RELEASE.md).

## Architecture

```mermaid
flowchart TB
  A["US Army Corps<br/>beach surveys"]
  A2["NOAA<br/>water levels"]
  A3["Sentinel-2<br/>satellite images"]
  B["fetch.ps1, pair.py<br/>download and SHA-256 check"]
  C["coast.py<br/>where each profile meets the water"]
  D["series.py<br/>three-date comparison"]
  E[("profiles.csv<br/>shoreline_observations.csv<br/>transects.gpkg<br/>credits.txt")]
  F["page.py<br/>offline page"]
  G["Desktop window<br/>Qt WebEngine"]
  H["Browser file"]
  I[("reviews database<br/>decision history")]
  K["bias.py, waves.py<br/>bias investigation"]
  A --> B
  A2 --> B
  A3 --> B
  B -->|verified files| C
  C --> D
  D -->|published only when complete| E
  E -->|hashes checked on open| F
  F --> G
  E --> H
  G <-->|review.py| I
  E -.->|research only| K
  classDef blue fill:#1458C8,stroke:#09254A,color:#FFFFFF
  classDef navy fill:#09254A,stroke:#1458C8,color:#FFFFFF
  classDef orange fill:#FF973D,stroke:#BA4800,color:#071A33
  classDef plain fill:#FFFFFF,stroke:#1458C8,color:#09254A,stroke-dasharray:4 3
  class A,A2,A3,B,C,D blue
  class E,I navy
  class F,G,H orange
  class K plain
```

Blue is input and processing, navy is saved data, and orange is what you open. Dashed boxes are research that stays out of the app.

| Part | File | What it does |
|---|---|---|
| Download | [fetch.ps1](scripts/fetch.ps1), [pair.py](src/pair.py) | Gets the surveys, gauge readings and images for each date |
| Profiles | [coast.py](src/coast.py) | Finds where each surveyed profile crosses the reference and water heights |
| Three-date comparison | [series.py](src/series.py) | Compares satellite and survey positions and applies the time and distance limits |
| Bias study | [bias.py](src/bias.py), [waves.py](src/waves.py) | Tests whether gauge timing explains the difference |
| Reviews | [review.py](src/review.py) | Keeps every decision and undo in a local database |
| Desktop app | [desktop.py](src/desktop.py), [page.py](src/page.py) | Checks the run, then shows it in the current interface |
| Interface | [index.html](web/index.html) | Image overlay, water level chart, profile chart and tables |
| Windows app | [Atlas.cs](packaging/windows/Atlas.cs), [Setup.cs](packaging/windows/Setup.cs) | Launcher and installer |

**Design choices**

- There is no server. A saved run opens as an offline page.
- A run is written to a temporary folder and renamed only after its outputs are checked.
- Corrections stay switched off until an independent reference exists to justify them.

The [architecture document](docs/ARCHITECTURE.md) has more detail.

**Built with** Python 3.11.9, NumPy 1.26.4, Rasterio 1.4.3, netCDF4 1.7.2, pyproj 3.7.1, pyogrio 0.10.0, PySide6 6.8.3, SQLite, plain HTML, CSS and JavaScript, and a small C# launcher. [Exact versions](requirements.lock)

## Get started

You need Windows x64, Git, PowerShell 7, a D: drive and at least 3 GiB of free space. The scripts only run from the exact folder below. Internet access is needed for setup and download.

```powershell
git clone -c core.autocrlf=false https://github.com/Funkevi/shoresense.git "D:\Chatgpt projects\CoastVision-AI"
Set-Location "D:\Chatgpt projects\CoastVision-AI"
. .\scripts\bootstrap.ps1
.\scripts\runtime.ps1                                         # private Python, nothing installed system-wide
$py = Confirm-CoastPath '.local/envs/python/python.exe'
& $py -B -m pip --isolated install --no-compile --only-binary=:all: --target (Confirm-CoastPath '.local/envs/python/Lib/site-packages') -r requirements.lock
.\scripts\fetch.ps1                                           # July 2024 survey, gauge and image
& $py -B src/pair.py 20240312 20240723 20250829               # all three dates
& $py -B src/coast.py                                         # save a run and print its ID
& $py -B src/desktop.py RUN_ID                                # open the app with that ID
```

| To do this | Run |
|---|---|
| Check a run | `& $py -B tests/check.py RUN_ID` |
| Recheck the three-date table | `& $py -B tests/series_check.py` |
| Open a run without the app | Open `index.html` in its folder. The run shown here is `runs/4743822030c3/index.html` |

Saved runs are not part of this repository, so you will make your own. Setup on a second computer has not been tested yet. The [user guide](docs/HOW_TO_USE.md) has the full walkthrough.

## Five-minute walkthrough

1. Choose **Line 1337** under **FRF profile**. **Hide overlay** shows the beach without lines.
2. In **Water level**, compare the solid satellite marker with the dashed survey marker.
3. In **Field profile**, read where the beach crosses zero (104.47 m) and the water level (102.71 m).
4. Change to **Line −91** and see how the survey time moves.
5. Read **Image crossings** for the three-date comparison.
6. Press **Ctrl+R** to review an observation, or choose **Profiles CSV** to save all 33 lines.

## Project layout

```text
demo/        video and screenshots from runs on three datasets
docs/        guide, architecture, validation, checklist, credits, screenshots
packaging/   Windows launcher and installer source
scripts/     setup and download commands
src/         comparison, bias study, reviews and desktop window
tests/       automated checks
web/         interface shared by the desktop app and browser
```

Folder and program names keep the project's original name, CoastVision-AI.

## Limits

- It covers one beach and three dates. That is too few for a trend or a forecast.
- The satellite image has 10 m pixels, so differences of a few metres are near its limit.
- Waves and foam can move the shoreline seen from space. No correction has been proven yet.
- It cannot tell you about erosion, property risk or safe building distances.

## Troubleshooting

| What you see | What to try |
|---|---|
| The viewer does not open | Close any other ShoreSense window and check that the run folder exists. |
| No second CSV copy | The app keeps the first copy. Open it in the `runs` folder. |
| Invalid workspace | Move the project to the exact folder shown in [Get started](#get-started). |

## Documentation

[User guide](docs/HOW_TO_USE.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Three-date comparison](docs/COMPARISON.md) · [Checklist](docs/acceptance.md) · [Data card](docs/DATA.md) · [Model status](docs/MODEL.md) · [Decisions](docs/decisions.md) · [Release notes](docs/RELEASE.md) · [Origins](ORIGIN.md)

## Credits

- Beach surveys: U.S. Army Corps of Engineers Field Research Facility, Duck, North Carolina, and its contributors. Commercial use needs their written permission.
- Water levels: NOAA National Ocean Service, station 8651370.
- Contains modified Copernicus Sentinel data 2022, 2024, 2025 and 2026.

The [full credits](docs/CREDITS.md) name every survey contributor and quote the provider's terms.

No licence has been chosen for the source code yet, so please ask before reusing it. Libraries keep their own licences. See [origins](ORIGIN.md).
