# app/utils.py
import cv2
import mediapipe as mp
import numpy as np
import os

mp_pose = mp.solutions.pose
POSE_LANDMARKS = mp_pose.PoseLandmark

# Map landmark index to name
LANDMARK_NAMES = {idx: name.name.lower() for idx, name in enumerate(POSE_LANDMARKS)}

def calculate_angle(a, b, c):
    """Calculate angle at point b between points a, b, c"""
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)
    
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    
    if angle > 180.0:
        angle = 360 - angle
        
    return angle

def count_pushups_in_video(video_path: str):
    pose = mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Unable to open video file")

    pushup_count = 0
    is_down = False
    poses = []  # List to store pose data per frame
    pose_id = 1

    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            # Calculate overall pose score (average visibility)
            total_visibility = sum(lm.visibility for lm in landmarks)
            pose_score = total_visibility / len(landmarks)

            # Extract keypoints
            keypoints = []
            for idx, lm in enumerate(landmarks):
                name = LANDMARK_NAMES.get(idx, f"unknown_{idx}")
                keypoints.append({
                    "name": name,
                    "position": {
                        "x": round(lm.x * frame_width, 2),
                        "y": round(lm.y * frame_height, 2)
                    },
                    "score": round(lm.visibility, 8)
                })

            # Add this pose to the list (only one person assumed)
            poses.append({
                "pose_id": pose_id,
                "score": round(pose_score, 14),
                "keypoints": keypoints
            })
            pose_id += 1

            # Push-up detection logic (using left arm)
            left_shoulder = [landmarks[POSE_LANDMARKS.LEFT_SHOULDER].x * frame_width,
                             landmarks[POSE_LANDMARKS.LEFT_SHOULDER].y * frame_height]
            left_elbow = [landmarks[POSE_LANDMARKS.LEFT_ELBOW].x * frame_width,
                             landmarks[POSE_LANDMARKS.LEFT_ELBOW].y * frame_height]
            left_wrist = [landmarks[POSE_LANDMARKS.LEFT_WRIST].x * frame_width,
                          landmarks[POSE_LANDMARKS.LEFT_WRIST].y * frame_height]

            # Visibility check
            if (landmarks[POSE_LANDMARKS.LEFT_SHOULDER].visibility > 0.5 and
                landmarks[POSE_LANDMARKS.LEFT_ELBOW].visibility > 0.5 and
                landmarks[POSE_LANDMARKS.LEFT_WRIST].visibility > 0.5):

                angle = calculate_angle(left_shoulder, left_elbow, left_wrist)

                if angle < 100 and not is_down:
                    is_down = True
                elif angle > 160 and is_down:
                    is_down = False
                    pushup_count += 1

    cap.release()
    pose.close()
    return pushup_count, poses