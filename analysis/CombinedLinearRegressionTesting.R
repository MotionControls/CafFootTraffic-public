library(data.table)
library(dplyr)
library(ggplot2)
library(DBI)
library(RSQLite)
library(lubridate)
library(tidyr)
library(caTools)
library(forcats)
library(glmnet)

# Grabbing caf traffic by hours

CafHourlyTotal <- read.table( # Reading data in
  'complete_hourly.csv',
  sep=',',
  header=T
)

# Getting the day of the week for mapping purposes
CafHourlyTotal$Day <- weekdays(as.Date(CafHourlyTotal$Datetime)) 
# Turning the chr Datetime into a malleable Datetime variable
CafHourlyTotal$Datetime <- as.POSIXct(CafHourlyTotal$Datetime,
                                      format = "%Y-%m-%d %H:%M",
                                      tz = "America/Chicago")
# tempdate to filter date by month & day with no year for semeseter sorting (No winter semester)
CafHourlyTotal$tempdate <- format(CafHourlyTotal$Datetime, "%m-%d")
CafHourlyTotal <- CafHourlyTotal %>%
  mutate(Semester = case_when(
    tempdate >= "01-02" & tempdate < "05-16" ~ "Spring",
    tempdate >= "05-16" & tempdate < "08-10" ~ "Summer",
    tempdate >= "08-10" | tempdate < "01-02" ~ "Fall",
    TRUE ~ "Other"
  ))

# Grabbing Hourly NOAA Data from SQLite?

con = dbConnect(RSQLite::SQLite(), 'NOAA_Data.sqlite') # Connecting to database

dbListTables(con) # Checking table names

NOAAWeather <- dbReadTable(con, "NOAA_Weather") # Grab the table I'm looking for

dbDisconnect(con) # Disconnecting from server

NOAAWeatherUse <- NOAAWeather # Stupid but safety, not gonna change NOAAWeather so I don't have to connect again

# Now I want to combine metrics by the hour, should make it easier to plot things

NOAAWeatherUse$Date <- as.POSIXct(NOAAWeatherUse$Date, # Date stored as chr so turning into Date Time again
                                      format = "%Y-%m-%dT%H:%M:%S",
                                      tz = "America/Chicago")

NOAAWeatherUseAgg <- NOAAWeatherUse %>% # Begin of aggregation, making another table, wasteful but still, safety in my mind
  mutate(hour = floor_date(Date, "hour")) %>% # First, change the hours to be floored so minutes are essentially ignored
  group_by(hour) %>% # Group by those hours and we deal with combining variables as so:
  summarize(
    PrecipitationDepth = mean(replace_na(PrecipitationDepth, 0)), # Mean of three values treating NA as 0
    PrecipitationIntensity = names(sort(table(PrecipitationIntensity, useNA = "ifany"), decreasing = TRUE))[1], # Select most common tag within the three
    PrecipitationModifier = names(sort(table(PrecipitationModifier, useNA = "ifany"), decreasing = TRUE))[1], # chr
    PrecipitationType = names(sort(table(PrecipitationType, useNA = "ifany"), decreasing = TRUE))[1], # chr
    PrecipitationObscuration = names(sort(table(PrecipitationObscuration, useNA = "ifany"), decreasing = TRUE))[1], # chr
    PrecipitationCombination = names(sort(table(PrecipitationCombination, useNA = "ifany"), decreasing = TRUE))[1], # chr
    WindType = names(sort(table(WindType, useNA = "ifany"), decreasing = TRUE))[1], # chr
    WindSpeed = mean(replace_na(WindSpeed, 0)), # int
    AutomatedReport = mean(replace_na(AutomatedReport, 0)), # int
    DewPoint = mean(replace_na(DewPoint, 0)), # int
    Temperature = mean(replace_na(Temperature, 0)), # int
    WindGust = mean(replace_na(WindGust, 0)) # int
  )

# Actually combining them by the hour, given that the Caf is not always open and times are a bit variable, there 
# should be a lot less hours in this combined table, but it should be fine for smoothness of the chart as it understands
# that dates that aren't in the table still exist and need to be noted as like none.

TrafficAndWeather <- left_join(
  CafHourlyTotal,
  NOAAWeatherUseAgg,
  by = c("Datetime" = "hour")
)

# Coming back to this after a good bit but I realized Caf has like 3 months weather doesn't, have to remove those records.
TrafficAndWeather <- TrafficAndWeather %>%
  filter(!is.na(Temperature))

# LM Model also breaks with NAs in spots where None or NoEvent would work
TrafficAndWeather <- TrafficAndWeather %>%
  mutate(across(where(is.character), ~ .x %>%
                  na_if("Not Reported") %>%
                  replace_na("None")
  ))

