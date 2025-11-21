# Gestural Audio Mixer (Professional Edition)

A touchless, AI-powered audio mixer that allows you to control individual instrument stems of any song using hand gestures.

## Features

-   **AI Stem Separation**: Automatically separates any MP3 into Vocals, Drums, Bass, and Other using `demucs`.
-   **Touchless Control**: Use computer vision to control volume sliders without touching the screen.
-   **Pinch Interaction**: Precise control using "Pinch" gestures (Thumb + Index Finger) to grab sliders.
-   **Real-time Mixing**: Custom audio engine for low-latency mixing and synchronization.
-   **Seeking**: Scrub through the song using a virtual timeline.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd "Music mixer"
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    pip install sounddevice scipy demucs soundfile
    ```

3.  **Install FFmpeg**:
    -   **Mac**: `brew install ffmpeg`
    -   **Windows**: Download and add to PATH.
    -   **Linux**: `sudo apt install ffmpeg`

## Usage

1.  **Add Music**:
    -   Place your MP3 files into the `input/` directory.
    -   Example: `input/my_song.mp3`

2.  **Run the Application**:
    ```bash
    python -m src.main
    ```

3.  **Wait for Processing**:
    -   The first time you run a song, the AI will separate it into stems. This can take a few minutes depending on your hardware.
    -   Subsequent runs of the same song will be instant.

## Controls

**IMPORTANT**: All interactions require a **PINCH** gesture (touching your Index Finger tip to your Thumb tip).

### Volume Control
-   **Action**: Pinch your hand over a vertical column.
-   **Feedback**: A green circle appears on your hand.
-   **Control**: Move your hand **Up** to increase volume (100%) or **Down** to decrease volume (0%).

### Seeking
-   **Action**: Pinch your hand in the **Bottom 15%** of the screen (the dark grey bar).
-   **Control**: Drag your hand **Left** or **Right** to scrub through the timeline.

### Play / Pause
-   **Action**: Pinch the **Play/Pause Icon** in the top-right corner.
-   **Control**: Toggles playback.

## Troubleshooting

-   **"No MP3 found"**: Ensure your file ends in `.mp3` and is located in the `input/` folder.
-   **Audio Stuttering**:
    -   Close other heavy applications.
    -   Increase the `blocksize` in `src/audio.py` if necessary.
-   **Pinch Not Detected**:
    -   Ensure your hand is clearly visible to the camera.
    -   Avoid extreme lighting conditions (too dark or too bright).
-   **ImportError: TorchCodec**:
    -   Ensure `soundfile` is installed: `pip install soundfile`.

## Architecture

-   **`src/main.py`**: Entry point and orchestration.
-   **`src/separator.py`**: Wraps `demucs` for stem separation.
-   **`src/audio.py`**: Custom `sounddevice` + `numpy` mixer.
-   **`src/vision.py`**: MediaPipe wrapper for hand tracking and pinch detection.
-   **`src/ui.py`**: OpenCV-based rendering engine.
