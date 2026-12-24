# ShoreSense • origins

Original project implementation written in this workspace from the supplied specification. No third-party project, template, pretrained weights, external code excerpts or training checkpoints. No source license selected.

Python Software Foundation embedded CPython 3.11.9, pip 25.1.1 MIT, official PyPI wheels recorded in requirements.lock. NumPy and Rasterio use BSD licensing, pyproj MIT, Qt for Python includes LGPL/GPL/commercial options. Redistribution review of all Qt modules, plugins, Chromium notices and bundled libraries remains open. The unsigned build is a private local test. Windows .NET Framework compiler and PowerShell used in place. No Inno Setup on PATH. Custom project installer uses .NET compression and SHA-256 verification.

See [data register](docs/DATA.md) and [source hashes](sources.json). Contains modified Copernicus Sentinel data 2024. NOAA National Ocean Service. USACE ERDC CHL Field Research Facility and investigators acknowledged in the survey metadata and each run’s credits.txt. Research only, no commercial reproduction without permission. Keep data and derived files out of public distribution pending review. On 2026-12-25 the project owner chose to publish the four interface screenshots with [credits](docs/CREDITS.md).

Methods include McFeeters (1996) [NDWI](https://doi.org/10.1080/01431169608948714) and [satellite shoreline benchmarking](https://doi.org/10.1038/s43247-023-01001-2). No software from those studies was used.
## Multi-date sources

Same Duck FRF, NOAA and Sentinel providers and terms as July, plus March 12 2024 and August 29 2025. [Earth Search](https://earth-search.aws.element84.com/v1/) supplies Sentinel-2 L2A tile timestamps. Data requests, ingestion times and SHA-256 recorded in data/pairs and run registration.json. Original algorithms in src/pair.py and src/series.py. No weights or training.

2026-12-22 • Station 44056, Duck FRF. US Army Corps of Engineers, Scripps Institution of Oceanography via NOAA National Data Buoy Center. https://www.ndbc.noaa.gov/station_page.php?station=44056 . Annual historical standard meteorological gzip files 44056h2024.txt.gz and 44056h2025.txt.gz fetched into memory with size limits. Only three development days persisted in data/raw/44056-YYYY.json with URLs, UTC ingestion and archive hashes. No other dates used in analysis. Research only pending redistribution review.