# Seeing how sales are spread across days of the week, plots aren't staying high and dip constantly so that seems like the pattern.
TrafficAndWeather$Day <- factor(TrafficAndWeather$Day, # Factoring days of the week so they show in the week order rather than alphabetical.
                                levels = c("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"))

# Including whether a day is a weekend or weekday lets us filter between them
TrafficAndWeather <- TrafficAndWeather %>%
  mutate(
    DayType = ifelse(Day %in% c("Saturday", "Sunday"), "Weekend", "Weekday")
  )
# Useful variable to hourly plotting
TrafficAndWeather <- TrafficAndWeather %>%
  mutate(
    HourOfDay = hour(Datetime)
  )

# LM Model can't read POSIXct so adding a basic y-m-d date variable.
TrafficAndWeather <- TrafficAndWeather %>%
  mutate(
    Date = as.Date(Datetime)
  )

# Factoring character variables cause a lot of them are scales

table(TrafficAndWeather$PrecipitationType)

TrafficAndWeather <- TrafficAndWeather %>%
  mutate(
    PrecipitationIntensity = factor(PrecipitationIntensity, levels = c("None", "Low", "Moderate"), ordered = TRUE),
    PrecipitationModifier = as.factor(PrecipitationModifier),
    PrecipitationType = factor(PrecipitationType, levels = c("None", "Unknown", "Drizzle", "Rain", "Snow"), ordered = FALSE),
    PrecipitationObscuration = factor(PrecipitationObscuration, levels = c("None", "Mist", "Haze", "Fog"), ordered = TRUE),
    PrecipitationCombination = as.factor(PrecipitationCombination),
    Semester = as.factor(Semester),
    WindType = as.factor(WindType),
    DayType = as.factor(DayType),
    HourOfDay = as.factor(HourOfDay) # the hour of the day shouldn't be though of as a number but being able to focus on hours individually so...
  )

# So now that we've got the entire table, we can try and do some plotting to see things related to cafeteria traffic,
# dates, semester, day of the week, and weather items. 15K plot points does make scatter plots... messy.

# Plotting basic things just to get an idea of what I should see in the next graphs
ggplot(TrafficAndWeather, aes(x = Datetime, y = Sales)) +
  geom_line(color = "blue", size = 1) +
  labs(
    title = "Cafeteria Traffic Over Time",
    x = "Date",
    y = "Cafeteria Sales"
  )


ggplot(TrafficAndWeather, aes(x = Day, y = Sales, fill = Day)) +
  geom_boxplot() +
  labs(
    title = "Sales by Day of the Week",
    x = "Day of Week",
    y = "Sales"
  ) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1)
  )

# Sales by Seasonality Averaged over years
ggplot(TrafficAndWeather, aes(x = tempdate, y = Sales, group = 1)) +
  stat_summary(fun = mean, geom = "line", color = "purple") +
  scale_x_discrete(breaks = format(seq(as.Date("2020-01-01"), as.Date("2020-12-01"), by = "month"), "%m-%d")) +
  labs(x = "Month", y = "Average Sales", title = "Average Sales By Day Across Years (Seasonality)") +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1)
  )

# Scatter plots with 15K points aren't really showing anything so may wanna do whisker plots or something else.
ggplot(TrafficAndWeather, aes(x = Temperature, y = Sales)) +
  geom_point(alpha = 0.05) +
  geom_smooth(method = "lm", se = TRUE, color = "blue") +
  labs(
    title = "Effect of Temperature on Traffic",
    x = "Temperature (C)",
    y = "Traffic Count"
  ) +
  theme_minimal()

# Trying a 2D Density plot
ggplot(TrafficAndWeather, aes(x = Temperature, y = Sales)) +
  stat_density_2d(aes(fill = ..level..), geom = "polygon") +
  scale_fill_viridis_c() +
  labs(title = "Traffic vs Temperature (2D Density)", x = "Temperature", y = "Traffic Count") +
  theme_minimal()

# I think that changing some of the variables for other plots and algorithms messed this one up.
TrafficAndWeather %>%
  group_by(DayType, HourOfDay) %>%
  summarize(AvgSales = mean(Sales)) %>%
  ggplot(aes(x = HourOfDay, y = AvgSales, color = DayType)) +
  geom_line(size = 1.2) +
  scale_x_continuous(
    breaks = seq(6, 22, by = 1)
  )
  labs(title = "Average Hourly Traffic: Weekday vs Weekend", x = "Hour of Day", y = "Average Sales") +
  theme_minimal()
  
# Wanna try some real basic prediction algorithms to start, so Linear Regression seems vary basic for it.

