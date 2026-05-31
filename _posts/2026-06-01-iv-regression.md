---
layout: post
title:  "IV Regression in Practice: A Worked Example and Code"
#categories: econometrics
---

Instrumental-variables (IV) regression is the applied economist's standard tool
for estimating a causal effect when a regressor is **endogenous** — correlated
with the error term — so that ordinary least squares (OLS) is biased. A
[companion post]({% post_url 2026-05-30-instrumental-variables %}) develops the
theory: relevance, the exclusion restriction, two-stage least squares (2SLS),
and the Local Average Treatment Effect. This post is the hands-on counterpart. It
walks through *running* an IV regression end to end — building the first stage,
reading the diagnostics, and writing the code — using a single running example.

## The problem, in one equation

We want the causal effect of schooling on wages:

$$
\log(\text{wage}_i) = \beta_0 + \beta_1\,\text{educ}_i + \mathbf{x}_i'\boldsymbol{\gamma} + u_i.
$$

The trouble is that $\text{educ}_i$ is a *choice*. Unobserved ability, family
background, and motivation all raise both schooling and wages, so they sit inside
$u_i$ and correlate with $\text{educ}_i$. The OLS slope therefore mixes the true
return to education with an ability premium:

$$
\operatorname{plim}\,\hat{\beta}_1^{OLS}
= \beta_1 + \frac{\operatorname{Cov}(\text{educ}_i, u_i)}{\operatorname{Var}(\text{educ}_i)} \;\neq\; \beta_1 .
$$

We cannot fix this by adding controls, because ability is unobserved. IV
sidesteps it by finding variation in schooling that is unrelated to ability.

## Choosing an instrument

We need a variable $z_i$ that **moves schooling** but has **no direct channel to
wages** except through schooling. A classic choice is **proximity to a college**:
growing up near a four-year college lowers the cost of attending and raises
years of education (Card, 1995). The identifying argument is that, conditional on
region and family controls, living near a college does not directly pay a wage
premium — it only matters because it changes how much education you get.

The two requirements map onto two checks:

- **Relevance** — $\operatorname{Cov}(z_i,\text{educ}_i)\neq 0$. *Testable*, and
  we test it hard (see the first-stage F below).
- **Exclusion** — $\operatorname{Cov}(z_i,u_i)=0$. *Not* testable in a
  just-identified model; it must be argued from economics. (Does proximity proxy
  for urban labor markets? That is the standard critique, and why we control for
  region and urban status.)

## Step 1: the first stage

IV regression is, mechanically, two regressions. The **first stage** regresses
the endogenous variable on the instrument and all exogenous controls:

$$
\text{educ}_i = \pi_0 + \pi_1\,\text{near}_i + \mathbf{x}_i'\boldsymbol{\delta} + v_i .
$$

This stage is where you earn the reader's trust. Two things to report:

1. **The sign and size of $\hat{\pi}_1$** — does proximity move schooling in the
   expected direction, by a plausible magnitude (say, +0.3 years)?
2. **The first-stage F-statistic** on the excluded instrument. The rule of thumb
   is

$$
F > 10
$$

for a single endogenous regressor. Below that the instrument is **weak**:
the 2SLS variance explodes and the estimator is biased back toward OLS. A
significant *t*-stat is not enough — weak-instrument bias can be severe even at
conventional significance.

## Step 2: the second stage

The **second stage** replaces the endogenous regressor with its first-stage
fitted value $\widehat{\text{educ}}_i$ — the part of schooling driven only by the
instrument — and regresses wages on it:

$$
\log(\text{wage}_i) = \beta_0 + \beta_1\,\widehat{\text{educ}}_i + \mathbf{x}_i'\boldsymbol{\gamma} + \varepsilon_i .
$$

Because $\widehat{\text{educ}}_i$ is, by construction, uncorrelated with $u_i$,
the slope $\hat{\beta}_1$ is consistent for the causal return to schooling. With
one instrument for one regressor the whole procedure collapses to a memorable
ratio,

$$
\hat{\beta}_1^{IV} = \frac{\operatorname{Cov}(z_i,\log\text{wage}_i)}{\operatorname{Cov}(z_i,\text{educ}_i)},
$$

the instrument's effect on the outcome divided by its effect on the regressor.

**A critical warning:** never run these two regressions by hand to get your final
answer. The hand-rolled second stage produces *wrong standard errors*, because it
treats $\widehat{\text{educ}}_i$ as known data rather than an estimated quantity.
Always use a dedicated IV command, which corrects the variance automatically.

## Reading the results

Empirically, IV returns to schooling typically come out **larger** than OLS — in
Card's data, around 13% per year versus 7% from OLS. That is initially
surprising: if ability biases OLS *upward*, shouldn't removing it lower the
estimate? Two explanations reconcile it. First, **measurement error** in
self-reported schooling biases OLS toward zero, and IV undoes that attenuation.
Second, and more deeply, IV estimates a **Local Average Treatment Effect**: the
return for *compliers* — people induced into more schooling precisely because a
college was nearby. These are disproportionately individuals from
credit-constrained backgrounds, whose marginal return to education is plausibly
high. The IV number is causal, but it is *local* to that group; always ask
*whose* return your instrument identifies before generalizing.

## Diagnostics checklist

A credible IV regression reports more than a coefficient:

- **First-stage F** — is the instrument strong ($F>10$)?
- **OLS vs. IV comparison** — how far apart are they, and does the gap match your
  story about the direction of bias?
- **Over-identification (Sargan–Hansen J) test** — only if you have *more*
  instruments than endogenous regressors. A small *p*-value flags that at least
  one instrument is invalid. It cannot run, and cannot reassure you, in the
  just-identified case.
- **Robust/clustered standard errors** — at the level treatment varies across.

## Stata and R code

```stata
* --- IV / 2SLS: return to schooling, college proximity as instrument ---
* lwage = log wage ; educ = years of schooling (endogenous)
* near  = grew up near a 4-year college (instrument)
* exper, expersq, black, south, smsa = exogenous controls

* OLS benchmark (biased, but the reference point)
regress lwage educ exper expersq black south smsa, robust

* 2SLS: endogenous(instrument) written in parentheses
ivregress 2sls lwage exper expersq black south smsa (educ = near), robust

* First-stage strength: the F on the excluded instrument (want F > 10)
estat firststage

* Endogeneity test: is educ actually endogenous? (Durbin-Wu-Hausman)
estat endogenous
```

```r
# --- Same IV regression in R with the AER package ---
library(AER)

# formula: outcome ~ controls + endog | controls + instrument
iv <- ivreg(lwage ~ educ + exper + expersq + black + south + smsa |
              near + exper + expersq + black + south + smsa,
            data = card)

# diagnostics = TRUE prints the weak-instrument (first-stage F),
# Wu-Hausman (endogeneity), and Sargan (overid) tests in one shot
summary(iv, vcov = sandwich, diagnostics = TRUE)
```

The key syntax point in both languages is the **second list**: everything to the
right of the `|` in R, or inside `(educ = near)` in Stata, declares which
variable is endogenous and what instruments it. Note that the exogenous controls
(`exper`, `black`, …) appear on *both* sides — they instrument for themselves.

## Takeaways

IV regression converts an untestable correlation problem into a research design.
The workflow is always the same: argue **relevance** and the **exclusion
restriction** from economics, build the **first stage** and check its
**F-statistic**, let the software run the **second stage** with correct standard
errors, and interpret the estimate as a **local** effect for the compliers your
instrument moves. The algebra is mechanical; the credibility lives entirely in
the economics of the instrument.
