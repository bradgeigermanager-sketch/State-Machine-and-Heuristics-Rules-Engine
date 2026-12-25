# State-Machine-and-Heuristics-Rules-Engine

## Repository raw-source retrieval and cataloging

A reusable, read-only HTML tool library is available at:

- [Open the Repository Raw-Source Retrieval & Cataloging Tool](tools/repository-raw-source-catalog.html)
- [Read the retrieval and cataloging procedure](procedures/repository-raw-source-retrieval-and-cataloging.md)
- [Catalog JSON Schema](schemas/repository-raw-source-catalog.schema.json)

The toolkit inventories tracked blobs at a resolved Git ref, constructs browse/raw/API/history/search URLs, retrieves selected text versions, enumerates commit-specific history, records candidate document families, validates provenance fields, and exports JSON/CSV.

**Important:** a raw URL is an unrendered file view at a specific ref, not proof that the file is original. Current inventory, raw-content retrieval, and historical-version enumeration are separate coverage measures. The browser tool is read-only and currently targets public repositories; it does not write to GitHub or handle private-repository credentials.
