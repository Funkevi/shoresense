# ShoreSense • delivery ledger

Version 0.1.0 throughout. R = runs/4743822030c3. C = embedded python -B tests/check.py 4743822030c3. P = embedded python -B src/coast.py. U = desktop.py 4743822030c3 --capture.

|ID|Requirement|Check|Expected|Observed|Evidence|Status|
|---|---|---|---|---|---|---|
|G0|Project boundaries|C|reject escapes|five unsafe forms rejected, project temp confirmed|scripts/bootstrap.ps1|verified|
|G1|Survey and imagery|P and U|same day overlay|33 profiles, candidate overlay, rights noted|R/index.html|verified|
|G2|Registration, splits|review|landmark residuals|datum and control points outstanding|docs/DATA.md|blocked|
|G3|Physical baseline|P and C|reopen exported data|CSV and GPKG identifiers checked with separate readers|R/transects.gpkg|verified|
|G4|Learning|none|real dense labels|none available|docs/MODEL.md|blocked|
|G5|Independent measurement|C|independent errors|same-profile diagnostics only|docs/VALIDATION.md|blocked|
|G6|Review workflow|U|review history|reviews, conflicts and undo passed in the desktop window|tests/review_check.py, tests/desktop_check.py|verified|
|G7|Delivery|setup --verify-install|fresh Windows standard user|local preview only|dist/windows|pending|
|G8|Operational use|human review|signed thresholds|none|STATUS.md|blocked|
|CoastVision-01|Pairing|P|verified matching|station time and quality retained, applicability pending|R/evidence.json|pending|
|CoastVision-02|Geometry|C|missing preserved|517 absent, foam and independent controls pending|R/quality_exclusions.csv|pending|
|CoastVision-03|Index|P|calibrated mask|reflectance scale 0.0001 and offset -0.1 match the catalog for all three dates, and the saved index was recomputed within 3e-8. Threshold accuracy against field waterlines stays under G5|tests/scale_check.py|verified|
|CoastVision-04|Planar sign|C|offshore at lower level|10/10, repeat normalization denied|R/profiles.csv|verified|
|CoastVision-05|Failures|C|reject extrapolation|passed, future leakage and asset motion lack dates|tests/check.py|pending|
|CoastVision-06a|Survey tracks|P|10 unique IDs|candidate line strings, UTM18N m|R/transects.gpkg|verified|
|CoastVision-06b|Exclusions|P|profile, indicator, reason|two missing intersections on 517|R/quality_exclusions.csv|verified|
|CoastVision-06c|shoreline_observations.csv|alignment|scene, line, UTC, raw m|needs reviewed waterline|none|blocked|
|CoastVision-06d|corrected_positions.gpkg|datum review|line, point, corrected m|needs approved gauge and slope|none|blocked|
|CoastVision-06e|trend_intervals.csv|time split|line, dates, m/year and bounds|needs multiple seasons|none|blocked|
|CoastVision-06f|dated asset setbacks|survey|asset, date, line, distance m|no dated road|none|blocked|
|UI1|Themes and narrow layout|U|preserve selection|Light, Dark, System, 240 rows, 360px captured|docs/images|verified|
|UI2|Extended UI checks|manual|live OS, full keyboard flow, long names, processing, cancellation, desktop export parity|live system theme, keyboard review, 1,000 character reason, cancelled processing and CSV parity passed|tests/desktop_check.py, tests/matrix.py|verified|
|Release|Public distribution|audit|terms, clean setup, links and diagrams|redistribution and diagram rendering open|ORIGIN.md|blocked|
|G7a|Local installation|Setup --verify-install then installed EXE --capture|hash match and exit 0|passed on development PC, run 4743822030c3|dist/windows/SHA256SUMS.txt|verified|
|Docs|Relative Markdown references|local file check|targets exist|passed, installed run ID aligned|docs/HOW_TO_USE.md|verified|
|UI3|Offline Qt browser|tests/viewer.py|keys, blocked storage fallback, selection, 200% zoom, CSV hash|1277 retained, Escape closed details, 602 px in 610 px viewport, CSV matched|docs/images/system.png|verified|
|G7b|Archive checks|tests/release.py|ZIP integrity, digests, run parity|three SHA-256 hashes and installed EXE matched|docs/windows-sha256.txt|verified|

Estimated remaining effort after inputs arrive is 2–4 days for G2, 3–6 days for G6, 2–4 days for G7 and 2–4 weeks for longitudinal validation. G4 training and G8 approval cannot be scheduled from this one-date study.
## 2026-12-22 update

|ID|Requirement|Check|Expected|Observed|Evidence|Status|
|---|---|---|---|---|---|---|
|CV01-time|Tile and past gauge|tests/series_check.py|3 verified earlier observations|3 passed|R/registration.json|verified|
|CV02-relative|Inland search|src/series.py via C processor|four patches per date|zero relative integer displacement, absolute review pending|R/registration.json|verified|
|CV06c-raw|NDWI crossing comparison|tests/series_check.py|30 unique rows|25 eligible, 5 withheld|R/shoreline_observations.csv|verified|
|G5-exploratory|Survey comparison|tests/series_check.py|recalculate brackets|25 signed errors reproduced, no blinded validation|docs/VALIDATION.md|verified|
|UI4|Palette and contrast|tests/viewer.py and tests/series_check.py|three themes, button and focus contrast|passed|docs/images|verified|
|G7c|Updated local installer|--verify-install and --capture|exit 0|installed run 4743822030c3|docs/windows-sha256.txt|verified|

## 2026-12-22 • bias-ab82dd376c

|ID|Requirement|Check|Expected|Observed|Evidence|Status|
|---|---|---|---|---|---|---|
|G5-time|Tide interpolation diagnostic|tests/bias_check.py|retain eligible IDs and direction|25/25 remain landward|runs/bias-ab82dd376c/diagnostics.csv|verified|
|G5-wave|Independent offshore context|tests/bias_check.py|last buoy reading within one hour|3/3 dates covered|docs/VALIDATION.md|verified|
|G5-cause|Absolute and swash reference|independent field review|coincident verified waterlines|no such reference yet|docs/VALIDATION.md|blocked|

## Desktop review checkpoint

|ID|Requirement|Check|Expected|Observed|Evidence|Status|
|---|---|---|---|---|---|---|
|G6-review|Local review and undo|tests/review_check.py|persist decision and reversal|passed with 30 available dated records|docs/VALIDATION.md|verified|
|G7-review|Offline desktop startup|installed EXE --capture|exit 0 and refreshed captures|passed following console diagnostic installation|docs/images|verified|
|G7-setup|Packaged setup entry point|CoastVisionAI-Setup-x64.exe --verify-install|extract and launch|earlier binary exited 1, current GUI retest passes below|STATUS.md|superseded|

## 2026-12-23 • packaged installer retest

|ID|Requirement|Check|Expected|Observed|Evidence|Status|
|---|---|---|---|---|---|---|
|G7-setup-local|Packaged GUI setup at its stable path|existing-install check, empty-destination install, offline viewer|12, 0, 0|all three verified on development PC|docs/VALIDATION.md|verified|
|G7-clean|Clean standard-user Windows test|install, launch and rollback without development tools|complete replay|separate clean Windows host unavailable|STATUS.md|blocked|
