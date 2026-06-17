---
layout: post
title:  "Regression Discontinuity: Method, Theory, Practice, and Code"
#categories: econometrics
---

Regression discontinuity design (RDD) estimates causal effects when treatment is assigned by whether an observed variable crosses a known cutoff. The method compares units just below and just above the threshold. If units cannot precisely manipulate their position around the cutoff, those two groups should be similar except for treatment status.

A common example is a scholarship awarded to students whose entrance-exam score is at least 80. Students who score 79 and 81 are likely comparable, but only the second group becomes eligible. RDD uses this local comparison to estimate the effect of the scholarship for students near the cutoff.

## The core idea

Let \(X_i\) be the running variable, such as a test score, income level, age, vote share, or population size. Let \(c\) be the cutoff. In a sharp design, treatment is assigned by

$$
D_i = 1(X_i \geq c),
$$

where \(D_i = 1\) means unit \(i\) receives the treatment.

The observed outcome is

$$
Y_i = D_iY_i(1) + (1-D_i)Y_i(0),
$$

where \(Y_i(1)\) is the potential outcome under treatment and \(Y_i(0)\) is the potential outcome without treatment. RDD compares the conditional expectation of the outcome just to the right and just to the left of the cutoff:

$$
\tau_{RDD}
=
\lim_{x \downarrow c} E[Y_i \mid X_i=x]
-
\lim_{x \uparrow c} E[Y_i \mid X_i=x].
$$

The jump at the cutoff is interpreted as the causal effect of treatment for units close to the threshold.

## Sharp and fuzzy RDD

In a **sharp RDD**, treatment status changes deterministically at the cutoff:

$$
D_i = 1(X_i \geq c).
$$

Everyone above the cutoff receives treatment, and everyone below it does not.

In a **fuzzy RDD**, the cutoff changes the probability of treatment but does not perfectly determine treatment. For example, students above a score cutoff may become eligible for a scholarship, but some do not claim it. The fuzzy RDD estimand is

$$
\tau_{FRD}
=
\frac{
\lim_{x \downarrow c} E[Y_i \mid X_i=x]
-
\lim_{x \uparrow c} E[Y_i \mid X_i=x]
}{
\lim_{x \downarrow c} E[D_i \mid X_i=x]
-
\lim_{x \uparrow c} E[D_i \mid X_i=x]
}.
$$

This is a local instrumental-variables estimate. Crossing the cutoff acts as an instrument for actual treatment receipt.

## Identification

The key assumption is **continuity**. In the absence of treatment, expected potential outcomes should move smoothly through the cutoff:

$$
\lim_{x \downarrow c} E[Y_i(0) \mid X_i=x]
=
\lim_{x \uparrow c} E[Y_i(0) \mid X_i=x].
$$

For a sharp design, the same smoothness condition is also imposed on \(E[Y_i(1) \mid X_i=x]\). The intuition is direct: nothing other than treatment should jump exactly at the cutoff.

This assumption is most credible when units cannot precisely manipulate the running variable. If students can retake an exam until they barely pass, or firms can choose reported revenue to fall just below a tax threshold, units just above and below the cutoff may no longer be comparable.

## The estimating equation

A basic local-linear RDD model is

$$
Y_i =
\alpha
+ \tau D_i
+ \beta_1(X_i-c)
+ \beta_2D_i(X_i-c)
+ u_i.
$$

The variable \(X_i-c\) centers the running variable at the cutoff. The coefficient \(\tau\) estimates the discontinuity at the cutoff. The interaction term lets the slope differ on the two sides of the threshold.

RDD is usually estimated locally: the researcher uses observations within a bandwidth around the cutoff. A narrow bandwidth compares more similar units but uses less data. A wide bandwidth uses more data but may compare units that are no longer close enough to be credible controls for each other.

## Practical checklist

A credible RDD should show the design, not only report the coefficient.

First, plot the data. The RD plot should show the conditional mean of the outcome on both sides of the cutoff and the fitted lines used for estimation.

Second, test for manipulation of the running variable. There should not be unusual bunching just above or below the cutoff.

Third, check that predetermined covariates do not jump at the cutoff. Age, gender, pre-treatment income, lagged outcomes, and other baseline characteristics should be smooth through the threshold.

Fourth, report sensitivity to bandwidth choice and polynomial order. Local-linear estimates with data-driven bandwidths are the standard starting point. High-order global polynomials are fragile and should not be the main specification.

## Example: scholarship eligibility

