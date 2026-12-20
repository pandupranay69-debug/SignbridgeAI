
import os
import cv2

from src.webcam_processor import WebcamProcessor
from src import SignPredictor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

processor = WebcamProcessor(sequence_length=30)
predictor = SignPredictor(project_dir=BASE_DIR)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Webcam not available.")
else:
    print("SIGNBRIDGE LIVE PREDICTION STARTED")

    last_prediction_time = 0

    try:
        while True:
            success, frame = cap.read()

            if not success:
                print("Frame reading failed.")
                break

            frame = cv2.flip(frame, 1)

            sequence = processor.process_frame(frame)

            if sequence is not None:
                current_time = cv2.getTickCount() / cv2.getTickFrequency()

                if current_time - last_prediction_time >= 1.0:
                    try:
                        result = predictor.predict(sequence)

                        print(
                            "PREDICTION:",
                            result["predicted_sign"],
                            "| CONFIDENCE:",
                            round(result["confidence"] * 100, 2),
                            "%"
                        )

                        last_prediction_time = current_time

                    except Exception as error:
                        print("PREDICTION ERROR:", error)

            cv2.imshow("SignBridge AI - Live Prediction", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        processor.close()
        print("LIVE PREDICTION TEST COMPLETED")