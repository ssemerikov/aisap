#!/usr/bin/env Rscript
# Network psychometrics for corruption attitudes (canonical implementation).
#
# Implements exactly the method the manuscript describes and cites:
#   - tetrachoric correlations of the 6 binary indicators (via cor_auto)
#   - EBICglasso regularized partial-correlation network (Foygel & Drton EBIC, gamma=0.5)
#   - node strength, expected influence, betweenness centrality (qgraph)
#   - case-dropping bootstrap -> CS-coefficient (bootnet::corStability)
#   - nonparametric bootstrap for edge-weight 95% CIs
# References: Epskamp, Borsboom & Fried (2018); Foygel & Drton (2010).
#
# Input : aisap/outputs/network_input.csv  (6 binary columns, produced by run_revision_analysis.py)
# Output: aisap/outputs/network_results.json, figures fig_network.pdf / fig_centrality.pdf
#
# Usage:  Rscript aisap/src/analysis/network.R

.libPaths(c(path.expand("~/R/lib"), .libPaths()))
suppressPackageStartupMessages({
  library(qgraph); library(bootnet); library(psych); library(jsonlite)
})
set.seed(42)

args <- commandArgs(trailingOnly = TRUE)
in_csv  <- ifelse(length(args) >= 1, args[1], "aisap/outputs/network_input.csv")
out_dir <- ifelse(length(args) >= 2, args[2], "aisap/outputs")
fig_dir <- file.path(out_dir, "figures")
dir.create(fig_dir, recursive = TRUE, showWarnings = FALSE)
NBOOT <- as.integer(Sys.getenv("NBOOT", unset = "1000"))
NCORES <- max(1L, parallel::detectCores() - 1L)

data <- read.csv(in_csv, check.names = FALSE)
labels_full <- colnames(data)
# short labels inside nodes; full names go to the legend (labels outside nodes, per reviewer)
labels_short <- c("Bri", "Abu", "Nep", "Ext", "Gif", "Jus")
n <- nrow(data)
cat(sprintf("N = %d, items = %s\n", n, paste(labels_full, collapse = ", ")))

## --- Estimate network: tetrachoric + EBICglasso (EBIC gamma = 0.5) -----------
net <- estimateNetwork(data, default = "EBICglasso", corMethod = "cor_auto",
                       tuning = 0.5)
W <- net$graph                       # weighted partial-correlation adjacency
dimnames(W) <- list(labels_full, labels_full)

## --- Centrality --------------------------------------------------------------
cen <- qgraph::centrality(W)
degree <- colSums(W != 0)
strength_raw <- cen$OutDegree                       # sum |edge weights|
ei_raw <- cen$OutExpectedInfluence                  # 1-step expected influence
# qgraph::centrality double-counts geodesics on undirected graphs; halve to get the
# standard undirected betweenness (matches centralityTable / centralityPlot).
betw <- cen$Betweenness / 2
strength_norm <- strength_raw / max(strength_raw)   # normalized 0-1 (as in manuscript)

centrality_tbl <- data.frame(
  node = labels_full, strength = round(strength_norm, 3),
  strength_raw = round(strength_raw, 3), degree = as.integer(degree),
  expected_influence = round(ei_raw, 3), betweenness = round(betw, 3),
  row.names = NULL
)
centrality_tbl <- centrality_tbl[order(-centrality_tbl$strength), ]
print(centrality_tbl)

## --- Network descriptives ----------------------------------------------------
upper <- W[upper.tri(W)]
n_edges <- sum(upper != 0)
max_edges <- length(upper)
density <- n_edges / max_edges
edge_list <- {
  idx <- which(upper.tri(W) & W != 0, arr.ind = TRUE)
  data.frame(from = labels_full[idx[, 1]], to = labels_full[idx[, 2]],
             weight = round(W[idx], 3), row.names = NULL)
}
edge_list <- edge_list[order(-abs(edge_list$weight)), ]
cat(sprintf("edges = %d / %d, density = %.3f\n", n_edges, max_edges, density))

## --- Stability: case-dropping bootstrap -> CS-coefficient --------------------
cat("Case-dropping bootstrap...\n")
boot_case <- bootnet(net, nBoots = NBOOT, type = "case", nCores = NCORES,
                     statistics = c("strength", "expectedInfluence"),
                     verbose = FALSE)
cs <- corStability(boot_case, verbose = FALSE)      # named vector

cat("Nonparametric (edge-weight) bootstrap...\n")
boot_np <- bootnet(net, nBoots = NBOOT, type = "nonparametric", nCores = NCORES,
                   statistics = c("edge"), verbose = FALSE)
# fraction of nonzero edges whose 95% bootstrap CI excludes zero
es <- summary(boot_np, statistics = "edge")
es_nz <- es[es$type == "edge" & es$sample != 0, ]
edge_ci_excl0 <- if (nrow(es_nz) > 0)
  round(mean(sign(es_nz$CIlower) == sign(es_nz$CIupper)), 3) else NA

## --- Figures -----------------------------------------------------------------
# Fig: network. Green = positive partial r, red = negative; edge width = |weight|;
# short labels in nodes, full names in legend (labels outside nodes); edge labels show weights.
pdf(file.path(fig_dir, "fig_network.pdf"), width = 8, height = 5.5)
qg <- qgraph(W, layout = "spring", labels = labels_short, nodeNames = labels_full,
             legend = TRUE, legend.cex = 0.42, GLratio = 1.9, layoutScale = c(0.9, 0.9),
             posCol = "#1B7837", negCol = "#B2182B", edge.labels = TRUE,
             edge.label.cex = 0.9, edge.label.position = 0.5,
             vsize = 11, label.cex = 1.1, curveAll = FALSE,
             border.width = 1.5, node.width = 1.0,
             title = "")
dev.off()

# Fig: centrality (strength, expected influence, betweenness)
pdf(file.path(fig_dir, "fig_centrality.pdf"), width = 8, height = 4.5)
print(centralityPlot(net, include = c("Strength", "ExpectedInfluence", "Betweenness"),
                     scale = "raw0", orderBy = "Strength"))
dev.off()

## --- Persist results ---------------------------------------------------------
results <- list(
  n = n, items = labels_full,
  centrality = centrality_tbl,
  edges = edge_list,
  n_edges = n_edges, max_edges = max_edges, density = round(density, 3),
  cs_coefficient = as.list(round(cs, 3)),
  edge_ci_exclude_zero = edge_ci_excl0,
  strongest_negative_edge = edge_list[which.min(edge_list$weight), ],
  ebic_tuning_gamma = 0.5, corMethod = "cor_auto (tetrachoric)", nBoots = NBOOT
)
write_json(results, file.path(out_dir, "network_results.json"),
           auto_unbox = TRUE, pretty = TRUE, digits = 4)
cat(sprintf("\n[OK] CS(strength)=%s CS(EI)=%s ; wrote network_results.json + figures\n",
            results$cs_coefficient$strength, results$cs_coefficient$expectedInfluence))
