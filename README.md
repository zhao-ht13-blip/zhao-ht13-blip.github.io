# Huatian Zhao

Structural engineering · Imperial College London

[Research website](https://zhao-ht13-blip.github.io/) · [ORCID](https://orcid.org/0000-0002-4915-9165) · [Google Scholar](https://scholar.google.com/citations?hl=en&user=SC1jLlEAAAAJ) · [Imperial](https://profiles.imperial.ac.uk/huatian.zhao/publications)

## Research interests

Steel Structures, Metal Additive Manufacturing (3D Printing), Structural Retrofitting, High Performance Steel Structures, Construction Industrialisation.

## Reuse and citations

The original papers and their DOI records are the sources for formal citation. Research notes summarise the work in our own words. Links to manuscripts point to their respective repositories. The directory includes English-language journal articles and clearly identified English-language SSRN preprints. Always check the version before citing.

- [Curated records](data/papers.json) · [JSON](https://zhao-ht13-blip.github.io/publications.json) · [CSL JSON](https://zhao-ht13-blip.github.io/publications.csl.json) · [BibTeX](https://zhao-ht13-blip.github.io/publications.bib)
- Search locally with `python tools/search.py WAAM` or `python tools/search.py 10.1016/j.tws.2024.112807`.
- Topic codes A–E denote high-strength steel, seismic design, connections, WAAM, and other materials or members. Records may span multiple topics.

## Maintain the archive

Use Python 3.11 or later. Build locally with `python build.py`, run `python tools/validate.py`, then serve the output with `python -m http.server 8000 --directory dist --bind 127.0.0.1`. The static files can also be opened offline. Set GitHub Pages to GitHub Actions. The Pages workflow builds and tests the site on every update to main.

Edit data/papers.json. The published site and its downloads are in English. Each record needs English keywords in keywords.en. For verified paper keywords, specify the source URL in keywords.source and the original language codes in keywords.original. Omit those two fields for editorial search terms. The build decodes group.jpg.b64 to serve the web-sized JPEG as group.jpg. Retain existing record IDs for stable links. Assign a new number higher than the largest hz number already used. Retired IDs must stay retired. Verify the DOI, author order, year, venue, volume and version. Use an empty DOI when unavailable. Add links to authorised versions only. Check the publication language in the original journal. Include only English-language papers. Source translations are retained for local lookup and excluded from the site build. Include an English research note only when supported by the paper. Check links before merging. [Monthly checks](tools/Updates.md) produce review candidates separately.

