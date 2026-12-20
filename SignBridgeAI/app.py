import os
import tempfile
import threading
import time

import av
import cv2
import pandas as pd
import streamlit as st

from src.speech_output import SpeechOutput

from streamlit_webrtc import webrtc_streamer, WebRtcMode

from src import SignFeatureExtractor, SignPredictor
from src.webcam_processor import WebcamProcessor

# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(
    page_title="SignBridge AI",
    page_icon="ðŸ¤Ÿ",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM STYLING
# =========================================================

def load_custom_css():

    css_path = os.path.join(BASE_DIR, "style.css")

    if os.path.exists(css_path):

        with open(css_path, "r", encoding="utf-8") as file:
            css = file.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    custom_css = """
    <style>

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background: #1D252C;
        border-right: 1px solid #354149;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    h1, h2, h3 {
        color: #F3F2EE !important;
        font-family: 'DM Sans', sans-serif !important;
    }

    p, label {
        color: #A8B2B4;
    }

    .sb-eyebrow {
        color: #A9D6C5;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 10px;
    }

    .sb-heading {
        color: #F3F2EE;
        font-family: 'DM Sans', sans-serif;
        font-size: 34px;
        font-weight: 700;
        line-height: 1.2;
        margin-bottom: 8px;
    }

    .sb-description {
        color: #A8B2B4;
        font-size: 15px;
        line-height: 1.6;
        margin-bottom: 25px;
    }

    .sb-card {
        background: #222B32;
        border: 1px solid #354149;
        border-radius: 9px;
        padding: 22px;
        min-height: 135px;
        margin-bottom: 12px;
    }

    .sb-card-label {
        color: #A8B2B4;
        font-size: 12px;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 14px;
    }

    .sb-card-value {
        color: #F3F2EE;
        font-size: 30px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .sb-card-note {
        color: #A9D6C5;
        font-size: 12px;
    }

    .sb-panel {
        background: #222B32;
        border: 1px solid #354149;
        border-radius: 9px;
        padding: 22px;
        margin-bottom: 16px;
    }

    .sb-panel-title {
        color: #F3F2EE;
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .sb-panel-description {
        color: #A8B2B4;
        font-size: 13px;
        line-height: 1.6;
    }

    .stButton > button {
        background: #A9D6C5;
        color: #171C22;
        border: 1px solid #A9D6C5;
        border-radius: 6px;
        font-weight: 600;
        min-height: 42px;
    }

    .stButton > button:hover {
        background: #BDE4D4;
        border-color: #BDE4D4;
        color: #171C22;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        border-bottom: 1px solid #354149;
    }

    .stTabs [aria-selected="true"] {
        color: #A9D6C5 !important;
        border-bottom-color: #A9D6C5 !important;
    }

    div[data-testid="stMetric"],
    div[data-testid="stFileUploader"] {
        background: #222B32;
        border: 1px solid #354149;
        border-radius: 8px;
        padding: 15px;
    }

    div[data-testid="stAlert"] {
        border-radius: 8px;
    }

    .sb-footer {
        text-align: center;
        color: #A8B2B4;
        font-size: 12px;
        padding: 20px 0;
        border-top: 1px solid #354149;
        margin-top: 30px;
    }

    </style>
    """

    st.markdown(custom_css, unsafe_allow_html=True)

load_custom_css()

# =========================================================
# MODEL INITIALIZATION
# =========================================================

@st.cache_resource
def load_system():

    extractor = SignFeatureExtractor(sequence_length=30)
    predictor = SignPredictor(project_dir=BASE_DIR)

    return extractor, predictor

@st.cache_resource
def load_speech():

    return SpeechOutput()

# =========================================================
# NAVIGATION CALLBACKS
# =========================================================

def open_video_recognition():

    st.session_state["recognition_mode"] = "Upload Video"
    st.session_state["main_navigation"] = "Sign Recognition"

def open_live_recognition():

    st.session_state["recognition_mode"] = "Live Webcam"
    st.session_state["main_navigation"] = "Sign Recognition"

# =========================================================
# LIVE WEBCAM PROCESSOR
# =========================================================

class LiveSignProcessor:

    def __init__(self):

        self.processor = WebcamProcessor(sequence_length=30)
        self.predictor = SignPredictor(project_dir=BASE_DIR)
        self.speech = SpeechOutput()

        self.last_spoken_prediction = None
        self.last_spoken_time = 0

        self.last_prediction = "Waiting for sign..."
        self.confidence = 0.0

        self.frame_count = 0
        self.last_prediction_time = 0

        self.lock = threading.Lock()

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")
        image = cv2.flip(image, 1)

        self.frame_count += 1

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

                    predicted_sign = result["predicted_sign"]

                    if (
                        predicted_sign != self.last_spoken_prediction
                        and current_time - self.last_spoken_time >= 2.0
                    ):
                        self.speech.speak(predicted_sign)

                        self.last_spoken_prediction = predicted_sign
                        self.last_spoken_time = current_time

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

