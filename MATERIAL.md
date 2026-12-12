# Course material: a summary of every lecture

The project follows the methods of the Data Science minor. The lectures themselves stay on one machine (`class_materials/`, never committed), so this file summarises them for everyone in the group.

**How to use it.** Before choosing a method (a cleaning rule, a test, a plot, a model), look here for what the course teaches. If a method is not in this file, say so before using it (see the table at the end).

**How it was made.** Summarised on 12 December 2026 from the text of the slides, notebooks, Word and Excel files (weeks 1–13 and the milestone documents). Pictures and charts inside slides could not be read, and the videos were not watched, so a topic shown only in an image may be missing. Lines starting with *For our project* are our reading, not the lecturers'.

---

## The course in one picture

The pipeline from the *Data Cleaning and Preparation* lecture, followed by the whole course:

**data gathering → data cleaning → data preparation (transformation) → feature selection → statistics → modelling and machine learning → visualisation, insights and analytics**

Cleaning plus preparation is called the **EDA pipeline**. Cleaning asks "is the data broken or wrong?"; preparation asks "is the data ready for the model?"

**Books** (Welcome lecture): *Data Science from Scratch* (Grus), the main book; *Practical Statistics for Data Scientists* (Bruce, Bruce & Gedeck), for statistics and EDA; *Python Machine Learning by Example* (Liu), for machine learning; *Forecasting: Principles and Practice* (Hyndman), for time series.

**Tools used in the course notebooks:** pandas, NumPy, Matplotlib, seaborn, scikit-learn, SciPy, Keras (neural networks only).

---

## Project milestones

### M0: the case
A pitch with three parts: **What**, **Why**, and the **Minimum Viable Product** (MVP).
- *Business case*: what value do you bring, and is it achievable? Think simple.
- *Data*: is it available and complete, where is it stored, does it answer the question, is extra data needed?
- *Model*: how does data become information? Sketch it; does it resemble a known model; how would a human do it by hand? Building blocks: group data, split groups, find outliers, find trends, find cycles.
- *MVP*: the bare minimum that still (barely) answers the research goal if things go wrong, and the threshold that counts as success.

The dataset list described Olist (dataset F) as a dataset "with a twist": products are hashed IDs, which makes interpretation harder. One of its suggested cases: classify the factors behind dissatisfied reviews (1–2 stars).

### M1: data storytelling and feature selection
Graded on four criteria, each Excellent / Good / Poor:
1. Is the presentation and the data aligned with the problem?
2. Are the visual aids and statistical properties relevant and convincing?
3. Is the dependent variable relevant to the problem? Is there a **causal correlation** between the dependent and the independent variables?
4. **Linearity is proven using graphs and figures.**

Peer review is logged in a table: feedback received, analysis, importance, priority, action taken. The example entry: "correlation done without prior linearity test", rated HIGH. The fix shown: run a linearity test; if it fails, transform (for example log(x)) and redo the correlation.

### M2: literature review and solution concept
Graded on: two or more relevant sources with an argument for how they relate to the problem; the algorithms and models in those sources explained; feasibility argued, with limits and gaps; a conceptual idea for tackling the problem.

The *background research* lecture gives the paper structure (abstract, introduction, background research, solution design, results / testing and validation, conclusion, future work, references; IMRaD) and a search method: pick sources and keywords, write search queries, filter to fewer than 50 articles, judge by title, then abstract, then introduction, narrow to fewer than 20, read them, categorise, write a paragraph per category. Questions to answer: is there a solution already, which algorithms did it use, what are its limits, where is the gap? "Do not reinvent the wheel." The example is a master's thesis on *Intelligence Amplification* (humans and intelligent agents deciding together), supervised by one of the course teachers.

---

## Lectures

### 01-1 Welcome to Data Science
Data science combines IT, mathematics (statistics) and domain knowledge. "The S in DS stands for Science. No magic here." Course structure, teachers, books (above), DataCamp licence.

