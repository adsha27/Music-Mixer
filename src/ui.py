import cv2
import numpy as np
from .config import AppConfig
from .vision import HandData

class InterfaceRenderer:
    def __init__(self, config: AppConfig):
        self.config = config

    def draw_hands(self, frame: cv2.Mat, hands: list[HandData]) -> cv2.Mat:
        for hand in hands:
            # Dynamic Cursor
            # Radius shrinks as pinch_dist gets smaller
            # Max dist ~ 200? Min ~ 0.
            # We want radius ~ 50 when open, ~ 10 when pinched.
            
            radius = int(10 + (hand.pinch_dist / 200.0) * 40)
            radius = max(10, min(50, radius))
            
            color = (0, 255, 0) if hand.is_pinching else (255, 255, 255)
            thickness = -1 if hand.is_pinching else 3
            
            cv2.circle(frame, (hand.x, hand.y), radius, color, thickness)
            
            # Draw a small center dot
            cv2.circle(frame, (hand.x, hand.y), 5, (0, 0, 255), -1)
            
        return frame

    def draw(self, frame: cv2.Mat, volumes: list[float], progress: float, is_playing: bool) -> cv2.Mat:
        h, w, _ = frame.shape
        num_tracks = len(self.config.tracks)
        
        if num_tracks == 0:
            cv2.putText(frame, "No Tracks Loaded", (50, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            return frame

        # --- Seek Bar (Bottom 15%) ---
        seek_y_start = int(h * 0.85)
        cv2.rectangle(frame, (0, seek_y_start), (w, h), (30, 30, 30), cv2.FILLED)
        
        # Progress Line
        cv2.line(frame, (50, seek_y_start + 40), (w - 50, seek_y_start + 40), (100, 100, 100), 4)
        curr_x = int(50 + (w - 100) * progress)
        cv2.circle(frame, (curr_x, seek_y_start + 40), 10, (0, 255, 255), cv2.FILLED)
        
        # Time Text
        cv2.putText(frame, "SEEK", (w//2 - 30, seek_y_start + 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        # --- Play/Pause (Top Right) ---
        icon_color = (0, 255, 0) if is_playing else (0, 0, 255)
        cv2.circle(frame, (w - 50, 50), 30, (50, 50, 50), cv2.FILLED)
        if is_playing:
            # Pause Icon
            cv2.rectangle(frame, (w - 60, 35), (w - 53, 65), icon_color, cv2.FILLED)
            cv2.rectangle(frame, (w - 47, 35), (w - 40, 65), icon_color, cv2.FILLED)
        else:
            # Play Icon
            pts = np.array([[w - 60, 35], [w - 60, 65], [w - 35, 50]], np.int32)
            cv2.fillPoly(frame, [pts], icon_color)

        # --- Tracks ---
        col_width = w // num_tracks
        track_area_h = seek_y_start
        
        for i, track in enumerate(self.config.tracks):
            vol = volumes[i] if i < len(volumes) else 0.0
            
            x_start = i * col_width
            x_end = (i + 1) * col_width
            center_x = x_start + col_width // 2
            
            # Draw Divider
            if i < num_tracks - 1:
                cv2.line(frame, (x_end, 0), (x_end, track_area_h), (100, 100, 100), 1)
            
            # Volume Bar
            bar_width = 60
            bar_x_start = center_x - bar_width // 2
            bar_x_end = center_x + bar_width // 2
            bar_top = 100
            bar_bottom = track_area_h - 50
            bar_height = bar_bottom - bar_top
            
            cv2.rectangle(frame, (bar_x_start, bar_top), (bar_x_end, bar_bottom), (50, 50, 50), 3)
            
            fill_height = int(bar_height * vol)
            cv2.rectangle(frame, (bar_x_start, bar_bottom - fill_height), (bar_x_end, bar_bottom), track.color, cv2.FILLED)
            
            label_size = cv2.getTextSize(track.name, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
            label_x = center_x - label_size[0] // 2
            cv2.putText(frame, f"{track.name}", (label_x, bar_top - 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, track.color, 2)
            
            pct_text = f"{int(vol*100)}%"
            pct_size = cv2.getTextSize(pct_text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
            cv2.putText(frame, pct_text, (center_x - pct_size[0]//2, bar_top - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                        
        return frame
