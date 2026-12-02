

library(dplyr)
library(data.table)
library(rworldmap)
library(rworldxtra)

df <- fread("path/to/tpc.csv")   
out_dir <- "path/to/output"      


iso_map <- c("10" = "KHM", "11" = "IDN", "12" = "LAO", "13" = "MYS",
             "15" = "MMR", "16" = "PHL", "18" = "THA", "19" = "TLS",
             "20" = "VNM", "66" = "BRN", "69" = "SGP")

palette <- colorRampPalette(c(
  "#fdf8e8", "#f2eae3", "#ded5e8", "#d4cbe4", "#c9c0de", "#bdb4d8", "#b2a8d2",
  "#a69ccc", "#9a8fc5", "#8e82bd", "#8175b5", "#7468ac", "#665a9e"))(200)

draw_map <- function(measure_id, label) {

  dat <- df %>%
    filter(measure_id == !!measure_id, metric_id == 3, sex_id == 3, age_id == 27,
           cause_id == 297, year_start == 1990, year_end == 2023,
           location_id %in% as.numeric(names(iso_map))) %>%
    mutate(iso3 = iso_map[as.character(location_id)],
           tpc  = val * 100)

  map <- joinCountryData2Map(dat, joinCode = "ISO3",
                             nameJoinColumn = "iso3", mapResolution = "high")

  # Colour each country by its value on a continuous scale (grey = no data)
  rng  <- range(dat$tpc)
  cols <- palette[findInterval(map@data$tpc, seq(rng[1], rng[2], length.out = 201),
                               all.inside = TRUE)]
  cols[is.na(map@data$tpc)] <- "#E5E5E5"

  png(file.path(out_dir, paste0("ASEAN_TB_", label, "_Change.png")),
      width = 12, height = 7.4, units = "in", res = 600)
  layout(matrix(1:2, nrow = 2), heights = c(7.1, 1.1))

  # Map
  par(mar = c(0.6, 0, 0.8, 0))
  plot(map, col = cols, border = "black", lwd = 0.8,
       xlim = c(90, 145), ylim = c(-18, 30), axes = FALSE)

  # Colour bar legend
  par(mar = c(3.4, 1.5, 0.2, 1.5))
  z <- seq(rng[1], rng[2], length.out = 200)
  image(z, 1, matrix(z, ncol = 1), col = palette, axes = FALSE, xlab = "", ylab = "")
  ticks <- pretty(rng, n = 5)
  ticks <- ticks[ticks >= rng[1] & ticks <= rng[2]]
  axis(1, at = ticks, labels = round(ticks), lwd = 0.8, tck = -0.25)
  mtext("Total percentage change (%)", side = 1, line = 2, cex = 1.1)

  dev.off()
}

draw_map(6, "Incidence")
draw_map(1, "Mortality")