### 01-2 Excel warm-up: linear regression and k-NN
Hands-on in Excel. Linear regression on small monthly cases (temperature vs sweater sales, rainfall vs umbrellas), including an example marked "WRONG!" next to the correct reading. k-NN step by step: choose K, compute the distance from the new point to every point (usually Euclidean), take the K nearest, majority vote. Built into a small Excel tool, then on the Iris data. The scikit-learn version is three lines (`KNeighborsClassifier`).

### 01-3 Jupyter workshop
Installing and launching Jupyter (Notebook or Lab). Two tracks: a **domain** track (Python just enough to read and tweak analysis code: variables, numbers vs strings, lists, indexing, slicing, with "predict, tweak, apply" exercises) and a **tech** track (Python syntax, functions, loops; pandas: load a CSV, min/max/mean/median; Matplotlib `pyplot`: lines, functions, styles, bar plots, subplots).

### 02 Statistics 1
- **Vocabulary**: observation (row) and variable (column); numerical vs categorical; discrete vs continuous; **feature** (model input) vs **target** (what is predicted).
- **Descriptive statistics**: centre (mean, median, mode), spread (range, variance, standard deviation, IQR), position (percentiles, quartiles). Use the **median for skewed data** or data with extreme values. The five-number summary and the boxplot; an outlier is beyond **1.5 × IQR** from the box. The notebooks' message: the same mean can hide very different distributions (two students, two restaurants).
- **Normal distribution and z-scores**: z = (x − mean) / sd; the 68–95–99.7 rule. A large z does not automatically mean an error. For skewed data use the IQR method instead of z.
- **Sampling and estimation**: population vs sample, parameter vs statistic, sampling variability and sampling error; **standard error** SE = s / √n (four times the data halves the SE); **95% CI = estimate ± 1.96 × SE**, which describes the reliability of the method, not a 95% chance for one interval. The central limit theorem (optional).
- **Sampling bias is worse than sampling error**: more data reduces random error but not bias (survivorship bias). Always ask where the data came from, who is represented and who is missing.
- **Lab, domain + tech**: data can load correctly and still be read wrongly (text summed as strings, Bronze < Silver < Gold unknown to the computer). Domain experts supply meaning, tech students supply code, and a configuration cell is the interface between them.

*For our project:* report a CI with every estimate; describe skewed features (price, freight, delivery days) with median and IQR.

### 03-1/2 Data cleaning and preparation
**Cleaning** (reactive: errors, noise, gaps):
- **Missing values**: why is it missing, and how much? Mechanisms: **MCAR** (depends on nothing; deleting causes no bias, only fewer rows), **MAR** (depends on other observed columns; use them: model-based imputation, kNN, multiple imputation), **MNAR** (depends on the missing value itself; naive imputation is biased; needs sensitivity analysis or modelling the missingness). Rule of thumb: **more than 60% missing → discard the feature; less than 10% → repair; in between it depends** on the feature's value and the repair effort. Fills: mean or median, mode for categories, forward/backward fill for time series, kNN, regression.
- **Outliers**: "a wrong entry (typo), or a real but rare event?" Find them with boxplots, scatter plots, IQR and z-score. Then truncate (drop), winsorize (cap) or keep (anomaly hunting). An outlier pulls a regression line.
- **Structural errors**: drop exact duplicates; strip whitespace; unify categories and typos.
- **Type casting**: text dates to datetimes, text numbers to floats.

**Preparation** (proactive: shape, scale, encoding):
- **Feature scaling**: min-max to [0, 1] (no distribution assumption; neural networks, distance-based models), z-score standardisation (linear and logistic regression, SVM), **robust scaling** with median and IQR (when outliers must stay).
- **Encoding**: one-hot for categories without order (drop one column to avoid the dummy-variable trap in linear models); ordinal for ordered categories (assumes equal steps); frequency encoding (tree models, many categories); target encoding (strong but leaks, so use the cross-validated version that leaves the row itself out); binary and hash encoding for very many categories.
- **Distribution transformation** for skewed data: log or log(x + 1) for strong right skew, square root for moderate skew, Box-Cox (finds the best power λ by maximum likelihood). Scaling changes the units, not the shape; transformation changes the shape.
- **Feature engineering**: datetime parts (hour, weekday, weekend, quarter, age), binning (lossy, but stabilises the signal), derived business flags.
- **Wrangling**: joins (inner, left, right, full) and reshaping (wide vs long; melt and pivot).
- Norms L1, L2, L∞ as the geometry behind normalisation and regularisation (Lasso, Ridge).
- **The golden rule against leakage: scaling parameters are computed on the training set only.** Scaling before the split leaks the test set into training.

