
import os
import tempfile
import threading
import time

import av
import cv2
import pandas as pd
import streamlit as st

from streamlit_webrtc import webrtc_streamer, WebRtcMode

from src import SignFeatureExtractor, SignPredictor
from src.webcam_processor import WebcamProcessor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(
    page_title="SignBridge AI",
    page_icon="🤟",
    layout="wide"
)

@st.cache_resource
def load_system():
    extractor = SignFeatureExtractor(sequence_length=30)
    predictor = SignPredictor(project_dir=BASE_DIR)
    return extractor, predictor


class LiveSignProcessor:

    def __init__(self):
        self.processor = WebcamProcessor(sequence_length=30)
        self.predictor = SignPredictor(project_dir=BASE_DIR)

        self.last_prediction = "Waiting for sign..."
        self.confidence = 0.0

        self.frame_count = 0
        self.last_prediction_time = 0

        self.lock = threading.Lock()

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        image = cv2.flip(image, 1)

        self.frame_count += 1

        # Process every 2nd frame to reduce CPU load
        if self.frame_count % 2 == 0:

            try:
                sequence = self.processor.process_frame(image)

                current_time = time.monotonic()

                if (
                    sequence is not None
                    and current_time - self.last_prediction_time >= 1.0
                ):

                    result = self.predictor.predict(sequence)

                    with self.lock:
                        self.last_prediction = result["predicted_sign"]
                        self.confidence = result["confidence"]

                    self.last_prediction_time = current_time

            except Exception:
                pass

        with self.lock:
            prediction = self.last_prediction
            confidence = self.confidence

        cv2.putText(
            image,
            f"Sign: {prediction}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.putText(
            image,
            f"Confidence: {confidence * 100:.2f}%",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )

    def __del__(self):
        try:
            self.processor.close()
        except Exception:
            pass

st.title("🤟 SignBridge AI")
st.subheader("Indian Sign Language Recognition System")

try:
    extractor, predictor = load_system()
    st.success("AI Model Loaded Successfully")
except Exception as error:
    st.error("Model initialization failed.")
    st.exception(error)
    st.stop()

video_tab, webcam_tab = st.tabs([
    "📹 Upload Video",
    "📷 Live Webcam"
])

# ==========================================
# VIDEO UPLOAD
# ==========================================

with video_tab:

    st.header("Upload Sign Language Video")

    uploaded_file = st.file_uploader(
        "Choose your video",
        type=["mp4", "mov", "avi", "mkv"]
    )

    if uploaded_file is not None:

        st.video(uploaded_file)

        if st.button(
            "🤟 Recognize Sign",
            type="primary",
            key="video_recognize"
        ):

            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=os.path.splitext(uploaded_file.name)[1]
                ) as temp_file:

                    temp_file.write(uploaded_file.getbuffer())
                    temp_path = temp_file.name

                with st.spinner("Recognizing sign..."):

                    features = extractor.extract(temp_path)
                    result = predictor.predict(features)

                st.header("🎯 Recognition Results")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Predicted Sign",
                    result["predicted_sign"]
                )

                col2.metric(
                    "Confidence",
                    f"{result['confidence'] * 100:.2f}%"
                )

                probability_data = pd.DataFrame({
                    "Sign": predictor.classes,
                    "Probability": result["probabilities"]
                }).sort_values(
                    "Probability",
                    ascending=False
                )

                st.subheader("Class-wise Prediction Scores")
                st.bar_chart(
                    probability_data.set_index("Sign")
                )

            except Exception as error:
                st.error("Video recognition failed.")
                st.exception(error)

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    else:
        st.info("Upload a video to begin recognition.")

# ==========================================
# LIVE WEBCAM
# ==========================================

with webcam_tab:

    st.header("📷 Live Sign Recognition")

    st.write(
        "Allow camera access and show a sign in front of your webcam."
    )

    st.info(
        "The system collects 30 frames before making its first prediction."
    )

    webrtc_streamer(
        key="signbridge-live-webcam",
        mode=WebRtcMode.SENDRECV,
        video_processor_factory=LiveSignProcessor,
        media_stream_constraints={
            "video": True,
            "audio": False
        },
        async_processing=True
    )

st.divider()

st.caption(
    "SignBridge AI | Indian Sign Language Recognition System"
)