Suppose a university gives a scholarship to students with entrance-exam scores of at least 80. The outcome is first-year GPA. The running variable is entrance-exam score, \(X_i\). The cutoff is 80. Scholarship eligibility is

$$
D_i = 1(X_i \geq 80).
$$

The RDD question is simple: do students just above 80 have higher GPAs than students just below 80?

The estimate is local. It applies to students near the score of 80, not necessarily to students who scored much lower or much higher.

## Stata example

The `rdrobust` and `rddensity` packages are standard tools for applied RDD work in Stata.

```stata
* Install once if needed
ssc install rdrobust, replace
ssc install rddensity, replace

* Example variables:
* gpa            = first-year GPA
* score          = entrance exam score
* female         = gender indicator
* age            = student age
* highschool_gpa = pre-treatment GPA

gen running = score - 80
gen eligible = score >= 80

* RD plot
rdplot gpa score, c(80)

* Sharp RDD with data-driven bandwidth
rdrobust gpa score, c(80)

* Add predetermined covariates
rdrobust gpa score, c(80) covs(female age highschool_gpa)

* Manipulation test for the running variable
rddensity score, c(80)

* Covariate balance checks
rdrobust female score, c(80)
rdrobust age score, c(80)
rdrobust highschool_gpa score, c(80)

* Simple local-linear regression within a chosen bandwidth
gen in_bw = abs(running) <= 10

reg gpa eligible c.running c.running#i.eligible if in_bw, robust
```

If `rdrobust` reports an estimate of 0.20, the interpretation is that scholarship eligibility raises first-year GPA by about 0.20 points for students near the cutoff.

## R example

The same design can be estimated in R using `rdrobust` and `rddensity`.

```r
# Install once if needed
# install.packages(c("rdrobust", "rddensity"))

library(rdrobust)
library(rddensity)

# Example variables:
# df$gpa            = first-year GPA
# df$score          = entrance exam score
# df$female         = gender indicator
# df$age            = student age
# df$highschool_gpa = pre-treatment GPA

df$running <- df$score - 80
df$eligible <- as.integer(df$score >= 80)

# RD plot
rdplot(y = df$gpa, x = df$score, c = 80)

# Sharp RDD with data-driven bandwidth
rdrobust(y = df$gpa, x = df$score, c = 80)

# Add predetermined covariates
covs <- cbind(df$female, df$age, df$highschool_gpa)
rdrobust(y = df$gpa, x = df$score, c = 80, covs = covs)

# Manipulation test
density_test <- rddensity(X = df$score, c = 80)
summary(density_test)

# Covariate balance checks
rdrobust(y = df$female, x = df$score, c = 80)
rdrobust(y = df$age, x = df$score, c = 80)
rdrobust(y = df$highschool_gpa, x = df$score, c = 80)

# Simple local-linear regression within a chosen bandwidth
df_bw <- subset(df, abs(running) <= 10)

summary(lm(
  gpa ~ eligible + running + eligible:running,
  data = df_bw
))
```

## Fuzzy RDD

If crossing the cutoff affects treatment take-up but does not perfectly determine treatment, use fuzzy RDD. Suppose `treatment` records whether a student actually received the scholarship.

In Stata:

```stata
rdrobust gpa score, c(80) fuzzy(treatment)
```

In R:

```r
rdrobust(y = df$gpa, x = df$score, c = 80, fuzzy = df$treatment)
```

The fuzzy estimate is the effect of receiving the scholarship for students whose treatment status changes because of the cutoff.

## Common mistakes

Do not treat RDD as a comparison between all treated and untreated units. RDD estimates a local effect at the cutoff.

Do not use high-order global polynomials as the main design. They can create artificial jumps and unstable estimates.

Do not ignore manipulation. If units sort around the cutoff, the local comparison may fail.

Do not control for post-treatment variables. Controls should be predetermined, not outcomes of treatment.

Do not report the coefficient without the graph. In RDD, visual evidence is part of the research design.

## Conclusion

Regression discontinuity is powerful because it turns a policy rule into a local experiment. When treatment changes at a known cutoff and units cannot precisely manipulate the running variable, observations close to the threshold provide a credible comparison.

The method works best when the institutional rule is clear, the cutoff is meaningful, the running variable is measured accurately, and the evidence shows no manipulation or covariate jumps. A good RDD application should include the theory, the institutional setting, the RD plot, manipulation checks, covariate balance tests, bandwidth sensitivity, and clear replication code.