**Exercises**: Excel files with a cleaning log, using the cycle **inspect → diagnose → decide → act → verify**; "unusual does not always mean wrong"; and an Airbnb notebook (drop columns with a justification, compare fill methods, one-hot vs ordinal encoding shown as the wrong choice).

*For our project:* this lecture is the frame of `reports/data_cleaning.html`; the MCAR/MAR/MNAR check is in its section 13 and `notebooks/missing_values.ipynb`.

### 03-3 Audit game
Teams decide whether a company's claim about a population mean ("drivers earn at least X") is LEGIT, FRAUD, or ABSTAIN, by buying samples that cost money. Uses sample means, sampling variability and confidence intervals, and trades the cost of more data against the risk of a wrong decision.

### 04-1/2 Data visualisation and storytelling
- **Data storytelling** = data + narrative + visuals, with a clear agenda and concrete takeaways (data: accurate, credible, relevant; narrative: context, structure, empathy; visuals: clear, simple, focused).
- **The arc of a data story: Exposition → Diagnosis → Recommendation.** In one line: **"X happened because Y, so do Z."** Steps to build it: identify the single most important insight, tune it to the audience, simplify, create.
- Know your audience: the narrative is not the methodology section.
- Design rules: clarity through simplicity; about seven pieces of information per page at most; remove everything that can go without losing information; consistent colour meanings; no 3D, no patterned fills, no pie with more than two slices, no clutter; one insight per graphic. Data visualisation is not data art.
- Colour: sequential, diverging, categorical, highlight; avoid red-green; must work in black and white.
- **Chart choice**: bars to compare categories (fewer than 15, **y-axis from zero**, horizontal labels); lines for trends over time (solid, no smoothing, markers); pie only for part-to-whole with fewer than 6 slices, usually a bar is better; **scatter plots for relationships** (direction, strength, shape, outliers, clusters); histograms for distributions (equal adjacent bins, no gaps).
- **Gestalt principles**: proximity, similarity, continuity, closure, figure/ground, common region, common fate, symmetry, emergence, Prägnanz.
- References: data.europa.eu visualisation guide, the FT *Visual Vocabulary*, datavizproject.com, data-to-viz.com.

*For our project:* the M1 presentation followed the "journey of one order" with this arc.

### 04-3 Play dirty (workshop)
Groups argue a position while deliberately misleading with at least three visualisation or data tricks (for example a y-axis starting at 90), then reveal each trick: what was done, why it misleads, how it helps the argument. The point: learn how charts manipulate, to avoid it.

### 05-1 Statistics 2A: correlation and statistical modelling
- **Association**: knowing one variable tells something about the other. Positive, negative, none.
- **Always look at the scatter plot before trusting a coefficient.**
- **Covariance** (moving together), but it depends on units. **Pearson r** = cov / (sx · sy), from −1 to 1, measures **linear** association; rough labels 0.2 weak, 0.5 moderate, 0.8 strong.
- **Linearity test**: (A) visual, with a scatter plot; (B) the distribution of the residuals, which should be roughly bell-shaped, symmetric and centred on 0.
- **Spearman ρ** = Pearson on ranks; measures **monotonic** association; fits ordinal data (not nominal); less affected by outliers. Pearson for numbers in a straight line, Spearman for ranks or curved but monotonic relationships.
- **Correlation matrix** to find related pairs; it does not show shape, so still plot.
- **Correlation is not causation**: X → Y, Y → X, or a third (**confounding**) variable. Outliers can make or break r. A low r does not mean "no relationship" (it may be curved). A strong r does not guarantee a good predictive model.
- **Statistical modelling**: a model is a simplification (systematic part + error); variables, parameters, estimates; **maximum likelihood estimation**; explanation vs prediction ("good prediction ≠ causation"); **generalisation** and **overfitting**. Pipeline: data → explore → choose a model → estimate → fit → evaluate on new data → interpret or predict.

