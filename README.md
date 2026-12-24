# ShoreSense

Compare beach survey profiles with a satellite image and measured water levels to see which observations need closer review.

At Duck, North Carolina, on 23 July 2024, survey line 1337 crossed the reference elevation at 104.47 m offshore. The same profile crossed the gauge elevation at 102.71 m. Those are two points on one beach profile, so the difference alone tells us nothing about erosion.

![Light theme. Line 1337 is highlighted beside the water levels and measured beach shape.](docs/images/overview.png)

**Windows x64 research preview 0.1.1** · [How to use](docs/HOW_TO_USE.md) · [Five-minute walkthrough](#five-minute-walkthrough) · [Troubleshooting](#troubleshooting) · [Validation](docs/VALIDATION.md)

## Open the preview

There is no public download. This repository holds the source code and documentation. The app packages and source data are not included. On the prepared Windows workstation open **installed → CoastVisionAI.exe** in the CoastVision-AI folder. To open the saved web view offline, use `runs/4743822030c3/index.html`. The saved web view keeps the page it was made with, so its colours are older than those of the desktop app. The data is the same.

The installed viewer uses the existing study files. The installer checks and unpacks a matching ZIP. The ZIP contains the viewer and its runtime, and still requires the original project data. Neither package is approved for redistribution. [Installation and recovery](docs/HOW_TO_USE.md#shoresense-windows-preview-011) explain the stable filenames.

## Five-minute walkthrough

1. **Open Duck.** The saved study combines a [USACE survey, NOAA readings and Sentinel image](docs/DATA.md). A profile is a line of measured heights from land toward the sea. Ten candidate lines appear in the first panel.
2. **Select a profile.** Choose **Line 1337** under **FRF profile**. Use **Hide overlay** and **Show overlay** to compare the orange track with the beach.
3. **Check the time.** In **Water level**, compare the solid satellite marker with the dashed survey marker. Expand **Water levels table** for the measurements in metres. NAVD88 is the common reference elevation. UTC is the time standard used throughout.
4. **Compare elevations.** In **Field profile**, read the two distances for line 1337. Change to **Line -91**. The dashed marker moves because that line was surveyed later. The image and gauge times stay fixed.
5. **Find the results.** Choose **Profiles CSV** for a spreadsheet-readable copy of all 33 lines. The original stays in `runs/4743822030c3/profiles.csv`. Desktop copies go to `runs/4743822030c3-profiles.csv`. **Run manifest** lists the source and output checksums.

In **Theme**, choose **Light**, **Dark** or **System**. System follows the operating system. Desktop remembers your selection. A browser that blocks local storage applies it to the current window only.

![Dark theme. The selected line is now -91 and its dashed time marker is later in the day.](docs/images/analysis.png)

[View the System setting](docs/images/system.png) · [Small-screen view](docs/images/narrow.png)

## Troubleshooting

| Symptom | Fix |
|---|---|
| The viewer does not open | Close any other ShoreSense window. Check that the matching runtime and original run folder are present. |
| The image is missing | Keep scene.png together with index.html. Reopen the complete saved run. |
| A second export makes no copy | The desktop preserves an existing copy. Open the original profiles.csv in the run folder. |
| A trend or corrected shoreline is unavailable | This comparison lacks independently reviewed alignment and gauge suitability. Keep the result unclassified. |
| The theme resets in a browser | Use the desktop viewer for persistent settings. |

The saved study works offline. The viewer reads local data and does not upload your study. Network access is needed for initial acquisition. No models are required. No independent satellite accuracy, persistent retreat, asset exposure or forecast has been established.

## Developer checks

From PowerShell 7 at the prepared project root, verify this run and replay the offline browser tests. The latter rewrites the local System capture.

```powershell
. .\scripts\bootstrap.ps1
$py = Confirm-CoastPath '.local/envs/python/python.exe'
& $py -B tests/check.py 4743822030c3
& $py -B tests/viewer.py
```

Use `& $py -B src/coast.py` for a fresh analysis on the pinned inputs. Keep the new ID for validation. [Setup instructions](docs/HOW_TO_USE.md) cover the embedded runtime.

## Architecture


```mermaid
flowchart LR
  A[USACE survey] --> P[Profile intersections]
  B[NOAA gauge] --> P
  C[Sentinel crop] --> I[RGB and water index]
  I --> R[Local run]
  P --> R
  R --> W[Offline HTML]
  W --> D[Qt desktop]
  R --> G[GeoPackage and CSV]
```

[Architecture](docs/ARCHITECTURE.md) · [Data card](docs/DATA.md) · [Model card](docs/MODEL.md) · [Origins and terms](ORIGIN.md)

No model training, telemetry, cloud service or public app release. No source license granted here. The screenshots contain modified Copernicus Sentinel data 2024 and 2025, NOAA National Ocean Service water levels, and survey data from the U.S. Army Corps of Engineers Field Research Facility, Duck, North Carolina, and its contributors. They are for research use. Commercial use of the survey data needs prior written permission. See [full credits](docs/CREDITS.md). The internal name remains CoastVision-AI.

[Three-date comparison](docs/COMPARISON.md) · Run tests/series_check.py with the prepared Python to recheck timestamps, survey crossings, exclusions and palette contrast.
