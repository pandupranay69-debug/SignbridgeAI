
import os
import cv2
import numpy as np
import mediapipe as mp


class SignFeatureExtractor:

    def __init__(self, sequence_length=30):

        self.sequence_length = sequence_length

        project_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.hand_model_path = os.path.join(
            project_dir,
            "hand_landmarker.task"
        )

        if not os.path.exists(self.hand_model_path):
            raise FileNotFoundError(
                f"Hand model not found: {self.hand_model_path}"
            )

    def extract(self, video_path):

        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        Options = mp.tasks.vision.HandLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError("Unable to open video.")

        try:

            total_frames = int(
                cap.get(cv2.CAP_PROP_FRAME_COUNT)
            )

            fps = cap.get(cv2.CAP_PROP_FPS)

            if total_frames <= 0 or fps <= 0:
                raise ValueError("Invalid video.")

            frame_indices = np.linspace(
                0,
                total_frames - 1,
                self.sequence_length,
                dtype=int
            )

            options = Options(
                base_options=BaseOptions(
                    model_asset_path=self.hand_model_path
                ),
                running_mode=RunningMode.VIDEO,
                num_hands=2
            )

            video_features = []

            with HandLandmarker.create_from_options(
                options
            ) as landmarker:

                previous_timestamp = -1

                for frame_index in frame_indices:

                    cap.set(
                        cv2.CAP_PROP_POS_FRAMES,
                        int(frame_index)
                    )

                    success, frame = cap.read()

                    if not success:
                        raise ValueError("Frame reading failed.")

                    rgb = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    mp_image = mp.Image(
                        image_format=mp.ImageFormat.SRGB,
                        data=rgb
                    )

                    timestamp = int(
                        frame_index * 1000 / fps
                    )

                    timestamp = max(
                        timestamp,
                        previous_timestamp + 1
                    )

                    previous_timestamp = timestamp

                    result = landmarker.detect_for_video(
                        mp_image,
                        timestamp
                    )

                    frame_features = []

                    for hand_index in range(2):

                        if hand_index < len(
                            result.hand_landmarks
                        ):

                            for landmark in result.hand_landmarks[
                                hand_index
                            ]:

                                frame_features.extend([
                                    landmark.x,
                                    landmark.y,
                                    landmark.z
                                ])

                        else:

                            frame_features.extend(
                                [0.0] * 63
                            )

                    video_features.append(frame_features)

            features = np.asarray(
                video_features,
                dtype=np.float32
            )

            if features.shape != (
                self.sequence_length, 126
            ):
                raise ValueError(
                    f"Unexpected feature shape: {features.shape}"
                )

            if not np.isfinite(features).all():
                raise ValueError("Invalid extracted features.")

            return features

        finally:
            cap.release()
