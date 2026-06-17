---
layout: post
title: "Spatial Econometrics: Methods, Theory, Practice, and Code"
author: hengky
date: 2022-11-14 11:57:25
#categories: econometrics
---

Spatial econometrics studies data in which location matters. Outcomes in one place often depend on outcomes, policies, or shocks in nearby places. House prices in one neighborhood respond to amenities in neighboring neighborhoods. Regional unemployment may spill across commuting zones. Local public spending may be correlated because districts learn from, compete with, or imitate nearby districts.

Ordinary least squares can miss these links. If nearby observations are correlated, the usual independence assumption fails. If the outcome in one place directly affects outcomes in nearby places, a standard regression also gives the wrong interpretation of the coefficients. Spatial econometrics gives us tools to model these patterns explicitly.

## Spatial dependence

Spatial dependence means observations close to each other are statistically related. This dependence can appear in the outcome, the regressors, or the unobserved error.

The usual cross-sectional regression is

$$
y_i = \alpha + \mathbf{x}_i'\boldsymbol{\beta} + u_i,
$$

where \(y_i\) is the outcome in region \(i\), \(\mathbf{x}_i\) is a vector of covariates, and \(u_i\) is the error term. OLS is built for settings in which the error for one region is independent of the error for another region after conditioning on covariates.

Spatial data often violate this assumption. A flood, new road, school reform, or local labor-market shock can affect several neighboring areas at once. People, firms, commuters, and information move across administrative borders.

## The spatial weights matrix

Spatial econometrics begins with a spatial weights matrix, usually written as \(W\). The element \(w_{ij}\) describes whether and how much region \(j\) is connected to region \(i\). The diagonal elements are usually zero because a region is not treated as its own neighbor:

$$
w_{ii}=0.
$$

There are several common ways to define \(W\).

- **Contiguity weights**: \(w_{ij}=1\) if two regions share a border, and \(0\) otherwise.
- **Distance weights**: nearby regions receive larger weights than distant regions.
- **K-nearest-neighbor weights**: each region is connected to its \(k\) closest neighbors.
- **Economic-distance weights**: regions are connected by commuting flows, trade flows, migration, or transport links.

Researchers often row-standardize \(W\), so each row sums to one. Then \(W\mathbf{y}\) is the average outcome among a region's neighbors.

The choice of \(W\) is part of the research design. A contiguity matrix may fit disease spread or land-use spillovers. A commuting-flow matrix may fit labor-market outcomes better. The weights should match the mechanism.

## Exploratory spatial analysis

Before estimating a spatial model, inspect the data. A map can reveal clusters, outliers, and missing values. Moran's I gives a formal test of spatial autocorrelation:

$$
I =
\frac{n}{S_0}
\frac{\sum_i \sum_j w_{ij}(y_i-\bar{y})(y_j-\bar{y})}
{\sum_i (y_i-\bar{y})^2},
$$

where \(n\) is the number of regions and \(S_0=\sum_i\sum_jw_{ij}\). Positive Moran's I means nearby regions tend to have similar values. Negative Moran's I means neighboring regions tend to have dissimilar values.

Moran's I is descriptive. It does not prove spillovers. Spatial clustering can reflect true interaction, omitted regional characteristics, common shocks, or sorting.

## The spatial lag model

The spatial lag model, also called the spatial autoregressive model, allows the outcome in one region to depend on outcomes in neighboring regions:

$$
\mathbf{y}
=
\rho W\mathbf{y}
+ X\boldsymbol{\beta}
+ \boldsymbol{\varepsilon}.
$$

Here, \(W\mathbf{y}\) is the spatially lagged outcome, \(\rho\) measures outcome dependence across neighboring places, \(X\) is the matrix of covariates, and \(\boldsymbol{\varepsilon}\) is the error vector.

This model is useful when the outcome itself spills over. For example, employment growth in one district may affect neighboring districts through commuting, input-output links, or local demand.

The coefficient \(\rho\) is not estimated by simply adding \(W\mathbf{y}\) to OLS. The spatially lagged outcome is endogenous because \(\mathbf{y}\) appears on both sides of the equation. Maximum likelihood, generalized spatial two-stage least squares, or related estimators are used instead.

## The spatial error model

The spatial error model allows unobserved shocks to be spatially correlated:

$$
\mathbf{y}
=
X\boldsymbol{\beta}
+ \mathbf{u},
$$

$$
\mathbf{u}
=
\lambda W\mathbf{u}
+ \boldsymbol{\varepsilon}.
$$

The parameter \(\lambda\) measures spatial dependence in the unobserved error. This model is useful when spatial correlation comes from omitted variables, measurement error, or common shocks rather than direct outcome spillovers.

