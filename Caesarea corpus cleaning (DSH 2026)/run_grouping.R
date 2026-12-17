# Runs the "Inscirptions grouping by length" script of this repository on every site folder of COPIES.
# The grouping script now joins inscriptions with a space (earlier versions joined with nothing, which fused words).

# Usage: Rscript run_grouping.R <grouping script> <folder with one subfolder per site> <output folder>
a <- commandArgs(TRUE)
code <- readLines(a[1], encoding = "UTF-8")
code <- code[!grepl("^main\\(\\)\\s*$", code)]
stopifnot(sum(grepl('t$content), collapse = " ")', code, fixed = TRUE)) == 1)  # the script must join with a space
eval(parse(text = code, encoding = "UTF-8"))
dir.create(a[3])
for (site in list.dirs(a[2], recursive = FALSE)) {
  sink(file.path(a[2], paste0(basename(site), "_grouping_log.txt")))
  res <- bin_covering_algorithm(read_text_files(site), threshold = 100); print_results(res); manage_processed_files(res, site)
  sink()
  out <- list.files(file.path(site, "processed", c("grouped", "complete", "ungrouped")), pattern = "\\.txt$", full.names = TRUE)
  stopifnot(!any(file.exists(file.path(a[3], basename(out))))); file.copy(out, a[3])
  cat(sprintf("%-16s inscriptions %4d -> files: grouped %3d, complete %2d, ungrouped %d\n", basename(site), length(res$complete_texts) + sum(sapply(res$groups, function(g) length(g$texts))) + length(res$ungrouped), length(res$groups), length(res$complete_texts), length(res$ungrouped)))
}
