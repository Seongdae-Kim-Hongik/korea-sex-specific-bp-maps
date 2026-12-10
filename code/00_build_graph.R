# Build the district index (kit/area_map_229.csv) and the adjacency graph (kit/graph_593.graph) from a public
# 229-district si-gun-gu boundary file. The graph itself is not distributed with this repository.
#
# Rule: two districts are neighbours if their polygons intersect (sf::st_intersects, shared border or corner).
# Each district left without a neighbour (island districts) is linked to the district with the nearest centroid.
# Node i = row i of the boundary file (sorted by sigungu_cd as in the 229-district frame).
# Expected result: 229 nodes, 593 undirected edges, two connected components (227 nodes and the 2 Jeju Island districts).
#
# Usage: ST_SHP=/path/to/boundary.shp Rscript code/00_build_graph.R   (default: data/boundary/final.shp)
# The boundary file needs a 'sigungu_cd' column (5-digit district code) with exactly the 229 districts.
suppressMessages(library(sf))
shp <- Sys.getenv("ST_SHP", "data/boundary/final.shp")
s <- st_read(shp, quiet = TRUE)
stopifnot("sigungu_cd" %in% names(s), nrow(s) == 229L, !anyDuplicated(s$sigungu_cd))
n <- nrow(s)
nb <- st_intersects(s)
nb <- lapply(seq_len(n), function(i) setdiff(nb[[i]], i))
cen <- st_centroid(st_geometry(s))
for (i in which(lengths(nb) == 0L)) {
  d <- as.numeric(st_distance(cen[i], cen)); d[i] <- Inf
  j <- which.min(d)
  nb[[i]] <- j; nb[[j]] <- sort(unique(c(nb[[j]], i)))
}
for (i in seq_len(n)) for (j in nb[[i]]) stopifnot(i %in% nb[[j]])
dir.create("kit", showWarnings = FALSE)
write.csv(data.frame(sigungu_cd = s$sigungu_cd, area = seq_len(n)), "kit/area_map_229.csv", row.names = FALSE)
out <- c(n, vapply(seq_len(n), function(i) paste(c(i, length(nb[[i]]), sort(nb[[i]])), collapse = " "), ""))
writeLines(out, "kit/graph_593.graph")
cat("nodes", n, "edges", sum(lengths(nb)) / 2, "\n")