For example, suppose we regress district test scores on school spending. If unobserved teacher quality, local governance, or parental education is spatially clustered, the residuals may be spatially correlated. A spatial error model addresses that pattern in the disturbance term.

## The spatial Durbin model

The spatial Durbin model includes both the spatially lagged outcome and spatially lagged covariates:

$$
\mathbf{y}
=
\rho W\mathbf{y}
+ X\boldsymbol{\beta}
+ WX\boldsymbol{\theta}
+ \boldsymbol{\varepsilon}.
$$

The term \(WX\) contains neighbors' characteristics. This matters when covariates in nearby regions affect the outcome in region \(i\). For example, a district's employment may depend on its own infrastructure and on infrastructure in nearby districts.

The spatial Durbin model is often a good starting point because it nests several simpler models. If \(\boldsymbol{\theta}=0\), it becomes a spatial lag model. If restrictions link \(\boldsymbol{\theta}\), \(\rho\), and \(\boldsymbol{\beta}\), it can imply a spatial error structure.

## Interpreting spatial coefficients

Spatial models require care because a change in one region can affect many regions. In the spatial lag and spatial Durbin models, the reduced form is

$$
\mathbf{y}
=
(I-\rho W)^{-1}(X\boldsymbol{\beta}+WX\boldsymbol{\theta}+\boldsymbol{\varepsilon}).
$$

The matrix \((I-\rho W)^{-1}\) creates feedback effects. If region \(i\) changes a policy, the change can affect region \(j\), and region \(j\)'s response can feed back into region \(i\).

For this reason, applied papers usually report three effects:

- **Direct effect**: the effect of changing \(x_i\) on \(y_i\).
- **Indirect effect**: the spillover effect on other regions.
- **Total effect**: the sum of direct and indirect effects.

Do not interpret \(\boldsymbol{\beta}\) from a spatial lag or Durbin model as if it were an OLS coefficient. The marginal effects depend on the spatial feedback structure.

## Choosing a model

The model should follow the economic mechanism.

Use a spatial lag model when the outcome in one place plausibly affects outcomes in nearby places. Examples include house prices, disease spread, commuting-zone employment, and local tax competition.

Use a spatial error model when spatial dependence likely comes from omitted shocks or unobserved regional characteristics. This model is often a correction for spatially correlated disturbances.

Use a spatial Durbin model when both own-region covariates and neighbors' covariates matter. This is common in regional growth, infrastructure, public finance, and environmental applications.

Use a spatial panel model when the same regions are observed over time. Region fixed effects can absorb time-invariant geography, and time fixed effects can absorb national shocks.

## Practical workflow

A good spatial econometrics workflow has six steps.

First, define the unit of observation. Be clear whether the data are districts, municipalities, provinces, census tracts, or countries.

Second, build the spatial weights matrix. Explain whether neighbors are defined by borders, distance, nearest neighbors, commuting flows, or another economic link.

Third, map the outcome and main covariates. Spatial mistakes are easier to see on a map than in a table.

Fourth, test for spatial autocorrelation using Moran's I for the outcome and OLS residuals.

Fifth, estimate a model that matches the mechanism: spatial lag, spatial error, spatial Durbin, or spatial panel.

Sixth, report direct, indirect, and total effects when the model has spatial feedback.

## Example: infrastructure and regional growth

Suppose we study whether public infrastructure raises district economic growth. The outcome is annual GDP growth. The main regressor is infrastructure spending per capita. Controls include education, population density, and initial income.

A standard regression estimates whether a district with higher infrastructure spending grows faster:

$$
growth_i
=
\alpha
+ \beta infrastructure_i
+ \mathbf{x}_i'\boldsymbol{\gamma}
+ u_i.
$$

But infrastructure may spill over across borders. A road built in one district can reduce transport costs for neighboring districts. In that case, the spatial Durbin model is more informative:

$$
\mathbf{growth}
=
\rho W\mathbf{growth}
+ infrastructure\beta
+ W infrastructure\theta
+ X\boldsymbol{\gamma}
+ WX\boldsymbol{\delta}
+ \boldsymbol{\varepsilon}.
$$

The direct effect measures the effect of a district's own infrastructure spending on its own growth. The indirect effect measures the spillover from one district's infrastructure spending to other districts.

## Stata example

Stata has built-in commands for spatial data. The exact setup depends on whether the geometry comes from a shapefile or the dataset is already linked to spatial identifiers.

