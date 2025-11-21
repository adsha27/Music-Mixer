import cv2
import sys

from .config import AppConfig, TrackConfig
from .vision import HandTracker
from .audio import AudioManager
from .ui import InterfaceRenderer
from .separator import StemSeparator

def main():
    config = AppConfig()
    separator = StemSeparator(config.input_dir, config.output_dir)
    
    # 1. Check for Input
    input_file = separator.check_for_input()
    if not input_file:
        print(f"No MP3 found in {config.input_dir}. Please add a file.")
        # Create dummy config for UI to show something? Or just exit?
        # Let's exit for now as per requirement "I will add the song... before running"
        sys.exit(1)
        
    # 2. Separate Stems
    stems = separator.separate(input_file)
    if not stems:
        print("Failed to separate stems.")
        sys.exit(1)
        
    # 3. Configure Tracks
    colors = [
        (255, 0, 0),   # Blue
        (0, 255, 0),   # Green
        (0, 0, 255),   # Red
        (255, 255, 0), # Cyan
        (255, 0, 255), # Magenta
        (0, 255, 255)  # Yellow
    ]
    
    for i, (name, path) in enumerate(stems.items()):
        color = colors[i % len(colors)]
        config.tracks.append(TrackConfig(name, str(path), color))
        
    # Initialize Modules
    try:
        cap = cv2.VideoCapture(config.camera_index)
        tracker = HandTracker(config)
        audio = AudioManager(config)
        renderer = InterfaceRenderer(config)
    except Exception as e:
        print(f"Initialization Error: {e}")
        sys.exit(1)

    print("Gestural Audio Mixer Started. Press 'q' to exit.")

    pause_debounce = 0
    
    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to read from camera.")
            break
            
        frame = cv2.flip(frame, 1)
        
        # Process Vision
        frame, hands = tracker.process(frame)
        
        # Update Audio Logic
        h, w, _ = frame.shape
        num_tracks = len(config.tracks)
        seek_y_start = int(h * 0.85)
        
        if pause_debounce > 0:
            pause_debounce -= 1
        
        for hand in hands:
            # 1. Play/Pause (Top Right Corner)
            if hand.x > w - 100 and hand.y < 100:
                if hand.is_pinching and pause_debounce == 0:
                    audio.toggle_playback()
                    pause_debounce = 30 # 1 second debounce
                    
            # 2. Seek Bar (Bottom 15%)
            elif hand.y > seek_y_start:
                if hand.is_pinching:
                    # Map X to progress 0.0 - 1.0
                    # Margin of 50px
                    progress = (hand.x - 50) / (w - 100)
                    audio.seek(progress)
                    
            # 3. Volume Control (Main Area)
            elif num_tracks > 0:
                if hand.is_pinching:
                    col_width = w // num_tracks
                    col_index = int(hand.x // col_width)
                    col_index = max(0, min(col_index, num_tracks - 1))
                    
                    # Re-calculate normalized Y for the track area (top to seek_start)
                    track_area_h = seek_y_start
                    margin = 50
                    # Map y from [margin, track_area_h - 50] to [1, 0]
                    vol_y_bottom = track_area_h - 50
                    vol_y_top = margin
                    
                    vol = 1.0 - ((hand.y - vol_y_top) / (vol_y_bottom - vol_y_top))
                    vol = max(0.0, min(1.0, vol))
                    
                    audio.set_target_volume(col_index, vol)
        
        # Render UI
        frame = renderer.draw(frame, audio.current_volumes, audio.get_progress(), audio.is_playing)
        frame = renderer.draw_hands(frame, hands)
        
        cv2.imshow("Gestural Audio Mixer Pro", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            audio.close()
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