*For our project:* the source of the M1 criteria on linearity and causation. With a yes/no target, a scatter plot is two stripes and the residuals are never bell-shaped (the regression lecture says so). The course's own tool for this case is binning: the negative rate per bin of the feature (see 08-1).

### 05-2 Statistics 2B
Two videos on p-values. No slides.

### 05-2 PCA notebooks
The **curse of dimensionality**: in many dimensions all distances become almost equal (relative contrast collapses), so distance-based methods (k-NN, clustering) fail and models overfit. **PCA** rotates the data onto perpendicular axes of maximum variance; keep the first components (check the retained variance). Used for compression, speed and 2D/3D plots. Examples: Iris, and *eigenfaces* (PCA + k-NN face recognition).

### 05-3 Data analysis toolkit (workshop)
Groups build a reusable Jupyter notebook for domain users: settings in dedicated cells and no code to write; reload the data to reset; inspection; transformations (min-max, z-score, robust, log); descriptives; Pearson, Spearman and covariance; IQR outliers; histogram, boxplot, scatter; correlation and covariance heatmaps.

### 06 Regression models
- **Simple and multiple linear regression**: intercept, slope, error term; residual = actual − predicted; **ordinary least squares** minimises the residual sum of squares; a coefficient holds the other variables constant (*ceteris paribus*). Matrix form (optional).
- **Polynomial regression**: curves while staying linear in the parameters; too low a degree underfits, too high overfits; choose by cross-validation.
- **Evaluation**: MSE, RMSE (same units as the target), MAE (robust to outliers); R² (explained variation) and **adjusted R²** (penalises useless predictors). Use both kinds: error size and explained variation.
- **Assumptions to check after fitting**: linearity, homoscedasticity (constant residual variance), normal residuals, independent residuals, no strong multicollinearity, no single observation with undue influence.
- **Regularisation**: the bias–variance trade-off; **Ridge (L2)** shrinks all coefficients and helps with multicollinearity; **Lasso (L1)** can set coefficients to zero (automatic feature selection); λ sets the strength.
- **Logistic regression**, the bridge to classification: linear regression fails on a yes/no outcome (predictions outside 0–1; "binary outcomes force residuals into a non-normal, discrete, bimodal structure"). The sigmoid turns z = b0 + b1x1 + … into a probability; it models the **log-odds** (logit); e^b is the factor on the odds per unit; a decision threshold (usually 0.5, can be chosen) turns probabilities into classes; regularisation is essential.

*For our project:* logistic regression is a course method and a natural second model for the yes/no target. The assumptions list does not mention "linear in the log-odds".

### 06-3 Car price estimator
An exercise dataset only (no instructions in text): estimating car prices with regression.

### 07 Regression and time series analysis
Time series are regression's cousins with **temporal dependence**: the data is not independent.
- Components: **trend**, **seasonality** (fixed period m), noise. Moving average to see the trend (not a forecast); linear trend as the baseline forecast; detrend, then estimate the seasonal effect.
- **Core rules**: keep time order; no shuffling; **leakage = using information not available at prediction time**; the train/test split follows time; training comes before testing.
- **Backtesting**: hide the last period; **expanding window** (keep all history) or **rolling window** (fixed length, for fast-changing settings). The five-step recipe: split, baseline forecast, seasonal adjustment, errors and interval, roll into the real future.
- Errors: MAE, MSE, RMSE, and **MAPE** (percentage error; fails near zero). Confidence interval vs **prediction interval** (wider, and the one that matters for forecasts; both widen with the horizon).
- Model families: regression-based; exponential smoothing (simple, Holt, Holt-Winters); **ARIMA (p, d, q)**: autoregression, differencing to reach **stationarity**, moving average of past errors; SARIMA for seasons.

