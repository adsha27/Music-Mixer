import cv2
import mediapipe as mp
from dataclasses import dataclass
from typing import Tuple, List

@dataclass
class HandData:
    x: int
    y: int
    normalized_y: float  # 0.0 to 1.0 (inverted, 1.0 is top)
    is_pinching: bool
    pinch_dist: float

class HandTracker:
    def __init__(self, config, max_hands: int = 2):
        self.config = config
        self.prev_hands: List[HandData] = []
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process(self, frame: cv2.Mat) -> Tuple[cv2.Mat, List[HandData]]:
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        hand_data_list = []
        h, w, _ = frame.shape

        if results.multi_hand_landmarks:
            for i, hand_lms in enumerate(results.multi_hand_landmarks):
                # Draw landmarks
                self.mp_draw.draw_landmarks(frame, hand_lms, self.mp_hands.HAND_CONNECTIONS)
                
                # Get Index Finger Tip (8) and Thumb Tip (4)
                lm_index = hand_lms.landmark[8]
                lm_thumb = hand_lms.landmark[4]
                
                cx, cy = int(lm_index.x * w), int(lm_index.y * h)
                tx, ty = int(lm_thumb.x * w), int(lm_thumb.y * h)
                
                # Calculate Pinch Distance
                dist = ((cx - tx)**2 + (cy - ty)**2)**0.5
                
                # Apply Smoothing
                if i < len(self.prev_hands):
                    prev = self.prev_hands[i]
                    factor = self.config.smoothing_factor
                    # EMA: smoothed = (1 - alpha) * new + alpha * old
                    # Here factor is "how much old value to keep"
                    cx = int(cx * (1 - factor) + prev.x * factor)
                    cy = int(cy * (1 - factor) + prev.y * factor)
                    dist = dist * (1 - factor) + prev.pinch_dist * factor
                
                # Pinch Threshold
                is_pinching = dist < self.config.pinch_threshold
                
                # Normalize Y (0 at bottom, 1 at top)
                margin = 50
                norm_y = 1.0 - ((cy - margin) / (h - 2 * margin))
                norm_y = max(0.0, min(1.0, norm_y))
                
                hand_data_list.append(HandData(cx, cy, norm_y, is_pinching, dist))
        
        self.prev_hands = hand_data_list
        return frame, hand_data_list
