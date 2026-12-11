from src.baseline.train import create_model, fit_baseline


def training_data():
    train = [
        ("routine block received successfully", "Normal"),
        ("routine block stored successfully", "Normal"),
        ("normal block verified successfully", "Normal"),
        ("disk failure replication failed", "Anomaly"),
        ("corrupted block recovery failed", "Anomaly"),
        ("error disk failure detected", "Anomaly"),
    ]

    validation = [
        ("routine block processed", "Normal"),
        ("normal block received", "Normal"),
        ("disk failure detected", "Anomaly"),
        ("corrupted block detected", "Anomaly"),
    ]

    return train, validation


def test_create_model_builds_expected_pipeline():
    model = create_model(strength=1.0, seed=42)

    assert list(model.named_steps) == ["tfidf", "classifier"]
    assert model.named_steps["tfidf"].ngram_range == (1, 2)
    assert model.named_steps["tfidf"].sublinear_tf is True
    assert model.named_steps["classifier"].C == 1.0
    assert model.named_steps["classifier"].class_weight == "balanced"
    assert model.named_steps["classifier"].max_iter == 1000
    assert model.named_steps["classifier"].random_state == 42


def test_fit_baseline_selects_strength_from_validation():
    train, validation = training_data()
    grid = (0.1, 1.0, 10.0)

    model, tuning = fit_baseline(train, validation, seed=42, grid=grid)

    assert tuning["selected_C"] in grid
    assert set(tuning["validation_f1"]) == {"0.1", "1.0", "10.0"}
    assert all(0.0 <= score <= 1.0 for score in tuning["validation_f1"].values())
    assert set(model.classes_) == {"Normal", "Anomaly"}


def test_validation_text_is_not_used_to_fit_vectorizer():
    train, validation = training_data()
    validation.append(("uniquevalidationtoken routine block", "Normal"))

    model, _ = fit_baseline(train, validation, seed=42, grid=(1.0,))

    vocabulary = model.named_steps["tfidf"].vocabulary_

    assert "uniquevalidationtoken" not in vocabulary


def test_fit_baseline_is_reproducible():
    train, validation = training_data()

    first_model, first_tuning = fit_baseline(
        train, validation, seed=42, grid=(0.1, 1.0, 10.0)
    )
    second_model, second_tuning = fit_baseline(
        train, validation, seed=42, grid=(0.1, 1.0, 10.0)
    )

    test_text = ["routine block received", "disk failure detected"]

    assert first_tuning == second_tuning
    assert list(first_model.predict(test_text)) == list(second_model.predict(test_text))