*For our project:* the leakage rule is the reason behind decision D8 (when is the prediction made?); orders and the negative rate per month (task 3.4) are a time series.

### 08-1 Exploratory data analysis
- **Simpson's paradox**, with UC Berkeley admissions (1973): overall, women were admitted less often (34.6% vs 44.3%), but within most departments not; women applied more to competitive departments. **The department is the confounding variable.** Aggregate and subgroup comparisons can differ, and observational data alone cannot prove discrimination or its absence.
- Correlation vs causation, how distributions shape relationships, the limits of observational data.
- **Notebook "What makes a hit?"** (Spotify), the closest model for our project: a score turned into a yes/no target. The method:
  - The principle **Claim → Evidence → Interpretation → Decision**, in five steps: business question, evidence, investigation, interpretation, business implication.
  - Meet the data: what is one row, missing values, duplicates vs repeated IDs, ranges, group sizes, representativeness.
  - Define the target: a fixed threshold vs a percentile; **the definition is a business decision**; test how sensitive the results are to it.
  - Compare groups by mean, median and boxplots (distributions, not just averages); correlations with the target; the correlation matrix between features.
  - **Look beyond straight lines**: scatter plots with a trend line; with too many points, **bin and plot the average per bin**; binning numeric features into groups and comparing the rate per group.
  - Categorical features: rate per category, watching the group sizes.
  - Context: rates per subgroup; composite features (product, average); **relative features** (value minus the group average); two-feature heatmaps.
  - The **detective step**: unusual observations, cases that contradict the pattern, other target thresholds, does the pattern hold in each subgroup?
  - Recommendation: three findings, each with claim, evidence, interpretation and implication; assumptions that were not supported; limits; what extra data would help.

### 08-3 EDA workshop (video game sales)
A guided EDA ending in a recommendation for an indie studio: inspect and clean; summary statistics; raw vs log distribution ("which should be used, and why?"); IQR outliers, then decide whether they are meaningful or errors; trends with a pivot table and line chart; platform, genre and platform × genre; find a Simpson's paradox; choose a chart; business insights, including the risk of aggregation.

### 09-3 Project A: Café
An example business analytics assignment: EDA (structure, quality, sales patterns, products, anomalies, feature engineering), market basket analysis (products bought together, combos, cross-selling), and an own extra question. Deliverables: a short report and a presentation to management. Expectations: **support conclusions with evidence, justify analytical choices, acknowledge data limitations, prefer meaningful insight over the number of techniques.**

### 10-1 k-NN classification and evaluation
- k-NN is a lazy learner (no training; the stored data is the model); its decision boundary is a Voronoi tessellation for k = 1; larger k means more bias and less variance; **feature scaling is required**; distances: Euclidean, Manhattan, Minkowski, cosine; suffers from the curse of dimensionality; good as a baseline.
- **Evaluation**: train/test split (80/20), **k-fold cross-validation**, the **confusion matrix**.
- **Accuracy misleads on imbalanced data**: with 95% "not spam", always saying "not spam" scores 95% while finding nothing. **Precision** (how many predicted positives are right), **recall** (how many real positives are found), **F1** (harmonic mean, pushes both up together). Weighted accuracy for imbalanced classes.

*For our project:* 12.8% negatives in delivered orders, so accuracy is not the measure; use precision, recall and F1 for the negative class.

### 10-2 k-d trees and decision trees
k-d trees speed up the nearest-neighbour search. **Decision trees** split on Gini impurity (or information gain), greedy and top-down. Strengths: easy to read (if-then rules), handle mixed data, give feature importance, need no scaling. Weaknesses: **high variance** (small data changes give a different tree), overfitting. Control them with **pre-pruning** (max depth, min samples per leaf, min gain) or **post-pruning** (cost-complexity). Ensembles fix the variance: Random Forest, gradient boosting, XGBoost, AdaBoost.

