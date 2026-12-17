# Caesarea corpus cleaning (DSH 2026)

Code used to prepare the cleaned corpus for "The Greek in Caesarea Maritima from a computational perspective".

- `clean_corpus.py`: cleans the grouped inscription files in four cumulative steps (headers, separators between inscriptions, capital-only words, diacritics). Usage: `python3 clean_corpus.py <Inscriptions folder> <output folder>`.
- `clean_singles.py`: cleans single inscriptions with the same two final steps. `clean_singles_log.json` is its log.
- `run_grouping.R`: runs `Inscirptions grouping by length` (in the repository root) on every site folder of copies. Usage: `Rscript run_grouping.R <grouping script> <folder with one subfolder per site> <output folder>`.

The grouping script joins inscriptions with a space. Source texts are not included; they come from the sources listed in the article (data availability section) and keep their own licences.
