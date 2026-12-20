
import os
import sys
import json
import traceback
import numpy as np

from src import SignFeatureExtractor, SignPredictor


# ==========================================
# SIGNBRIDGE AI - PHASE 5
# COMPLETE TESTING & VALIDATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "signbridge_phase3_best.keras"
)

CLASSES_PATH = os.path.join(
    BASE_DIR, "models", "phase3_label_classes.npy"
)

NORMALIZATION_PATH = os.path.join(
    BASE_DIR, "models", "phase3_normalization.npz"
)

HAND_MODEL_PATH = os.path.join(
    BASE_DIR, "hand_landmarker.task"
)

OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

os.makedirs(OUTPUT_DIR, exist_ok=True)

report = {
    "project": "SignBridge AI",
    "phase": "Phase 5 - Testing and Validation",
    "checks": {},
    "video_result": None,
    "overall_status": "PENDING"
}


def check(name, condition, details=""):

    report["checks"][name] = {
        "status": "PASS" if condition else "FAIL",
        "details": str(details)
    }

    symbol = "PASS" if condition else "FAIL"

    print(f"[{symbol}] {name}")

    if details:
        print(f"       {details}")


def main():

    print("\n" + "=" * 55)
    print("       SIGNBRIDGE AI - PHASE 5")
    print("       SYSTEM TESTING AND VALIDATION")
    print("=" * 55)

    extractor = None
    predictor = None

    # ======================================
    # TEST 1 - FILE VALIDATION
    # ======================================

    print("\nTEST 1: PROJECT FILE VALIDATION")

    check(
        "Trained model file",
        os.path.isfile(MODEL_PATH),
        MODEL_PATH
    )

    check(
        "Class labels file",
        os.path.isfile(CLASSES_PATH),
        CLASSES_PATH
    )

    check(
        "Normalization file",
        os.path.isfile(NORMALIZATION_PATH),
        NORMALIZATION_PATH
    )

    check(
        "MediaPipe hand model",
        os.path.isfile(HAND_MODEL_PATH),
        HAND_MODEL_PATH
    )

    if not all(
        os.path.isfile(path)
        for path in [
            MODEL_PATH,
            CLASSES_PATH,
            NORMALIZATION_PATH,
            HAND_MODEL_PATH
        ]
    ):
        raise RuntimeError(
            "Required project files are missing."
        )

    # ======================================
    # TEST 2 - MODEL INITIALIZATION
    # ======================================

    print("\nTEST 2: MODEL INITIALIZATION")

    predictor = SignPredictor(BASE_DIR)

    check(
        "Model input shape",
        predictor.model.input_shape[-2:] == (30, 126),
        predictor.model.input_shape
    )

    check(
        "Model output classes",
        len(predictor.classes) == predictor.model.output_shape[-1],
        f"{len(predictor.classes)} classes"
    )

    check(
        "Normalization dimensions",
        predictor.mean.shape == (126,)
        and predictor.std.shape == (126,),
        f"Mean: {predictor.mean.shape}, Std: {predictor.std.shape}"
    )

    check(
        "Normalization finite values",
        np.isfinite(predictor.mean).all()
        and np.isfinite(predictor.std).all(),
        "Mean and standard deviation checked"
    )

    check(
        "Positive standard deviation",
        np.all(predictor.std > 0),
        "All standard deviations are positive"
    )

    # ======================================
    # TEST 3 - FEATURE EXTRACTOR
    # ======================================

    print("\nTEST 3: FEATURE EXTRACTOR")

    extractor = SignFeatureExtractor(
        sequence_length=30
    )

    check(
        "Feature extractor initialization",
        extractor is not None,
        "MediaPipe Tasks initialized"
    )

    # ======================================
    # TEST 4 - VIDEO INPUT
    # ======================================

    print("\nTEST 4: VIDEO INPUT")

    video_path = input(
        "\nEnter complete path of your sample video: "
    ).strip().strip('"')

    if not video_path:

        check(
            "Video input",
            False,
            "No video path supplied"
        )

        raise RuntimeError(
            "A sample video is required for Phase 5 validation."
        )

    check(
        "Video file exists",
        os.path.isfile(video_path),
        video_path
    )

    if not os.path.isfile(video_path):
        raise FileNotFoundError(video_path)

    # ======================================
    # TEST 5 - FEATURE EXTRACTION
    # ======================================

    print("\nTEST 5: FEATURE EXTRACTION")

    features = extractor.extract(video_path)

    check(
        "Feature dimensions",
        features.shape == (30, 126),
        f"Extracted shape: {features.shape}"
    )

    check(
        "Feature data type",
        features.dtype == np.float32,
        str(features.dtype)
    )

    check(
        "Feature finite values",
        np.isfinite(features).all(),
        "No NaN or infinite values"
    )

    # ======================================
    # TEST 6 - MODEL PREDICTION
    # ======================================

    print("\nTEST 6: MODEL PREDICTION")

    result = predictor.predict(features)

    probabilities = np.asarray(
        result["probabilities"],
        dtype=np.float32
    )

    check(
        "Prediction output",
        result["predicted_sign"] in predictor.classes,
        result["predicted_sign"]
    )

    check(
        "Confidence range",
        0.0 <= result["confidence"] <= 1.0,
        f"{result['confidence'] * 100:.2f}%"
    )

    check(
        "Probability dimensions",
        probabilities.shape == (len(predictor.classes),),
        str(probabilities.shape)
    )

    check(
        "Probability values",
        np.isfinite(probabilities).all()
        and np.all(probabilities >= 0)
        and np.all(probabilities <= 1),
        "All class probabilities are valid"
    )

    check(
        "Probability sum",
        np.isclose(np.sum(probabilities), 1.0, atol=1e-4),
        f"Sum: {np.sum(probabilities):.6f}"
    )

    # ======================================
    # TEST 7 - RESULT REPORT
    # ======================================

    print("\nTEST 7: RECOGNITION RESULT")

    ranked_indices = np.argsort(probabilities)[::-1]

    top_predictions = []

    for index in ranked_indices:

        top_predictions.append({
            "sign": str(predictor.classes[index]),
            "probability": float(probabilities[index])
        })

    report["video_result"] = {
        "video": os.path.basename(video_path),
        "predicted_sign": result["predicted_sign"],
        "confidence": result["confidence"],
        "top_predictions": top_predictions
    }

    print("\nPredicted sign:", result["predicted_sign"])

    print(
        "Confidence:",
        f"{result['confidence'] * 100:.2f}%"
    )

    print("\nClass-wise predictions:")

    for item in top_predictions:

        print(
            f"{item['sign']}: "
            f"{item['probability'] * 100:.2f}%"
        )

    # ======================================
    # FINAL VALIDATION
    # ======================================

    failed = [
        name
        for name, item in report["checks"].items()
        if item["status"] == "FAIL"
    ]

    report["overall_status"] = (
        "PASSED" if not failed else "FAILED"
    )

    report["failed_checks"] = failed

    report_path = os.path.join(
        OUTPUT_DIR,
        "phase5_validation_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\n" + "=" * 55)
    print("         PHASE 5 VALIDATION REPORT")
    print("=" * 55)

    print("Total checks:", len(report["checks"]))
    print("Passed:", sum(
        item["status"] == "PASS"
        for item in report["checks"].values()
    ))
    print("Failed:", len(failed))

    print("Overall status:", report["overall_status"])

    print("Report saved:", report_path)

    print("=" * 55)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        report["overall_status"] = "FAILED"
        report["error"] = str(error)

        print("\nPHASE 5 ERROR:")
        traceback.print_exc()

        error_path = os.path.join(
            OUTPUT_DIR,
            "phase5_error_report.json"
        )

        with open(
            error_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(report, file, indent=4)

        sys.exit(1)
