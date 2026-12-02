import os
import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


# ==========================================
# Part C: Segments, Spend Model and
# Revenue at Risk
# ==========================================

if __name__ == "__main__":

    print("--- Part C: Segmentation and Revenue ---")

    subscribers = pd.read_csv(
        "data/clean/subscribers.csv"
    )

    test_scores = pd.read_csv(
        "outputs/test_scores.csv"
    )

    os.makedirs("outputs", exist_ok=True)

    print("\nSubscriber Dataset Shape:")
    print(subscribers.shape)

    print("\nTest Scores Shape:")
    print(test_scores.shape)

    # ==========================================
    # Task 1: K-Means Clustering
    # ==========================================

    cluster_features = [
        "tenure_months",
        "hours_watched_per_week",
        "monthly_recharge_inr"
    ]

    X_cluster = subscribers[cluster_features].copy()

    print("\n--- Clustering Input Features ---")

    print(X_cluster.describe().round(2))

    print("\nMissing Values:")
    print(X_cluster.isna().sum())

    # Scale clustering features

    cluster_scaler = StandardScaler()

    X_cluster_scaled = cluster_scaler.fit_transform(
        X_cluster
    )

    print("\nScaled Dataset Shape:")
    print(X_cluster_scaled.shape)

    print("\nScaled Feature Means:")
    print(X_cluster_scaled.mean(axis=0).round(6))

    print("\nScaled Feature Standard Deviations:")
    print(X_cluster_scaled.std(axis=0).round(6))

    # ==========================================
    # K-Means: K from 2 to 8
    # ==========================================

    clustering_results = []

    cluster_models = {}

    for k in range(2, 9):

        kmeans = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = kmeans.fit_predict(
            X_cluster_scaled
        )

        cluster_models[k] = kmeans

        clustering_results.append({
            "K": k,

            "Inertia": kmeans.inertia_,

            "Silhouette": silhouette_score(
                X_cluster_scaled,
                labels
            )
        })

    clustering_results_df = pd.DataFrame(
        clustering_results
    )

    clustering_results_df["Inertia Reduction"] = (
        -clustering_results_df["Inertia"]
        .pct_change() * 100
    )

    print("\n--- K-Means Evaluation ---")

    print(
        clustering_results_df.round(4)
        .to_string(index=False)
    )
    
        # ==========================================
    # Task 2: Segment Profiling
    # ==========================================

    selected_k = 3

    final_kmeans = cluster_models[selected_k]

    segmented_subscribers = subscribers.copy()

    segmented_subscribers["cluster"] = (
        final_kmeans.labels_
    )

    segment_profiles = (
        segmented_subscribers
        .groupby("cluster")
        .agg(
            size=("subscriber_id", "count"),

            mean_tenure=("tenure_months", "mean"),

            mean_hours=(
                "hours_watched_per_week", "mean"
            ),

            mean_recharge=(
                "monthly_recharge_inr", "mean"
            ),

            churn_rate=("churned", "mean")
        )
    )

    segment_profiles["churn_rate_pct"] = (
        segment_profiles["churn_rate"] * 100
    )

    print("\n--- Segment Profiles ---")

    print(segment_profiles.round(4).to_string())

    # Identify Premium and At-Risk segments

    premium_cluster = (
        segment_profiles["mean_recharge"].idxmax()
    )

    at_risk_cluster = (
        segment_profiles["churn_rate"].idxmax()
    )

    print("\nPremium Cluster:")
    print(premium_cluster)

    print("\nAt-Risk Cluster:")
    print(at_risk_cluster)

    print("\nTotal Segmented Subscribers:")
    print(segment_profiles["size"].sum())
    
        # ==========================================
    # New Subscriber: Manual Cluster Assignment
    # ==========================================

    new_subscriber = pd.DataFrame({
        "tenure_months": [4],
        "hours_watched_per_week": [15],
        "monthly_recharge_inr": [520]
    })

    # Retrieve mean and standard deviation

    feature_means = cluster_scaler.mean_

    feature_stds = cluster_scaler.scale_

    print("\n--- Manual Subscriber Assignment ---")

    print("\nScaler Means:")
    print(feature_means.round(6))

    print("\nScaler Standard Deviations:")
    print(feature_stds.round(6))

    # Manually standardise the subscriber

    raw_values = new_subscriber.to_numpy()[0]

    manual_scaled = (
        raw_values - feature_means
    ) / feature_stds

    print("\nManually Standardised Subscriber:")
    print(manual_scaled.round(6))

    # Retrieve cluster centroids

    centroids = final_kmeans.cluster_centers_

    print("\nScaled Cluster Centroids:")

    print(
        pd.DataFrame(
            centroids,
            columns=cluster_features
        ).round(6).to_string()
    )

    # Manually calculate Euclidean distances

    distances = []

    for cluster_id, centroid in enumerate(centroids):

        distance = np.sqrt(
            np.sum(
                (manual_scaled - centroid) ** 2
            )
        )

        distances.append(distance)

        print(
            f"\nDistance to Cluster {cluster_id}:",
            round(distance, 6)
        )

    manual_assignment = int(np.argmin(distances))

    print("\nManually Assigned Cluster:")
    print(manual_assignment)

    # Confirm using sklearn predict

    new_subscriber_scaled = (
        cluster_scaler.transform(new_subscriber)
    )

    predicted_cluster = int(
        final_kmeans.predict(
            new_subscriber_scaled
        )[0]
    )

    print("\nPredicted Cluster:")
    print(predicted_cluster)

    assert manual_assignment == predicted_cluster

    print("\nManual Assignment Verification: PASSED")
    
        # ==========================================
    # Segment Naming and Output
    # ==========================================

    segment_names = {
        0: "Premium",
        1: "Established Budget",
        2: "At-Risk"
    }

    segmented_subscribers["segment"] = (
        segmented_subscribers["cluster"]
        .map(segment_names)
    )

    segments_output = segmented_subscribers[
        [
            "subscriber_id",
            "cluster",
            "segment"
        ]
    ].copy()

    segments_output.to_csv(
        "outputs/segments.csv",
        index=False
    )

    assert len(segments_output) == 2400

    assert segments_output[
        "subscriber_id"
    ].nunique() == 2400

    assert segments_output["segment"].notna().all()

    print("\n--- Segments Output ---")

    print("Segments Shape:",
          segments_output.shape)

    print("\nSegment Distribution:")

    print(
        segments_output["segment"].value_counts()
    )

    print("\nAssigned New Subscriber Segment:",
          segment_names[manual_assignment])

    print("\nsegments.csv saved successfully.")
    
        # ==========================================
    # Task 3: Collinearity Analysis
    # ==========================================

    correlation_features = [
        "hours_watched_per_week",
        "hd_hours_per_week",
        "sports_hours_per_week",
        "channels_watched"
    ]

    correlation_matrix = subscribers[
        correlation_features
    ].corr()

    print("\n--- Correlation Matrix ---")

    print(
        correlation_matrix.round(4)
        .to_string()
    )

    print("\n--- Highly Correlated Pairs ---")

    correlated_pairs = []

    for i in range(len(correlation_features)):

        for j in range(
            i + 1, len(correlation_features)
        ):

            correlation = correlation_matrix.iloc[i, j]

            if correlation > 0.90:

                correlated_pairs.append({
                    "Feature 1":
                        correlation_features[i],

                    "Feature 2":
                        correlation_features[j],

                    "Correlation":
                        correlation
                })

    correlated_pairs_df = pd.DataFrame(
        correlated_pairs
    )

    print(
        correlated_pairs_df.round(4)
        .to_string(index=False)
    )

    print("\nHighly Correlated Pair Count:",
          len(correlated_pairs_df))
    
        # ==========================================
    # Regression Dataset Preparation
    # ==========================================

    from sklearn.model_selection import train_test_split

    regression_data = subscribers.dropna(
        subset=["next_cycle_recharge_inr"]
    ).copy()

    regression_features = [
        "tenure_months",
        "hours_watched_per_week",
        "hd_hours_per_week",
        "sports_hours_per_week",
        "channels_watched",
        "monthly_recharge_inr"
    ]

    X_reg = regression_data[regression_features]

    y_reg = regression_data[
        "next_cycle_recharge_inr"
    ]

    (
        X_reg_train,
        X_reg_test,
        y_reg_train,
        y_reg_test
    ) = train_test_split(
        X_reg,
        y_reg,
        test_size=0.20,
        random_state=42
    )

    print("\n--- Regression Dataset ---")

    print("Available Target Rows:",
          len(regression_data))

    print("Training Shape:",
          X_reg_train.shape)

    print("Testing Shape:",
          X_reg_test.shape)

    print("Missing Training Features:",
          X_reg_train.isna().sum().sum())

    print("\nRegression Features:")
    print(regression_features)
    
        # ==========================================
    # Regression Model Comparison
    # ==========================================

    from sklearn.linear_model import (
        LinearRegression,
        Ridge,
        Lasso
    )

    from sklearn.pipeline import Pipeline

    from sklearn.model_selection import (
        GridSearchCV,
        KFold
    )

    from sklearn.metrics import (
        r2_score,
        mean_absolute_error,
        mean_squared_error
    )

    reg_cv = KFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    alphas = [0.01, 0.1, 1, 10, 100]

    # Linear Regression

    linear_model = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", LinearRegression())
    ])

    linear_model.fit(
        X_reg_train, y_reg_train
    )

    # Ridge Regression

    ridge_pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", Ridge())
    ])

    ridge_grid = GridSearchCV(
        ridge_pipeline,
        {"regressor__alpha": alphas},
        scoring="r2",
        cv=reg_cv
    )

    ridge_grid.fit(
        X_reg_train, y_reg_train
    )

    best_ridge = ridge_grid.best_estimator_

    best_ridge_alpha = (
        ridge_grid.best_params_["regressor__alpha"]
    )

    # Lasso Regression

    lasso_pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("regressor", Lasso(max_iter=50000))
    ])

    lasso_grid = GridSearchCV(
        lasso_pipeline,
        {"regressor__alpha": alphas},
        scoring="r2",
        cv=reg_cv
    )

    lasso_grid.fit(
        X_reg_train, y_reg_train
    )

    best_lasso = lasso_grid.best_estimator_

    best_lasso_alpha = (
        lasso_grid.best_params_["regressor__alpha"]
    )

    # Report alpha search results

    print("\n--- Ridge Alpha Search ---")

    print(pd.DataFrame({
        "Alpha": alphas,
        "Mean CV R2":
            ridge_grid.cv_results_["mean_test_score"]
    }).round(6).to_string(index=False))

    print("\n--- Lasso Alpha Search ---")

    print(pd.DataFrame({
        "Alpha": alphas,
        "Mean CV R2":
            lasso_grid.cv_results_["mean_test_score"]
    }).round(6).to_string(index=False))

    # Evaluate regression models

    regression_models = {
        "Linear Regression": linear_model,
        "Ridge": best_ridge,
        "Lasso": best_lasso
    }

    regression_results = []

    for name, model in regression_models.items():

        predictions = model.predict(X_reg_test)

        regression_results.append({
            "Model": name,

            "Alpha": (
                best_ridge_alpha if name == "Ridge"
                else best_lasso_alpha if name == "Lasso"
                else 0
            ),

            "Test R2": r2_score(
                y_reg_test, predictions
            ),

            "MAE": mean_absolute_error(
                y_reg_test, predictions
            ),

            "RMSE": np.sqrt(
                mean_squared_error(
                    y_reg_test, predictions
                )
            )
        })

    regression_results_df = pd.DataFrame(
        regression_results
    )

    print("\n--- Regression Model Comparison ---")

    print(
        regression_results_df.round(6)
        .to_string(index=False)
    )

    print("\nBest Ridge Alpha:",
          best_ridge_alpha)

    print("Best Lasso Alpha:",
          best_lasso_alpha)

    # ==========================================
    # Regression Coefficient Comparison
    # ==========================================

    coefficients_df = pd.DataFrame({
        "Feature": regression_features,

        "Linear": linear_model
            .named_steps["regressor"].coef_,

        "Ridge": best_ridge
            .named_steps["regressor"].coef_,

        "Lasso": best_lasso
            .named_steps["regressor"].coef_
    })

    print("\n--- Regression Coefficients ---")

    print(
        coefficients_df.round(6)
        .to_string(index=False)
    )

    zero_features = coefficients_df.loc[
        np.isclose(
            coefficients_df["Lasso"], 0
        ),
        "Feature"
    ].tolist()

    print("\nLasso Zero Coefficient Features:")
    print(zero_features)

    print("\nNumber of Features Removed:",
          len(zero_features))
    
        # ==========================================
    # Coefficient Stability Experiment
    # ==========================================

    stability_results = []

    hours_index = regression_features.index(
        "hours_watched_per_week"
    )

    for seed in range(42, 47):

        # Select 80% of training rows

        X_sample = X_reg_train.sample(
            frac=0.80,
            random_state=seed
        )

        y_sample = y_reg_train.loc[
            X_sample.index
        ]

        sample_linear = Pipeline([
            ("scaler", StandardScaler()),
            ("regressor", LinearRegression())
        ])

        sample_ridge = Pipeline([
            ("scaler", StandardScaler()),
            ("regressor", Ridge(
                alpha=best_ridge_alpha
            ))
        ])

        sample_linear.fit(X_sample, y_sample)

        sample_ridge.fit(X_sample, y_sample)

        linear_coef = (
            sample_linear
            .named_steps["regressor"]
            .coef_[hours_index]
        )

        ridge_coef = (
            sample_ridge
            .named_steps["regressor"]
            .coef_[hours_index]
        )

        stability_results.append({
            "Seed": seed,
            "Sample Rows": len(X_sample),
            "Linear Coefficient": linear_coef,
            "Ridge Coefficient": ridge_coef
        })

    stability_df = pd.DataFrame(
        stability_results
    )

    print("\n--- Coefficient Stability Experiment ---")

    print(
        stability_df.round(6)
        .to_string(index=False)
    )

    # Population standard deviation: ddof=0

    linear_std = np.std(
        stability_df["Linear Coefficient"],
        ddof=0
    )

    ridge_std = np.std(
        stability_df["Ridge Coefficient"],
        ddof=0
    )

    print("\nLinear Coefficient Population Std:")
    print(round(linear_std, 6))

    print("\nRidge Coefficient Population Std:")
    print(round(ridge_std, 6))

    print("\nStandard Deviation Convention:")
    print("Population standard deviation (ddof=0)")

    print("\nMore Stable Model:")

    print(
        "Ridge" if ridge_std < linear_std
        else "Linear Regression"
    )
    
        # ==========================================
    # Additional Regularisation Analysis
    # ==========================================

    print("\n--- Lasso Feature Selection by Alpha ---")

    for alpha in [0.1, 1.0, 10.0]:

        lasso_check = Pipeline([
            ("scaler", StandardScaler()),
            ("regressor", Lasso(
                alpha=alpha,
                max_iter=50000
            ))
        ])

        lasso_check.fit(
            X_reg_train, y_reg_train
        )

        coefficients = (
            lasso_check
            .named_steps["regressor"]
            .coef_
        )

        removed_features = [
            feature
            for feature, coef in zip(
                regression_features,
                coefficients
            )
            if np.isclose(coef, 0)
        ]

        print(
            f"Alpha {alpha}:",
            removed_features
        )

    print("\n--- Ridge Stability by Alpha ---")

    for alpha in [0.01, 1.0, 10.0, 100.0]:

        ridge_coefficients = []

        for seed in range(42, 47):

            X_sample = X_reg_train.sample(
                frac=0.80,
                random_state=seed
            )

            y_sample = y_reg_train.loc[
                X_sample.index
            ]

            ridge_check = Pipeline([
                ("scaler", StandardScaler()),
                ("regressor", Ridge(alpha=alpha))
            ])

            ridge_check.fit(
                X_sample, y_sample
            )

            ridge_coefficients.append(
                ridge_check
                .named_steps["regressor"]
                .coef_[hours_index]
            )

        print(
            f"Alpha {alpha}: Population Std =",
            round(
                np.std(
                    ridge_coefficients,
                    ddof=0
                ),
                6
            )
        )
        
            # ==========================================
    # Task 4: Revenue at Risk
    # ==========================================

    priority_data = test_scores.merge(
        subscribers[
            ["subscriber_id"] + regression_features
        ],
        on="subscriber_id",
        how="left",
        validate="one_to_one"
    )

    assert len(priority_data) == 480

    assert priority_data[
        regression_features
    ].notna().all().all()

    # Predict next-cycle recharge

    priority_data["predicted_next_recharge_inr"] = (
        best_ridge.predict(
            priority_data[regression_features]
        )
    )

    # Calculate revenue at risk

    priority_data["revenue_at_risk_inr"] = (
        priority_data["churn_probability"]
        * priority_data["predicted_next_recharge_inr"]
    )

    # Add customer segment

    priority_data = priority_data.merge(
        segments_output[
            ["subscriber_id", "segment"]
        ],
        on="subscriber_id",
        how="left",
        validate="one_to_one"
    )

    assert len(priority_data) == 480

    assert priority_data["segment"].notna().all()

    # Rank subscribers by revenue at risk

    retention_priority = (
        priority_data
        .sort_values(
            ["revenue_at_risk_inr", "subscriber_id"],
            ascending=[False, True]
        )
        .head(15)
        .copy()
    )

    retention_priority.insert(
        0, "rank", range(1, 16)
    )

    retention_priority = retention_priority[
        [
            "rank",
            "subscriber_id",
            "segment",
            "churn_probability",
            "predicted_next_recharge_inr",
            "revenue_at_risk_inr",
            "churned"
        ]
    ]

    retention_priority.to_csv(
        "outputs/retention_priority.csv",
        index=False
    )

    print("\n--- Top 15 Retention Priorities ---")

    print(
        retention_priority.round(4)
        .to_string(index=False)
    )

    actual_churners = int(
        retention_priority["churned"].sum()
    )

    print("\nTotal Test Subscribers:",
          len(priority_data))

    print("Retention Priority Shape:",
          retention_priority.shape)

    print("Actual Churners in Top 15:",
          actual_churners)

    print("Total Revenue at Risk in Top 15:",
          round(
              retention_priority[
                  "revenue_at_risk_inr"
              ].sum(),
              2
          ))

    print("\nAcceptance Criteria:")

    print("15 Priority Subscribers:",
          "PASS" if len(retention_priority) == 15
          else "FAIL")

    print("At Least 9 Actual Churners:",
          "PASS" if actual_churners >= 9
          else "FAIL")

    print("\nThis is a retrospective retention "
          "priority list using subscribers whose "
          "actual churn outcomes are already known.")

    print("\nretention_priority.csv saved successfully.")
    
    