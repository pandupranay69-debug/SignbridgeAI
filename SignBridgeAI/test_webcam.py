
from src.webcam_processor import WebcamProcessor
import cv2

processor = WebcamProcessor()

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Webcam not available.")
else:
    print("WEBCAM READY")
    print("Press Q to close webcam.")

    try:
        while True:
            success, frame = cap.read()

            if not success:
                print("Frame reading failed.")
                break

            sequence = processor.process_frame(frame)

            if sequence is not None:
                print("SEQUENCE READY:", sequence.shape)

            cv2.imshow("SignBridge AI - Webcam Test", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        processor.close()
        print("WEBCAM TEST COMPLETED")