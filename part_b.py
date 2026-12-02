import pandas as pd
import numpy as np

# ==========================================
# Part B: Churn Prediction
# ==========================================

def build_features(subscribers, recharges):

    snapshot_date = pd.Timestamp("2026-03-31")

    # Successful recharge records
    successful = recharges[
        recharges["status"] == "success"
    ]

    # Failed recharge records
    failed = recharges[
        recharges["status"] == "failed"
    ]

    # Count successful recharges per subscriber
    success_count = successful.groupby(
        "subscriber_id"
    ).size().rename("n_success_6m")

    # Count failed recharges per subscriber
    failed_count = failed.groupby(
        "subscriber_id"
    ).size().rename("n_failed_6m")

    # Identify the last successful recharge
    last_success = successful.groupby(
        "subscriber_id"
    )["recharge_date"].max()

    # Calculate recency in days
    recency = (
        snapshot_date - last_success
    ).dt.days.rename("recency_days")

    # Merge features into subscriber dataset
    features = subscribers.merge(
        success_count,
        on="subscriber_id",
        how="left"
    )

    features = features.merge(
        failed_count,
        on="subscriber_id",
        how="left"
    )

    features = features.merge(
        recency,
        on="subscriber_id",
        how="left"
    )

    # Missing recharge counts represent zero transactions
    count_columns = [
        "n_success_6m",
        "n_failed_6m"
    ]

    features[count_columns] = (
        features[count_columns]
        .fillna(0)
        .astype(int)
    )

    return features


