# ShoreSense architecture

scripts/bootstrap.ps1 checks paths and redirects process storage. scripts/runtime.ps1 prepares embedded Python. scripts/fetch.ps1 obtains research inputs. sources.json pins their bytes. src/coast.py checks hashes, decodes NetCDF, joins a past gauge reading to a catalog timestamp, interpolates elevation crossings and calculates a preliminary normalized water index. Source errors stop the run. A staging directory is renamed only after output verification.

```mermaid
flowchart TD
  A[Source checks] --> B[CPU processor]
  B --> C[SQLite profile catalog]
  B --> D[Raster and survey exports]
  B --> E[Evidence JSON]
  E --> F[Embedded HTML snapshot]
  F --> G[Browser]
  F --> H[Qt WebEngine]
  H --> I[Project theme preference]
```

web/index.html renders the same offline evidence in both modes. src/desktop.py checks the local manifest, controls downloads and uses a single-instance lock. packaging/windows/Atlas.cs starts the adjacent embedded runtime. src/review.py keeps review decisions in an append-only local SQLite file. There is no database server, online basemap, inference worker or network API. The optional server profile is separate and disabled.

src/scheme.py passes a live Windows light or dark change to the open desktop page. src/page.py shows a saved run in the current interface. The run folder keeps its own original page.