### 11 Ensemble methods: bagging and Random Forest
- **Bagging** = bootstrap (sample with replacement; each sample holds about 63.2% of the rows) + aggregation (majority vote). The other ~36.8% are **out-of-bag (OOB)** rows, a built-in validation set.
- **Random Forest** adds a random subset of features at each split (default √p for classification), which decorrelates the trees and lowers the variance further. More trees rarely overfit; performance levels off at about 50–200 trees; add trees until the OOB error is stable.
- **Feature importance**: impurity-based (**biased toward features with many values**) vs **permutation importance** on OOB rows (more reliable). Limits: correlated features share importance arbitrarily, results vary between seeds. **Partial dependence plots** show one feature's effect with the others averaged out.
- Metrics: accuracy, precision, recall, F1. Strengths: no distribution assumptions, mixed data, many features, tolerates missing data. Weaknesses: a black box, cannot extrapolate. Tuning: `n_estimators` (100–500), `max_features`, `max_depth` / `min_samples_leaf`, `bootstrap`; grid search with cross-validation or OOB. Extra Trees; feature selection with forest importances.

*For our project:* the Random Forest is the MVP model (professor's advice); check its importance ranking with permutation importance.

### 12 Support vector machines and kernels
The boundary with the **widest margin** (street) between two classes, defined by the support vectors; decision rule sign(Wᵀx + C). **Hard margin** fails when classes overlap; the **soft margin** allows violations at cost C (a very large C means a hard margin). **Kernels** (polynomial, RBF) map the data so a straight boundary in the new space is curved in the original one.

### 13-1 The artificial neuron
One neuron = inputs (features), weights (how much each counts), a bias (a shift) and an activation (threshold to yes/no). It draws one decision boundary in feature space and "learns from mistakes" by adjusting its weights step by step (Excel exercises: the "minister", a 3-feature neuron game, a student example).

### 13-2 Artificial neural networks
Layers (input, hidden, output) of neurons; activation functions add **nonlinearity** (without them many layers act like one linear model); **forward propagation** makes a prediction; a **loss function** measures the error; **gradient descent** adjusts weights and biases to reduce it (learning through backpropagation). Notebook: handwritten digits (MNIST) with Keras: normalise the inputs, split, train (ReLU hidden layer, softmax output), confusion matrix, and inspect the misclassified images.

---

## Which methods the course covers

Use this before picking a method. "Not in the lectures" does not forbid a method; it means it must be named and explained as going beyond the course.

| Need | In the lectures | Not in the lectures (found in our earlier work) |
|---|---|---|
| Describe one variable | mean, median, mode, sd, variance, IQR, quartiles, percentiles, boxplot, histogram, z-score | skewness or kurtosis coefficients |
| Uncertainty | standard error, 95% CI, margin of error, prediction interval | |
| Relationship between two numbers | scatter plot, covariance, Pearson, Spearman, correlation matrix | |
| Linearity check | scatter plot; residual histogram; binned averages | |
| Feature vs a yes/no target | rate per group or bin; mean and median per group; boxplots; correlation with the target | point-biserial named as such, Mann-Whitney U, rank-biserial |
| Two categorical variables | rate per category (with group sizes); two-feature heatmap | chi-square test, Cramér's V |
| Hidden third variable | compare within subgroups (Simpson's paradox) | partial correlation |
| Significance testing | p-values (two videos only) | formal tests, correction for multiple tests |
| Missing values | MCAR / MAR / MNAR, the 10% / 60% rule, imputation methods | Little's MCAR test |
| Outliers | IQR, z-score, truncate / winsorize / keep | |
| Transformation and scaling | log, square root, Box-Cox; min-max, z-score, robust | |
| Encoding | one-hot, ordinal, frequency, target (cross-validated), binary, hash | |
| Dimensionality | PCA | mutual information |
| Models | linear, polynomial, Ridge, Lasso, logistic regression, k-NN, decision tree, bagging, Random Forest, Extra Trees, SVM, neural networks, ARIMA family, exponential smoothing | |
| Evaluation | train/test split, k-fold CV, OOB, confusion matrix, accuracy, precision, recall, F1, MSE, RMSE, MAE, R², adjusted R², MAPE | PR-AUC, ROC |
| Model explanation | impurity and permutation importance, partial dependence | |
| Leakage | scaling on the training set only; no information from after the prediction time | |
