# How to use ShoreSense

## Open the Duck study

This version reads one fixed research project. From the prepared D: folder open `dist/windows/CoastVisionAI/CoastVisionAI.exe` with its adjacent runtime and original project runs intact. The standalone web view is `runs/4743822030c3/index.html`. No internet is needed for saved results. There is no general project wizard or independent portable installation yet.

![Light overview, numbered survey, tide and profile panels](images/overview.png)

1. In **Survey footprint**, choose **Line 1337** under **FRF profile**. **Hide overlay** exposes the unmarked scene. **Show overlay** restores the survey tracks. Check where land, beach and sea meet. The orange line is the selected survey route.
2. In **Water level**, the solid marker shows the satellite catalog time. The dashed marker tracks the nearest survey point to the zero crossing. Expand **Source and quality** to inspect the measured gauge lag and mask count. **Water levels table** lists six-minute measurements in metres relative to NAVD88. Never mix heights with a different datum.
3. In **Field profile**, distance increases toward the sea. On line 1337 the surveyed profile intersects zero NAVD88 at 104.47 m and the gauge elevation at 102.71 m. These are two elevations on one survey. Their difference is not erosion.

![Dark view showing the later measurement for line minus 91](images/analysis.png)

Switch **Theme** between System, Light and Dark. Select **Line -91** and compare the dashed marker with the earlier scene. Use Tab and arrow keys to navigate. Escape closes open details. Desktop preferences live under .local/state. A browser may restrict storage for local files. The view still works in memory.

## Save and return

**Profiles CSV** copies the existing summary. Desktop saves the first copy under runs with the run ID prefix. The original stays in the run folder. **Run manifest** opens the checksum record. Reopen the HTML to start again. The selected line is temporary. No editable review history is saved.

A raw position would come from the image waterline. A corrected position would shift it to a common water level. Missing datum, uncertain gauge suitability, ambiguous crossings or failed alignment should stop correction. No validated satellite positions, uncertainty intervals, time trends, asset history or forecast exist in this run.

## Prepare inputs

Read [the data card](DATA.md) before acquiring data. This is a development recipe, untested on a clean account. Use Windows x64, PowerShell 7 and the fixed project root on D: with at least 3 GiB free. In a fresh project run bootstrap first. The runtime script is for a new empty prefix only.

```powershell
. .\scripts\bootstrap.ps1
.\scripts\runtime.ps1
$py=Confirm-CoastPath '.local/envs/python/python.exe'
& $py -B -m pip --isolated install --disable-pip-version-check --no-compile --only-binary=:all: --target (Confirm-CoastPath '.local/envs/python/Lib/site-packages') -r requirements.lock
.\scripts\fetch.ps1
& D:\Chatgpt projects\CoastVision-AI\.local\envs\python\python.exe -B src/pair.py 20240312 20240723 20250829
& $py -B src/coast.py
```

The fetch step is network-only. Use the saved sources when offline. A provider revision may change a hash. Stop and verify the revision before updating the source register. Ctrl+C interrupts processing. Incomplete folders ending in .partial are excluded. Rerun from the verified raw files. Mid-stage resume is unavailable.

For the desktop source run `& $py -B src/desktop.py 4743822030c3` with the applicable run ID. To build in an empty distribution folder run `.\packaging\windows\build.ps1 -Run 4743822030c3`. The internal EXE name is CoastVisionAI.exe.

## Recovery

If write access fails, check the real D: folder, free space and links. Avoid moving the workspace. On memory pressure close other jobs and retry the small crop. No model is required. For a missing runtime restore the whole matching folder. Back up data, runs and .local/state to a separate verified directory inside the project before changes. Restore a copy and verify the manifest before switching versions. To retire the preview close it and retain data and runs. No system installation or uninstaller has been tested.


## ShoreSense Windows preview 0.1.0

The tested viewer uses run 4743822030c3. Launch `installed/CoastVisionAI.exe`. The unpacked copy at `dist/windows/CoastVisionAI/CoastVisionAI.exe` uses the same saved run. Neither copy is standalone outside this fixed project. The archive keeps the legacy filename ShorelineChangeTracker-0.1.0.zip. Preserve its exact name beside CoastVisionAI-Setup-x64.exe in dist/windows. Compare the three hashes against SHA256SUMS.txt before use. All files are unsigned. Do not bypass Windows protections.

Setup checks the ZIP digest and requires 2 GB free. It extracts into a new D: staging folder and renames it to installed. It refuses an existing installation. The present machine already has the preview. For future updates close the app, retain the previous installed folder under a unique backup name inside this project and keep data, runs and .local/state. Restore by returning the previous folder to installed after moving the newer viewer aside. Manual removal applies only to the viewer folder. No registry installer, shortcuts, automatic updates or uninstall program. Do not redistribute.

![ShoreSense at 360 pixels with the theme menu and profile selector](images/narrow.png)

The saved profile CSV summarizes a single date. Open shoreline_observations.csv in the same run for all three dates. No accuracy, trend or setback claim is supported.
## Three-date comparison • 2026-12-22

Select a line and read **Image crossings**. The map, tide curve and field chart show July 2024. The table compares March and July 2024 with August 2025. Raw is the first and only accepted zero crossing of the normalized difference water index. Field is the surveyed elevation profile intersected at the tide gauge height. A dash means no eligible comparison. The delta is signed offshore distance in metres. All 25 eligible image positions were landward. No adjustment was fitted to remove that bias. The July Profiles CSV is separate from shoreline_observations.csv in the run directory.

Acquisition uses src/pair.py with dates 20240312 20240723 20250829 after the original research inputs are in place. It uses public Earth Search tile times and Planetary Computer crops. The program checks the acquisition, baseline, orbit and tile portion of the product ID. Generation timestamps may differ. On provider changes review the local .source hashes and terms before replaying.

## Review an observation in the desktop app

Select **Review observations (Ctrl+R)** above the study. Choose the UTC date and transect, select **Inspected** or **Needs follow-up**, enter the reason and select **Save review**. The history shows saved decisions with their UTC timestamps. To reverse the latest active decision for that transect and date, enter a reason and select **Undo latest review**. The reversal appears in the history.

The local history stays with the run in .local/state/reviews-4743822030c3.sqlite. Include it in project backups. Desktop reviews apply to the development study and do not constitute field validation.