```stata
* Example variables:
* growth      = district GDP growth
* infra_pc    = infrastructure spending per capita
* education   = average years of schooling
* pop_density = population density
* income0     = initial income

* If starting from a shapefile, convert it first
spshape2dta "districts.shp", replace

* Load the attribute data matched to the shapefile ID
use "districts.dta", clear

* Declare spatial data
spset _ID

* Create a row-standardized contiguity matrix
spmatrix create contiguity W, normalize(row)
spmatrix summarize W

* Baseline OLS
reg growth infra_pc education pop_density income0, robust

* Moran test for spatial correlation in OLS residuals
estat moran, errorlag(W)

* Spatial lag model
spregress growth infra_pc education pop_density income0, ///
    gs2sls dvarlag(W)
estat impact

* Spatial error model
spregress growth infra_pc education pop_density income0, ///
    gs2sls errorlag(W)

* Spatial Durbin model
spregress growth infra_pc education pop_density income0, ///
    gs2sls dvarlag(W) ivarlag(W: infra_pc education pop_density income0)
estat impact
```

The `estat impact` command reports direct, indirect, and total effects after models with spatial feedback. Those effects are usually more meaningful than the raw coefficient on `infra_pc`.

For panel data, the setup is similar, but the data must have both spatial and time identifiers:

```stata
use "district_panel.dta", clear

spset district_id
xtset district_id year

spmatrix create contiguity W, normalize(row)

spxtregress growth infra_pc education pop_density income0 i.year, ///
    fe dvarlag(W)
estat impact
```

## R example

In R, the common workflow uses `sf` for spatial data, `spdep` for weights and diagnostics, and `spatialreg` for spatial regression.

```r
# Install once if needed
# install.packages(c("sf", "spdep", "spatialreg", "splm", "plm"))

library(sf)
library(spdep)
library(spatialreg)

# Read district polygons with attributes
districts <- st_read("districts.gpkg")

# Example variables:
# growth      = district GDP growth
# infra_pc    = infrastructure spending per capita
# education   = average years of schooling
# pop_density = population density
# income0     = initial income

# Create queen-contiguity neighbors and row-standardized weights
nb <- poly2nb(districts, queen = TRUE)
lw <- nb2listw(nb, style = "W", zero.policy = TRUE)

# Moran's I for the outcome
moran.test(districts$growth, lw, zero.policy = TRUE)

# Baseline OLS
ols <- lm(
  growth ~ infra_pc + education + pop_density + income0,
  data = districts
)
summary(ols)

# Moran's I for OLS residuals
lm.morantest(ols, lw, zero.policy = TRUE)

# Spatial lag model
sar <- lagsarlm(
  growth ~ infra_pc + education + pop_density + income0,
  data = districts,
  listw = lw,
  zero.policy = TRUE
)
summary(sar)
impacts(sar, listw = lw, R = 1000)

# Spatial error model
sem <- errorsarlm(
  growth ~ infra_pc + education + pop_density + income0,
  data = districts,
  listw = lw,
  zero.policy = TRUE
)
summary(sem)

# Spatial Durbin model
sdm <- lagsarlm(
  growth ~ infra_pc + education + pop_density + income0,
  data = districts,
  listw = lw,
  type = "mixed",
  zero.policy = TRUE
)
summary(sdm)
impacts(sdm, listw = lw, R = 1000)
```

For panel data, `splm` estimates spatial panel models:

```r
library(plm)
library(splm)

# panel_df must be ordered consistently with the spatial weights matrix
panel_df <- pdata.frame(df, index = c("district_id", "year"))

sp_panel <- spml(
  growth ~ infra_pc + education + pop_density + income0,
  data = panel_df,
  listw = lw,
  model = "within",
  effect = "individual",
  lag = TRUE,
  spatial.error = "none"
)

summary(sp_panel)
```

The order of observations must match the order used to build the weights matrix. This is one of the most common sources of mistakes in spatial work.

## Common mistakes

Do not choose \(W\) mechanically. The weights matrix should follow the economic mechanism.

Do not interpret spatial lag coefficients as ordinary partial effects. Report direct, indirect, and total effects.

Do not ignore maps. Spatial outliers, islands, holes, and mismatched boundaries can drive results.

Do not treat spatial correlation as proof of spillovers. Clustering can come from common shocks, omitted variables, sorting, or measurement error.

Do not mix geographic units without care. Province-level variables merged into district-level data can create artificial correlation.

## Conclusion

Spatial econometrics is useful when economic behavior crosses borders. It helps distinguish own-region effects, neighbor effects, and spatially correlated shocks. The method is strongest when the weights matrix has a clear economic interpretation and the model matches the mechanism.

A good spatial econometrics article should explain the geography, define the weights matrix, show maps, test for spatial autocorrelation, estimate a model suited to the research question, and report spatial impacts rather than only raw coefficients. The goal is not to add a spatial term mechanically. The goal is to model the way places are connected.
