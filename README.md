# 🤟 SignBridge AI
### Indian Sign Language Recognition and Speech System

**SignBridge AI** is an AI-powered application that recognizes Indian Sign Language (ISL) gestures from video and converts them into English text and speech. It aims to reduce communication barriers between people who use sign language and people who do not understand it.

---

## 📌 Project Overview

SignBridge AI uses computer vision and deep learning to recognize isolated Indian Sign Language gestures.

The system extracts hand landmarks using MediaPipe, processes video frames, and predicts the corresponding English adjective using a trained Temporal CNN model.

The predicted word is displayed as text and converted into speech using Google Text-to-Speech (gTTS).

## 🎯 Objectives

- Recognize Indian Sign Language gestures from video.
- Extract hand landmarks using MediaPipe.
- Train and compare LSTM and Temporal CNN models.
- Classify nine different ISL adjective signs.
- Convert recognized signs into English text and speech.
- Provide an easy-to-use interface using Streamlit.

## ✨ Features

- Video upload (MP4, MOV, AVI).
- Live webcam input.
- Hand landmark detection.
- Recognition of nine ISL gestures.
- Deep learning-based gesture classification.
- Prediction confidence and class probabilities.
- English text-to-speech output.
- One-hand and two-hand detection modes.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| MediaPipe | Hand landmark detection |
| OpenCV | Video processing |
| TensorFlow / Keras | Deep learning models |
| LSTM | Sequence learning model |
| Temporal CNN | Gesture classification |
| Streamlit | Web application interface |
| NumPy | Numerical processing |
| Pandas | Dataset handling |
| Scikit-learn | Data preprocessing and evaluation |
| gTTS | Text-to-speech conversion |
| Matplotlib & Seaborn | Data visualization |

## 📂 Dataset

**Dataset:** AI4Bharat INCLUDE Indian Sign Language Dataset.

The project uses the Adjectives category and focuses on nine isolated signs:

1. Dry
2. Good
3. Happy
4. Hot
5. Big / Large
6. Long
7. Loud
8. Short
9. Small / Little

Approximately 190 videos were selected for the project.

## ⚙️ System Architecture

The system follows this workflow:

```text
Video Input / Webcam
        |
        v
Frame Sampling
(30 Frames)
        |
        v
MediaPipe Hand Detection
        |
        v
Hand Landmark Extraction
(126 Features per Frame)
        |
        v
Temporal CNN Model
        |
        v
Gesture Classification
        |
        v
English Text Output
        |
        v
Speech Output (gTTS)
```

## 🧠 Model Details

Two deep learning architectures are explored:

**1. LSTM Model**
- Learns sequential patterns from hand movements.
- Uses multiple LSTM layers.
- Applies dropout for regularization.

**2. Temporal CNN Model**
- Uses Conv1D layers to learn temporal features.
- Uses MaxPooling and GlobalAveragePooling.
- Predicts one of nine gesture classes.

**Input Shape:** `(30, 126)`

- 30 video frames.
- 126 hand landmark features per frame.
- 2 hands × 21 landmarks × 3 coordinates (X, Y, Z).

## 🚀 Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/pandupranay69-debug/SignbridgeAI.git
```

### 2. Navigate to the project folder

```bash
cd SignbridgeAI
```

### 3. Install dependencies

```bash
pip install streamlit opencv-python mediapipe tensorflow numpy pandas scikit-learn matplotlib seaborn gTTS
```

### 4. Run the Streamlit application

```bash
streamlit run app.py
```

Make sure the trained model (`signbridge_cnn.keras`), matching label mapping (`label_mapping.json`), and MediaPipe model asset (`hand_landmarker.task`) are available at the paths expected by the application.

## 📊 Model Evaluation

The models are evaluated using:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion Matrix

The project uses a 70% training, 15% validation, and 15% testing split, grouped by video path.

## ⚠️ Limitations

- Currently supports only nine isolated ISL adjective signs.
- Continuous sign language and complete sentence recognition are not supported.
- Speech generation using gTTS requires an internet connection.
- Prediction performance may vary across different signers.

## 🔮 Future Enhancements

- Expand the vocabulary to recognize more ISL signs.
- Support continuous sign language recognition.
- Translate complete sign language sentences.
- Introduce offline speech generation.
- Improve recognition accuracy using larger datasets.
- Develop a mobile application for wider accessibility.

## 🙏 Acknowledgements

We would like to thank Innomatics Research Labs and AI4Bharat for providing the learning resources and dataset support that helped us develop this project.

---

### ⭐ SignBridge AI

*Bridging communication gaps through Artificial Intelligence.*
