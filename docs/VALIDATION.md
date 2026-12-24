# ShoreSense • validation 0.1.0

Run 4743822030c3, Duck NC, July 23 2024. PowerShell 7.7, Windows x64 build 26300, i5-1235U, 16,890,978,304 bytes memory. Embedded Python 3.11.9. CPU only. See [data](DATA.md), [model](MODEL.md) and [test ledger](acceptance.md).

After bootstrap use `& $py -B tests/check.py 4743822030c3`. The test reopens the survey and checks file hashes, paths, missing crossings and correction guards. For rendering use `& $py -B src/desktop.py 4743822030c3 --capture` in an offscreen Qt session. Capture mode updates the local theme preference.

|Observed quantity|Result|
|---|---|
|Survey duration UTC|12:23:05–18:23:39|
|Survey samples / lines|11,834 / 33|
|Unique zero crossings|32 of 33|
|Candidate lines|10, ranked by distance in line number from pier vicinity with two unique crossings and usable slope|
|Gauge|240 readings, 0.152 m NAVD88 at 16:00 UTC|
|Tile timestamp minus gauge|186.075 seconds, no interpolation|
|Preliminary mask|37,264 of 38,372 pixels|
|Direction check|10 of 10 moved offshore when reducing the comparison elevation to zero|
|Median absolute planar residual|0.07798 m on those ten same-profile comparisons|

For each line compare the surveyed zero crossing to the crossing at gauge height plus height divided by local slope. This is an internal consistency check using the same profile twice. It provides no independent accuracy estimate. Survey point times differ from the image catalog time. Local pixel acquisition time, gauge suitability and datum alignment have not been independently checked. Three days, no train/test split, no uncertainty interval or trend. A PNG warning concerns the unreferenced display image. The separate scientific GeoTIFF carries the grid. The Qt process reported GPU context creation warnings while rendering offscreen.

The initial export rename failed because SQLite still held a handle. Explicit close fixed it. Failed runs retain their partial directories. No clean machine test or operational approval.

## Browser and package replay

Run tests/viewer.py with the prepared Python for an offline Qt WebEngine session with browser storage disabled. It loaded 240 tide values, changed selection with the Down key, retained line 1277 across three theme changes, closed details with Escape and compared an actual CSV download against the run by SHA-256. At 200% zoom the document body occupied 602 of 610 available CSS pixels. These checks do not establish full keyboard or screen-reader accessibility. Live OS theme change remains untested.

Run tests/release.py to check archive integrity, case-insensitive uniqueness, package SHA-256, installed run ID and relative Markdown links. No third-party computer, public upload or network request is involved. Public release is pending.
## Multi-date audit • run 4743822030c3

The July summary above is for the mapped scene. Earth Search gives a tile timestamp of 16:03:06.075 UTC versus product time 15:48:19.024. This replaces the earlier product-time gauge pairing. The other days use the same last verified six-minute sample rule. Dates and readings appear in registration.json. Tile time is not a per-pixel timestamp.

The FRF files label the smaller State Plane coordinate easting. Swapping axes and comparing the North Carolina NAD83 metric projection against geographic points gave a 95th percentile discrepancy below 0.002 m on all dates. This is internal coordinate agreement, not geodetic accuracy. Four 21 by 21 inland red-band patches searched within two pixels matched March at zero integer displacement on both later dates, with minimum correlation 0.888 rounded. Subpixel and absolute registration remain unverified.

Fixed March FRF transform, x window 60–200 m, ten constant profile numbers. A zero NDWI threshold was fixed without fitting to the comparison heights. The one-metre sampling step interpolates a roughly ten-metre grid. No one-metre resolution claim. The field reference is independently surveyed geometry at gauge elevation, not a simultaneous observed swash edge. Maximum time separation four hours and alongshore discrepancy 15 m are exploratory filters.

|Date|Pairs|Mean signed error m|Median absolute m|
|---|---:|---:|---:|
|2024-03-12|10|-5.83|5.57|
|2024-07-23|10|-7.78|8.36|
|2025-08-29|5|-7.52|7.37|

Across 25/30 pairs, mean signed error −6.95 m, median absolute 6.80 m, 90th percentile absolute 9.39 m. Five August observations exceed four hours. All residuals are negative. Three independent dates, no sealed holdout. Do not use this for trend, operational accuracy, forecasts or correction without additional evidence. No uncertainty band estimated.

tests/series_check.py independently interpolates the source brackets and checks 30 rows. Button contrast ratios 6.44 and 7.83, focus against panels 5.23 and 6.57, status text 13.70 and 13.75 in light and dark. No full accessibility certification.

## Bias investigation • 2026-12-22

Run bias-ab82dd376c uses only the three opened dates in 4743822030c3. Negative means landward. The field elevation at each raw crossing was interpolated along the measured profile. The height excess is relative to the last verified station observation. It is not a measured runup height. Retrospective interpolation between the immediately adjacent six-minute gauge samples uses a subsequent observation solely for sensitivity analysis, excluded from model inputs and forecasts.

|Date|Pairs|Mean height excess m|Original bias m|Interpolated bias m|Offshore significant wave height m|
|---|---:|---:|---:|---:|---:|
|2024-03-12|10|0.486|−5.834|−6.138|0.41|
|2024-07-23|10|1.047|−7.779|−7.864|0.64|
|2025-08-29|5|0.391|−7.521|−7.232|0.57|

All 25 remained landward. Pooled bias changed from −6.949 m to −7.047 m. Surveyed elevations at the image positions were 0.224 to 1.309 m above gauge height. The three comparisons within one hour averaged −8.493 m. The 16 earlier and nine later survey points averaged −6.582 and −7.603 m respectively. Gauge sampling delay alone does not explain the discrepancy under linear interpolation. The 25 rows share only three wave conditions. No causal wave fit, offset correction, threshold tuning or field accuracy claim is supported.

Independent wave context comes from USACE Duck FRF station 44056 via Scripps and NOAA NDBC. Last observations before tile time were 15:26, 15:56 and 15:30 UTC respectively. Offshore significant wave height is not a beach waterline. Absolute image displacement, foam, swash, shoreline definition, beach evolution and gauge representativeness remain unresolved. No final evaluation dates were used. The existing study has no formally approved blind evaluation set.

## Desktop review verification

tests/review_check.py exercised the real dialog with the development run and a separate D: test database. The test enumerated 30 records, rejected a blank reason, saved a decision, reopened the same history and appended an undo referencing its original entry. The measurement CSV hash remained identical. The updated installed viewer ran its offline capture check and the packaged UI modules match the local source by byte comparison.

## 2026-12-23 • packaged setup verification

The earlier binary returned 1 at both the packaged filename and a copied filename. The earlier console diagnostic returned the existing-install code 12. Four freshly compiled variants tested console versus GUI and diagnostic output on versus off. All four returned 12 against the existing installation. This rules out the filename and compiler target as the reproduced cause. The provenance of the older binary still requires historical build records.

The freshly compiled GUI variant was copied to CoastVisionAI-Setup-x64.exe and checked by digest. At that exact path it returned 12 against the existing installation, installed the unchanged ZIP into an empty D: destination with exit 0, and launched the installed offline viewer with exit 0. The previous installation and setup were retained for rollback. The current installer digest is recorded in docs/windows-sha256.txt. A separate clean standard-user Windows host and redistribution review still gate release.