# =========================================================
# LOAD MODEL
# =========================================================

try:

    extractor, predictor = load_system()
    model_ready = True

except Exception as error:

    model_ready = False

    st.error("AI Model initialization failed.")
    st.exception(error)

    st.stop()

# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("ðŸ¤Ÿ")
    st.markdown("## SignBridge AI")
    st.caption("INDIAN SIGN LANGUAGE PLATFORM")

    st.divider()

    st.markdown(
        "<p style='font-size:11px; letter-spacing:1.5px;'>NAVIGATION</p>",
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Sign Recognition",
            "About Project"
        ],
        label_visibility="collapsed",
        key="main_navigation"
    )

    st.divider()

    st.markdown(
        "<p style='font-size:11px; letter-spacing:1.5px;'>SYSTEM STATUS</p>",
        unsafe_allow_html=True
    )

    st.success("AI Model Ready")
    st.caption("Recognition engine initialized")

    st.divider()

    st.caption("SignBridge AI")
    st.caption("Accessibility through AI")

# =========================================================
# OVERVIEW PAGE
# =========================================================

if page == "Overview":

    st.markdown(
        """
        <div class="sb-eyebrow">SIGNBRIDGE AI / OVERVIEW</div>

        <div class="sb-heading">
            Welcome to SignBridge AI
        </div>

        <div class="sb-description">
            Bridging communication through Indian Sign Language
            recognition powered by artificial intelligence.
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            f"""
            <div class="sb-card">
                <div class="sb-card-label">Supported Signs</div>
                <div class="sb-card-value">{len(predictor.classes)}</div>
                <div class="sb-card-note">Available model classes</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="sb-card">
                <div class="sb-card-label">Sequence Length</div>
                <div class="sb-card-value">30</div>
                <div class="sb-card-note">Frames per sequence</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            """
            <div class="sb-card">
                <div class="sb-card-label">Feature Dimensions</div>
                <div class="sb-card-value">126</div>
                <div class="sb-card-note">Features per frame</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("")

    st.markdown(
        """
        <div class="sb-eyebrow">PLATFORM</div>
        <h2>Recognition Workspace</h2>
        <p style="color:#A8B2B4;">
            Choose how you want to interact with the recognition system.
        </p>
        """,
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        st.markdown(
            """
            <div class="sb-panel">
                <div style="font-size:30px;">ðŸ“¹</div>
                <div class="sb-panel-title">Video Recognition</div>
                <div class="sb-panel-description">
                    Upload a recorded sign language video and
                    receive the model's predicted sign and
                    class-wise prediction scores.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            "Open Video Recognition",
            key="open_video",
            use_container_width=True,
            on_click=open_video_recognition
        )

    with right:

        st.markdown(
            """
            <div class="sb-panel">
                <div style="font-size:30px;">ðŸ“·</div>
                <div class="sb-panel-title">Live Webcam</div>
                <div class="sb-panel-description">
                    Use your webcam to capture hand movements
                    and receive live sign predictions.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.button(
            "Open Live Recognition",
            key="open_webcam",
            use_container_width=True,
            on_click=open_live_recognition
        )

    st.markdown("")

    st.markdown(
        """
        <div class="sb-eyebrow">MODEL INFORMATION</div>
        <h2>Supported Sign Classes</h2>
        """,
        unsafe_allow_html=True
    )

    class_columns = st.columns(3)

    for index, sign in enumerate(predictor.classes):

        with class_columns[index % 3]:

            st.markdown(
                f"""
                <div class="sb-panel"
                     style="padding:13px 16px; margin-bottom:10px;">
                    <span style="color:#A9D6C5;">â—</span>
                    <span style="color:#F3F2EE; margin-left:8px;">
                        {sign}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

# =========================================================
# SIGN RECOGNITION WORKSPACE
# =========================================================

elif page == "Sign Recognition":

    st.markdown(
        """
        <div class="sb-eyebrow">SIGNBRIDGE AI / WORKSPACE</div>

        <div class="sb-heading">
            Sign Recognition
        </div>

        <div class="sb-description">
            Upload a video or use your webcam to recognize
            supported Indian Sign Language signs.
        </div>
        """,
        unsafe_allow_html=True
    )

    modes = ["Upload Video", "Live Webcam"]

    default_mode = st.session_state.get(
        "recognition_mode",
        "Upload Video"
    )

    if default_mode not in modes:
        default_mode = "Upload Video"

    # A separate widget key avoids directly modifying
    # the workspace radio after it has been instantiated.

    if "workspace_mode" not in st.session_state:
        st.session_state["workspace_mode"] = default_mode

    elif st.session_state["workspace_mode"] != default_mode:
        st.session_state["workspace_mode"] = default_mode

    selected_mode = st.radio(
        "Recognition Mode",
        modes,
        horizontal=True,
        key="workspace_mode"
    )

    st.session_state["recognition_mode"] = selected_mode

    st.divider()

    # -----------------------------------------------------
    # VIDEO UPLOAD
    # -----------------------------------------------------

    if selected_mode == "Upload Video":

        st.markdown(" Video Recognition")

        st.write(
            "Upload a video containing a supported sign."
        )

        uploaded_file = st.file_uploader(
            "Choose your video",
            type=["mp4", "mov", "avi", "mkv"],
            key="sign_video_upload"
        )

        if uploaded_file is not None:

            st.video(uploaded_file)

            if st.button(
                "ðŸ¤Ÿ Recognize Sign",
                type="primary",
                key="video_recognize",
                use_container_width=True
            ):

                temp_path = None

                try:

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=os.path.splitext(uploaded_file.name)[1]
                    ) as temp_file:

                        temp_file.write(uploaded_file.getbuffer())
                        temp_path = temp_file.name

                    with st.spinner("Analyzing sign language video..."):

                        features = extractor.extract(temp_path)
                        result = predictor.predict(features)

                    st.divider()

                    st.markdown("### Recognition Results")

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Predicted Sign",
                        result["predicted_sign"]
                    )

                    col2.metric(
                        "Confidence",
                        f'{result["confidence"] * 100:.2f}%'
                    )

                    probability_data = pd.DataFrame({
                        "Sign": predictor.classes,
                        "Probability": result["probabilities"]
                    }).sort_values(
                        "Probability",
                        ascending=False
                    )

                    st.markdown("### Class-wise Prediction Scores")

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

            st.info(
                "Upload a video to begin sign recognition."
            )

    # -----------------------------------------------------
    # LIVE WEBCAM
    # -----------------------------------------------------

    elif selected_mode == "Live Webcam":

        st.markdown("### ðŸ“· Live Sign Recognition")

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
    # -----------------------------------------------------
    # SPEECH OUTPUT
    # -----------------------------------------------------

    st.markdown("### Speech Output")

    speech = load_speech()

    speech_text = st.text_input(
        "Enter recognized sign text",
        key="speech_text_input"
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Speak Text"):
            if speech_text.strip():
                speech.speak(speech_text)
            else:
                st.warning("Please enter text first.")

    with col2:
        if st.button("Stop Speech"):
            speech.stop()

# =========================================================
# ABOUT PROJECT
# =========================================================

elif page == "About Project":

    st.markdown(
        """
        <div class="sb-eyebrow">SIGNBRIDGE AI / ABOUT</div>

        <div class="sb-heading">
            About the Project
        </div>

        <div class="sb-description">
            Technology designed to make communication
            more accessible through Indian Sign Language recognition.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="sb-panel">
            <div class="sb-panel-title">Project Overview</div>
            <div class="sb-panel-description">
                SignBridge AI is an Indian Sign Language recognition
                platform that analyzes hand movements from uploaded
                videos and live webcam input.

                The system uses hand landmark features and a trained
                deep learning model to predict supported sign classes.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Recognition Pipeline")

    pipeline_steps = [
        ("01", "Input", "Video upload or live webcam"),
        ("02", "Landmark Detection", "Extract hand landmark information"),
        ("03", "Feature Extraction", "Prepare 126 features per frame"),
        ("04", "Sequence Preparation", "Prepare 30-frame sequences"),
        ("05", "Model Prediction", "Predict the supported sign"),
        ("06", "Recognition Result", "Display sign and confidence")
    ]

    for number, title, description in pipeline_steps:

        st.markdown(
            f"""
            <div class="sb-panel"
                 style="display:flex; align-items:center; gap:20px;
                        padding:15px 20px;">

                <div style="
                    color:#A9D6C5;
                    font-size:20px;
                    font-weight:700;
                ">
                    {number}
                </div>

                <div>
                    <div style="color:#F3F2EE; font-weight:600;">
                        {title}
                    </div>
                    <div class="sb-panel-description">
                        {description}
                    </div>
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### Model Configuration")

    col1, col2, col3 = st.columns(3)

    col1.metric("Supported Classes", len(predictor.classes))
    col2.metric("Sequence Length", 30)
    col3.metric("Features per Frame", 126)

    st.markdown("### Supported Signs")

    st.write(", ".join(predictor.classes))

# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="sb-footer">
        SignBridge AI Â· Indian Sign Language Recognition System
    </div>
    """,
    unsafe_allow_html=True
)

