library(data.table)
library(dplyr)

weatherData <- read.table('4233327.csv', sep=',', header=T)
weatherData <- weatherData[NAME %like% "COOKEVILLE, TN US"]
weatherData <- weatherData %>% filter(!is.na(TOBS))