if __name__ == "__main__":

    subscribers = pd.read_csv(
        "data/clean/subscribers.csv"
    )

    recharges = pd.read_csv(
        "data/clean/recharges.csv",
        parse_dates=["recharge_date"]
    )

    print("--- Part B: Churn Prediction ---")

    modelling_data = build_features(
        subscribers,
        recharges
    )

    print("\nModelling Dataset Shape:")
    print(modelling_data.shape)

    print("\nSample Engineered Features:")
    print(
        modelling_data[
            [
                "subscriber_id",
                "n_success_6m",
                "n_failed_6m",
                "recency_days"
            ]
        ].head(10).to_string(index=False)
    )

    print("\nTotal Successful Recharges:")
    print(modelling_data["n_success_6m"].sum())

    print("\nTotal Failed Recharges:")
    print(modelling_data["n_failed_6m"].sum())

    print("\nMissing Recency Values:")
    print(modelling_data["recency_days"].isna().sum())

    print("\nTarget Distribution:")
    print(modelling_data["churned"].value_counts())
        # ==========================================
    # Train, Validation and Test Split
    # ==========================================

    from sklearn.model_selection import train_test_split

    # Separate 20% for final testing
    train_val_data, test_data = train_test_split(
        modelling_data,
        test_size=0.20,
        random_state=42,
        stratify=modelling_data["churned"]
    )

    # Split remaining 80% into training and validation
    train_data, val_data = train_test_split(
        train_val_data,
        test_size=0.25,
        random_state=42,
        stratify=train_val_data["churned"]
    )

    print("\n--- Train, Validation and Test Split ---")

    for name, dataset in [
        ("Training", train_data),
        ("Validation", val_data),
        ("Testing", test_data)
    ]:
        print(f"\n{name} Dataset:")

        print("Total Rows:", len(dataset))

        print("Churned Subscribers:",
              dataset["churned"].sum())

        print("Non-Churned Subscribers:",
              (dataset["churned"] == 0).sum())

        print("Churn Percentage:",
              round(dataset["churned"].mean() * 100, 2))

    # Verify that datasets do not overlap
    train_ids = set(train_data["subscriber_id"])
    val_ids = set(val_data["subscriber_id"])
    test_ids = set(test_data["subscriber_id"])

    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)

    print("\nDataset Overlap Check: Passed")
        # ==========================================
    # Data Leakage Experiment
    # ==========================================

    from sklearn.compose import ColumnTransformer
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.impute import SimpleImputer
    from sklearn.pipeline import Pipeline
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score, f1_score

    leakage_columns = [
        "closure_request_logged",
        "next_cycle_recharge_inr"
    ]

    y_train = train_data["churned"]
    y_val = val_data["churned"]

    print("\n--- Data Leakage Experiment ---")

    def leakage_experiment(include_leakage):

        drop_columns = [
            "subscriber_id",
            "churned"
        ]

        if not include_leakage:
            drop_columns += leakage_columns

        X_train_exp = train_data.drop(
            columns=drop_columns
        )

        X_val_exp = val_data.drop(
            columns=drop_columns
        )

        numeric_columns = X_train_exp.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = X_train_exp.select_dtypes(
            exclude="number"
        ).columns.tolist()

        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median"))
        ])

        categorical_pipeline = Pipeline([
            ("imputer", SimpleImputer(
                strategy="most_frequent"
            )),
            ("encoder", OneHotEncoder(
                handle_unknown="ignore"
            ))
        ])

        preprocessor = ColumnTransformer([
            ("numeric", numeric_pipeline, numeric_columns),
            ("categorical", categorical_pipeline,
             categorical_columns)
        ])

        model = Pipeline([
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                n_jobs=-1
            ))
        ])

        model.fit(X_train_exp, y_train)

        predictions = model.predict(X_val_exp)

        return {
            "accuracy": accuracy_score(y_val, predictions),
            "f1": f1_score(y_val, predictions)
        }

    with_leakage = leakage_experiment(True)
    without_leakage = leakage_experiment(False)

    print("\nModel With Leakage:")
    print("Accuracy:", round(with_leakage["accuracy"], 4))
    print("F1 Score:", round(with_leakage["f1"], 4))

    print("\nModel Without Leakage:")
    print("Accuracy:", round(without_leakage["accuracy"], 4))
    print("F1 Score:", round(without_leakage["f1"], 4))

    print("\nLeakage Columns Excluded From Final Modelling:")
    print(leakage_columns)
        # ==========================================
    # Task 3: Data Preprocessing
    # ==========================================

    from sklearn.preprocessing import StandardScaler

    drop_columns = [
        "subscriber_id",
        "churned",
        "closure_request_logged",
        "next_cycle_recharge_inr"
    ]

    # Separate input features and target
    X_train = train_data.drop(columns=drop_columns)
    X_val = val_data.drop(columns=drop_columns)
    X_test = test_data.drop(columns=drop_columns)

    y_train = train_data["churned"]
    y_val = val_data["churned"]
    y_test = test_data["churned"]

    # Identify numerical and categorical columns
    numeric_features = X_train.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_features = X_train.select_dtypes(
        exclude="number"
    ).columns.tolist()

    print("\n--- Data Preprocessing ---")

    print("\nNumerical Features:")
    print(numeric_features)

    print("\nCategorical Features:")
    print(categorical_features)

    print("\nNumber of Numerical Features:")
    print(len(numeric_features))

    print("\nNumber of Categorical Features:")
    print(len(categorical_features))

    # Numerical preprocessing
    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    # Categorical preprocessing
    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(
            strategy="most_frequent"
        )),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore"
        ))
    ])

    # Combine numerical and categorical pipelines
    preprocessor = ColumnTransformer([
        ("numeric", numeric_transformer,
         numeric_features),

        ("categorical", categorical_transformer,
         categorical_features)
    ])

    # Fit only on training data
    X_train_processed = preprocessor.fit_transform(
        X_train
    )

    X_val_processed = preprocessor.transform(X_val)

    print("\nTraining Shape Before Preprocessing:")
    print(X_train.shape)

    print("\nTraining Shape After Preprocessing:")
    print(X_train_processed.shape)

    print("\nValidation Shape After Preprocessing:")
    print(X_val_processed.shape)

    # Retrieve transformed feature names
    feature_names = preprocessor.get_feature_names_out()

    print("\nTransformed Feature Names:")
    print(feature_names)

    # Verify training-only median age
    numeric_imputer = (
        preprocessor
        .named_transformers_["numeric"]
        .named_steps["imputer"]
    )

    age_index = numeric_features.index("age")

    print("\nTraining Median Age:")
    print(numeric_imputer.statistics_[age_index])

    print("\nTotal Transformed Features:")
    print(len(feature_names))

    # Verify missing values after preprocessing
    processed_array = (
        X_train_processed.toarray()
        if hasattr(X_train_processed, "toarray")
        else X_train_processed
    )

    print("\nMissing Values After Preprocessing:")
    print(np.isnan(processed_array).sum())
    
        # ==========================================
    # Task 4: Baseline Models
    # ==========================================

    from sklearn.base import clone
    from sklearn.dummy import DummyClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.tree import DecisionTreeClassifier

    from sklearn.metrics import (
        precision_score,
        recall_score,
        confusion_matrix
    )

    baseline_models = {
        "Majority Classifier": DummyClassifier(
            strategy="most_frequent"
        ),

        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            random_state=42
        ),

        "Decision Tree": DecisionTreeClassifier(
            random_state=42
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            n_jobs=-1
        )
    }

    baseline_results = []

    print("\n--- Baseline Model Evaluation ---")

    for model_name, classifier in baseline_models.items():

        # Create independent preprocessing pipeline
        model = Pipeline([
            ("preprocessor", clone(preprocessor)),
            ("classifier", classifier)
        ])

        # Train the model
        model.fit(X_train, y_train)

        # Generate predictions
        train_predictions = model.predict(X_train)
        val_predictions = model.predict(X_val)

        # Calculate validation metrics
        tn, fp, fn, tp = confusion_matrix(
            y_val,
            val_predictions,
            labels=[0, 1]
        ).ravel()

        business_cost = (1200 * fn) + (300 * fp)

        baseline_results.append({
            "Model": model_name,

            "Train Accuracy": accuracy_score(
                y_train, train_predictions
            ),

            "Val Accuracy": accuracy_score(
                y_val, val_predictions
            ),

            "Precision": precision_score(
                y_val, val_predictions,
                zero_division=0
            ),

            "Recall": recall_score(
                y_val, val_predictions,
                zero_division=0
            ),

            "F1 Score": f1_score(
                y_val, val_predictions,
                zero_division=0
            ),

            "TN": tn,
            "FP": fp,
            "FN": fn,
            "TP": tp,

            "Business Cost": business_cost
        })

    baseline_results_df = pd.DataFrame(
        baseline_results
    )

    print(
        baseline_results_df.round(4)
        .to_string(index=False)
    )
    
        # ==========================================
    # Decision Tree Depth Experiment
    # ==========================================

    depth_results = []

    print("\n--- Decision Tree Depth Experiment ---")

    for depth in range(1, 11):

        tree_model = Pipeline([
            ("preprocessor", clone(preprocessor)),

            ("classifier", DecisionTreeClassifier(
                max_depth=depth,
                random_state=42
            ))
        ])

        tree_model.fit(X_train, y_train)

        train_pred = tree_model.predict(X_train)
        val_pred = tree_model.predict(X_val)

        depth_results.append({
            "Max Depth": depth,

            "Train Accuracy": accuracy_score(
                y_train, train_pred
            ),

            "Val Accuracy": accuracy_score(
                y_val, val_pred
            ),

            "Train F1": f1_score(
                y_train, train_pred,
                zero_division=0
            ),

            "Val F1": f1_score(
                y_val, val_pred,
                zero_division=0
            )
        })

    depth_results_df = pd.DataFrame(depth_results)

    print(
        depth_results_df.round(4)
        .to_string(index=False)
    )

    best_depth_row = depth_results_df.loc[
        depth_results_df["Val F1"].idxmax()
    ]

    print("\nBest Decision Tree Depth:")
    print(int(best_depth_row["Max Depth"]))

    print("\nBest Decision Tree Validation F1:")
    print(round(best_depth_row["Val F1"], 4))
    
        # ==========================================
    # Task 5: Hyperparameter Tuning
    # ==========================================

    from sklearn.model_selection import (
        GridSearchCV,
        StratifiedKFold
    )

    # Five-fold stratified cross-validation
    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    print("\n--- Hyperparameter Tuning ---")

    # ==========================================
    # Logistic Regression Grid Search
    # ==========================================

    lr_pipeline = Pipeline([
        ("preprocessor", clone(preprocessor)),

        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    lr_param_grid = {
        "classifier__C": [
            0.01, 0.1, 1, 10, 100
        ]
    }

    lr_grid = GridSearchCV(
        estimator=lr_pipeline,
        param_grid=lr_param_grid,
        scoring="f1",
        cv=cv,
        n_jobs=-1,
        verbose=1,
        return_train_score=True
    )

    print("\nTuning Logistic Regression...")

    lr_grid.fit(X_train, y_train)

    print("\nLogistic Regression Best Parameters:")
    print(lr_grid.best_params_)

    print("\nLogistic Regression Best Mean CV F1:")
    print(round(lr_grid.best_score_, 4))

    print("\nLogistic Regression CV Standard Deviation:")
    print(round(
        lr_grid.cv_results_["std_test_score"][
            lr_grid.best_index_
        ],
        4
    ))

    # ==========================================
    # Random Forest Grid Search
    # ==========================================

    rf_pipeline = Pipeline([
        ("preprocessor", clone(preprocessor)),

        ("classifier", RandomForestClassifier(
            random_state=42,
            n_jobs=1
        ))
    ])

    rf_param_grid = {
        "classifier__n_estimators": [
            50, 100, 200
        ],

        "classifier__max_depth": [
            4, 6, 8, 10, None
        ],

        "classifier__max_features": [
            3, 5, "sqrt"
        ]
    }

    rf_grid = GridSearchCV(
        estimator=rf_pipeline,
        param_grid=rf_param_grid,
        scoring="f1",
        cv=cv,
        n_jobs=-1,
        verbose=1,
        return_train_score=True
    )

    print("\nTuning Random Forest...")

    rf_grid.fit(X_train, y_train)

    print("\nRandom Forest Best Parameters:")
    print(rf_grid.best_params_)

    print("\nRandom Forest Best Mean CV F1:")
    print(round(rf_grid.best_score_, 4))

    print("\nRandom Forest CV Standard Deviation:")
    print(round(
        rf_grid.cv_results_["std_test_score"][
            rf_grid.best_index_
        ],
        4
    ))

    # Store the best fitted models
    best_lr = lr_grid.best_estimator_
    best_rf = rf_grid.best_estimator_

    # Evaluate tuned models on validation data
    print("\n--- Tuned Model Validation Results ---")

    for name, model in [
        ("Logistic Regression", best_lr),
        ("Random Forest", best_rf)
    ]:

        predictions = model.predict(X_val)

        print(f"\n{name}:")

        print("Validation Accuracy:",
              round(accuracy_score(
                  y_val, predictions
              ), 4))

        print("Validation F1:",
              round(f1_score(
                  y_val, predictions
              ), 4))

    print("\nHyperparameter Tuning Completed.")
    
        # ==========================================
    # Task 6: Cost-Based Threshold Selection
    # ==========================================

    def evaluate_predictions(y_true, probabilities,
                             threshold):

        predictions = (
            probabilities >= threshold
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_true,
            predictions,
            labels=[0, 1]
        ).ravel()

        cost = (1200 * fn) + (300 * fp)

        return {
            "Threshold": threshold,

            "Accuracy": accuracy_score(
                y_true, predictions
            ),

            "Precision": precision_score(
                y_true, predictions,
                zero_division=0
            ),

            "Recall": recall_score(
                y_true, predictions,
                zero_division=0
            ),

            "F1": f1_score(
                y_true, predictions,
                zero_division=0
            ),

            "TN": tn,
            "FP": fp,
            "FN": fn,
            "TP": tp,

            "Business Cost": cost
        }


    thresholds = np.round(
        np.arange(0.10, 0.91, 0.05),
        2
    )

    tuned_models = {
        "Logistic Regression": best_lr,
        "Random Forest": best_rf
    }

    threshold_results = {}

    selected_thresholds = {}

    selected_validation_costs = {}

    print("\n--- Cost-Based Threshold Selection ---")

    for model_name, model in tuned_models.items():

        val_probabilities = model.predict_proba(
            X_val
        )[:, 1]

        results = []

        for threshold in thresholds:

            metrics = evaluate_predictions(
                y_val,
                val_probabilities,
                threshold
            )

            results.append(metrics)

        results_df = pd.DataFrame(results)

        threshold_results[model_name] = results_df

        # Select lowest business cost
        # Prefer higher F1 when costs are tied
        best_row = results_df.sort_values(
            ["Business Cost", "F1", "Threshold"],
            ascending=[True, False, True]
        ).iloc[0]

        selected_thresholds[model_name] = float(
            best_row["Threshold"]
        )

        selected_validation_costs[model_name] = int(
            best_row["Business Cost"]
        )

        print(f"\n--- {model_name} Threshold Results ---")

        print(results_df.round(4).to_string(
            index=False
        ))

        print("\nSelected Threshold:",
              best_row["Threshold"])

        print("Minimum Validation Business Cost:",
              int(best_row["Business Cost"]))

        print("Validation Recall:",
              round(best_row["Recall"], 4))

        print("Validation F1:",
              round(best_row["F1"], 4))


    # Select final model using validation cost only

    selected_model_name = min(
        selected_validation_costs,
        key=selected_validation_costs.get
    )

    selected_model = tuned_models[
        selected_model_name
    ]

    selected_threshold = selected_thresholds[
        selected_model_name
    ]

    print("\n--- Final Model Selection ---")

    print("Selected Model:",
          selected_model_name)

    print("Selected Threshold:",
          selected_threshold)

    print("Selected Validation Business Cost:",
          selected_validation_costs[
              selected_model_name
          ])
        # ==========================================
    # Final Test Dataset Evaluation
    # ==========================================

    print("\n--- Final Test Dataset Evaluation ---")

    test_results = []

    for model_name, model in tuned_models.items():

        # Use the threshold selected on validation data
        threshold = selected_thresholds[model_name]

        test_probabilities = model.predict_proba(
            X_test
        )[:, 1]

        metrics = evaluate_predictions(
            y_test,
            test_probabilities,
            threshold
        )

        test_results.append({
            "Model": model_name,
            **metrics
        })

    test_results_df = pd.DataFrame(test_results)

    print(
        test_results_df.round(4)
        .to_string(index=False)
    )

    # ==========================================
    # Business Cost Baselines
    # ==========================================

    actual_churners = int((y_test == 1).sum())

    actual_non_churners = int((y_test == 0).sum())

    # Predict no subscriber will churn
    no_action_cost = 1200 * actual_churners

    # Predict every subscriber will churn
    offer_everyone_cost = 300 * actual_non_churners

    final_test_result = test_results_df[
        test_results_df["Model"] == selected_model_name
    ].iloc[0]

    final_model_cost = int(
        final_test_result["Business Cost"]
    )

    cost_savings = no_action_cost - final_model_cost

    savings_percentage = (
        cost_savings / no_action_cost
    ) * 100

    print("\n--- Business Cost Comparison ---")

    print("No Action Cost:", no_action_cost)

    print("Offer Everyone Cost:", offer_everyone_cost)

    print("Selected Model Cost:", final_model_cost)

    print("Cost Savings:", cost_savings)

    print("Cost Savings Percentage:",
          round(savings_percentage, 2))

    # ==========================================
    # Final Acceptance Criteria
    # ==========================================

    print("\n--- Final Model Acceptance Criteria ---")

    cost_limit = no_action_cost * 0.60

    cost_pass = final_model_cost <= cost_limit

    recall_pass = final_test_result["Recall"] >= 0.55

    f1_pass = final_test_result["F1"] >= 0.50

    print("Selected Model:", selected_model_name)

    print("Selected Threshold:", selected_threshold)

    print("Maximum Allowed Business Cost:", cost_limit)

    print("Actual Business Cost:", final_model_cost)

    print("Actual Recall:",
          round(final_test_result["Recall"], 4))

    print("Actual F1:",
          round(final_test_result["F1"], 4))

    print("\nBusiness Cost Check:",
          "PASS" if cost_pass else "FAIL")

    print("Recall Check:",
          "PASS" if recall_pass else "FAIL")

    print("F1 Check:",
          "PASS" if f1_pass else "FAIL")

    print("\nOverall Acceptance:",
          "PASS" if all([
              cost_pass,
              recall_pass,
              f1_pass
          ]) else "FAIL")
        # ==========================================
    # Task 7: Model Interpretation
    # ==========================================

    print("\n--- Random Forest Feature Importance ---")

    rf_feature_names = (
        best_rf
        .named_steps["preprocessor"]
        .get_feature_names_out()
    )

    rf_importances = (
        best_rf
        .named_steps["classifier"]
        .feature_importances_
    )

    rf_importance_df = pd.DataFrame({
        "Feature": rf_feature_names,
        "Importance": rf_importances
    })

    rf_importance_df = rf_importance_df.sort_values(
        "Importance",
        ascending=False
    )

    print("\nTop 5 Random Forest Features:")

    print(
        rf_importance_df.head(5)
        .round(4)
        .to_string(index=False)
    )
    
        # ==========================================
    # Save Final Churn Prediction Model
    # ==========================================

    import os
    import joblib

    os.makedirs("outputs", exist_ok=True)

    model_bundle = {
        "model": selected_model,
        "model_name": selected_model_name,
        "threshold": selected_threshold,
        "feature_columns": X_train.columns.tolist()
    }

    joblib.dump(
        model_bundle,
        "outputs/churn_model.joblib"
    )

    print("\n--- Model Saving ---")

    print("Model saved successfully:")
    print("outputs/churn_model.joblib")
    
        # ==========================================
    # Generate Test Scores
    # ==========================================

    final_probabilities = (
        selected_model.predict_proba(X_test)[:, 1]
    )

    final_predictions = (
        final_probabilities >= selected_threshold
    ).astype(int)

    test_scores = pd.DataFrame({
        "subscriber_id":
            test_data["subscriber_id"].to_numpy(),

        "churned":
            y_test.to_numpy(),

        "churn_probability":
            final_probabilities,

        "predicted_churn":
            final_predictions
    })

    test_scores.to_csv(
        "outputs/test_scores.csv",
        index=False
    )

    print("\n--- Test Scores Generated ---")

    print("\nTest Scores Shape:")
    print(test_scores.shape)

    print("\nSample Test Scores:")

    print(
        test_scores.head(10)
        .to_string(index=False)
    )

    print("\nPredicted Churn Distribution:")

    print(
        test_scores["predicted_churn"]
        .value_counts()
    )

    print("\nDistinct Subscriber IDs:")

    print(
        test_scores["subscriber_id"]
        .nunique()
    )
    
        # ==========================================
    # Reload and Verify Saved Model
    # ==========================================

    loaded_bundle = joblib.load(
        "outputs/churn_model.joblib"
    )

    loaded_model = loaded_bundle["model"]

    loaded_threshold = loaded_bundle["threshold"]

    loaded_features = loaded_bundle["feature_columns"]

    reloaded_probabilities = (
        loaded_model.predict_proba(
            X_test[loaded_features]
        )[:, 1]
    )

    reloaded_predictions = (
        reloaded_probabilities >= loaded_threshold
    ).astype(int)

    probability_match = np.allclose(
        final_probabilities,
        reloaded_probabilities,
        rtol=0,
        atol=1e-12
    )

    prediction_match = np.array_equal(
        final_predictions,
        reloaded_predictions
    )

    assert probability_match
    assert prediction_match

    assert len(test_scores) == 480

    assert test_scores["subscriber_id"].nunique() == 480

    assert test_scores["churn_probability"].between(
        0, 1
    ).all()

    print("\n--- Saved Model Verification ---")

    print("Reloaded Model:",
          loaded_bundle["model_name"])

    print("Reloaded Threshold:",
          loaded_threshold)

    print("Probability Match:",
          probability_match)

    print("Prediction Match:",
          prediction_match)

    print("\nAll Model Saving Checks: PASSED")

    print("\nPart B Implementation Completed.")
    
        # ==========================================
    # Logistic Regression Coefficients
    # ==========================================

    print("\n--- Logistic Regression Coefficients ---")

    lr_feature_names = (
        best_lr
        .named_steps["preprocessor"]
        .get_feature_names_out()
    )

    lr_coefficients = (
        best_lr
        .named_steps["classifier"]
        .coef_[0]
    )

    lr_coefficient_df = pd.DataFrame({
        "Feature": lr_feature_names,
        "Coefficient": lr_coefficients
    })

    lr_coefficient_df["Absolute Coefficient"] = (
        lr_coefficient_df["Coefficient"].abs()
    )

    lr_coefficient_df = lr_coefficient_df.sort_values(
        "Absolute Coefficient",
        ascending=False
    )

    print(
        lr_coefficient_df.round(4)
        .to_string(index=False)
    )