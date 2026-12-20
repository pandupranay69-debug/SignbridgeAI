
import os
import time
import threading

import cv2
import mediapipe as mp
import numpy as np


class WebcamProcessor:

    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (17, 18), (18, 19), (19, 20),
        (0, 17)
    ]

    def __init__(self, sequence_length=30):

        self.sequence_length = sequence_length
        self.frame_buffer = []
        self.lock = threading.Lock()
        self.last_timestamp = -1

        project_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.hand_model_path = os.path.join(
            project_dir,
            "hand_landmarker.task"
        )

        if not os.path.exists(self.hand_model_path):
            raise FileNotFoundError(self.hand_model_path)

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=self.hand_model_path
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=2
        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(
                options
            )
        )

    def process_frame(self, frame):

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = max(
            int(time.monotonic() * 1000),
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp

        result = self.landmarker.detect_for_video(
            mp_image,
            timestamp
        )

        features = []

        detected_hands = result.hand_landmarks

        # Draw visible landmarks and hand connections
        for hand in detected_hands:

            height, width = frame.shape[:2]
            points = []

            for landmark in hand:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                points.append((x, y))

            for start, end in self.HAND_CONNECTIONS:

                cv2.line(
                    frame,
                    points[start],
                    points[end],
                    (0, 255, 0),
                    2
                )

            for x, y in points:

                cv2.circle(
                    frame,
                    (x, y),
                    5,
                    (0, 0, 255),
                    -1
                )

        # Keep the existing 126-feature structure
        for hand_index in range(2):

            if hand_index < len(detected_hands):

                for landmark in detected_hands[hand_index]:

                    features.extend([
                        landmark.x,
                        landmark.y,
                        landmark.z
                    ])

            else:

                features.extend([0.0] * 63)

        features = np.asarray(
            features,
            dtype=np.float32
        )

        with self.lock:

            self.frame_buffer.append(features)

            self.frame_buffer = self.frame_buffer[
                -self.sequence_length:
            ]

            if len(self.frame_buffer) == self.sequence_length:

                return np.asarray(
                    self.frame_buffer,
                    dtype=np.float32
                )

        return None

    def close(self):

        self.landmarker.close()