# There are a few rows that are rare but important to know, like precipitationtype being snow, so dummy rows ensure it can "know" about them.
RareRows <- data.frame(
  X = 0,
  Datetime = as.POSIXct("2021-01-13 15:00:00"),
  Sales = mean(TrafficAndWeather$Sales),
  Day = as.factor("Wednesday"),
  tempdate = "01-05",
  Semester = as.factor("Spring"),
  PrecipitationDepth = mean(TrafficAndWeather$PrecipitationDepth),
  PrecipitationIntensity = as.factor("Low"),
  PrecipitationModifier = as.factor("None"),
  PrecipitationType = as.factor(c("Drizzle","Snow")),
  PrecipitationObscuration = as.factor("None"),
  PrecipitationCombination = as.factor("None"),
  WindType = as.factor("Normal"),
  WindSpeed = 0,
  AutomatedReport = 0,
  DewPoint = 0,
  Temperature = 0,
  WindGust = 0,
  DayType = as.factor("Weekend"),
  HourOfDay = as.factor(15),
  Date = as.Date("2021-01-13")
)

RareRows <- RareRows %>%
  mutate(
    PrecipitationIntensity = factor(PrecipitationIntensity, levels = c("None", "Low", "Moderate"), ordered = TRUE),
    PrecipitationModifier = as.factor(PrecipitationModifier),
    PrecipitationType = factor(PrecipitationType, levels = c("None", "Unknown", "Drizzle", "Rain", "Snow"), ordered = FALSE),
    PrecipitationObscuration = factor(PrecipitationObscuration, levels = c("None", "Mist", "Haze", "Fog"), ordered = TRUE),
    PrecipitationCombination = as.factor(PrecipitationCombination),
    Semester = as.factor(Semester),
    WindType = as.factor(WindType),
    DayType = as.factor(DayType),
    HourOfDay = as.factor(HourOfDay) # the hour of the day shouldn't be though of as a number but being able to focus on hours individually so...
  )

TAWTrain <- bind_rows(TAWTrain, RareRows)
TrafficAndWeather <- bind_rows(TrafficAndWeather, RareRows)

summary(TrafficAndWeather)

# Splitting into train/test data randomly
set.seed(8214)
split <- sample.split(TrafficAndWeather$Sales, SplitRatio = 0.7)
  
TAWTrain <- subset(TrafficAndWeather, split == TRUE)
TAWTest <- subset(TrafficAndWeather, split == FALSE)

summary(TAWTrain)
summary(TAWTest)

  
# Fit model and make predictions
LMModel <- lm(Sales ~ Date + Day + Semester + PrecipitationDepth + PrecipitationIntensity +
                      PrecipitationType + PrecipitationObscuration + WindType + WindSpeed +
                      DewPoint + Temperature + WindGust + DayType + HourOfDay,
              data = TAWTrain)
  
summary(LMModel)
  
predict <- predict(LMModel, newdata = TAWTest)
summary(predict)

rmse <- sqrt(mean((predict - TAWTest$Sales)^2)) # Root mean squared error
mae <- mean(abs(predict - TAWTest$Sales)) # Mean Absolute Error
rmse
mae

# Plot to show how well linear regression did
results <- TAWTest %>%
  mutate(Predicted = predict)

ggplot(results, aes(x = Sales, y = Predicted)) +
  geom_point(alpha = 0.1) +
  geom_abline(slope = 1, intercept = 0, color = "green", size = 2) +
  labs(x = "Actual Sales", y = "Predicted Sales",
       title = "Predicted vs Actual Sales") +
  theme_minimal()

# Linear regression did fairly poorly so I want to step just a bit up to Lasso Regression
LassoTrainX <- data.matrix(TAWTrain[, c("Date", "Day", "Semester", "PrecipitationDepth", "PrecipitationIntensity",
                                        "PrecipitationType", "PrecipitationObscuration", "WindType", "WindSpeed",
                                        "DewPoint", "Temperature", "WindGust", "DayType", "HourOfDay")])
LassoTrainY <- TAWTrain$Sales

LassoTestX <- data.matrix(TAWTest[, c("Date", "Day", "Semester", "PrecipitationDepth", "PrecipitationIntensity",
                                       "PrecipitationType", "PrecipitationObscuration", "WindType", "WindSpeed",
                                       "DewPoint", "Temperature", "WindGust", "DayType", "HourOfDay")])
LassoTestY <- TAWTest$Sales

cv_model <- cv.glmnet(LassoTrainX, LassoTrainY, alpha = 1)
Best <- cv_model$lambda.min
Best

LassoTrain <- glmnet(LassoTrainX, LassoTrainY, alpha = 1, lambda = Best)
coef(LassoTrain)
LassoPredict <- predict(LassoTrain, s = Best, newx = LassoTestX)

Lassormse <- sqrt(mean((LassoPredict - LassoTestY)^2)) # Root mean squared error
Lassomae <- mean(abs(LassoPredict - LassoTestY)) # Mean Absolute Error
Lassormse
Lassomae

# Well it did worse than basic linear regression, something to look into later but for now this is just baseline testing.
