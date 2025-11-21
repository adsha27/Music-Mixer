import sounddevice as sd
import soundfile as sf
import numpy as np
from typing import List
from .config import AppConfig

class AudioManager:
    def __init__(self, config: AppConfig):
        self.config = config
        self.tracks_data: List[np.ndarray] = []
        self.current_volumes: List[float] = []
        self.target_volumes: List[float] = []
        
        self.sample_rate = config.sample_rate
        self.current_frame = 0
        self.total_frames = 0
        self.is_playing = True
        
        self.stream = None
        self._load_tracks()

    def _load_tracks(self):
        if not self.config.tracks:
            return

        print(f"Loading {len(self.config.tracks)} stems into RAM...")
        max_len = 0
        
        # Load all tracks into memory
        for track_conf in self.config.tracks:
            try:
                data, sr = sf.read(track_conf.path, dtype='float32')
                if sr != self.sample_rate:
                    # Resample would be ideal here, but for now assume matching SR
                    print(f"Warning: SR mismatch for {track_conf.name}")
                
                # Ensure stereo
                if data.ndim == 1:
                    data = np.column_stack((data, data))
                
                self.tracks_data.append(data)
                self.current_volumes.append(0.0)
                self.target_volumes.append(0.0)
                max_len = max(max_len, len(data))
            except Exception as e:
                print(f"Error loading {track_conf.name}: {e}")

        self.total_frames = max_len
        
        # Pad tracks to same length
        for i in range(len(self.tracks_data)):
            curr_len = len(self.tracks_data[i])
            if curr_len < max_len:
                pad_width = ((0, max_len - curr_len), (0, 0))
                self.tracks_data[i] = np.pad(self.tracks_data[i], pad_width)

        # Start Stream
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=2,
            callback=self._audio_callback,
            blocksize=2048
        )
        self.stream.start()

    def _audio_callback(self, outdata, frames, time, status):
        if status:
            print(status)
            
        if not self.is_playing:
            outdata.fill(0)
            return

        remaining = self.total_frames - self.current_frame
        if remaining <= 0:
            # Loop
            self.current_frame = 0
            remaining = self.total_frames
            
        chunk_size = min(frames, remaining)
        
        # Mix
        mixed = np.zeros((chunk_size, 2), dtype='float32')
        
        for i, track in enumerate(self.tracks_data):
            # Apply volume smoothing
            diff = self.target_volumes[i] - self.current_volumes[i]
            self.current_volumes[i] += diff * self.config.smoothing_factor
            
            # Add to mix
            mixed += track[self.current_frame : self.current_frame + chunk_size] * self.current_volumes[i]
            
        # Write to output
        outdata[:chunk_size] = mixed
        
        if chunk_size < frames:
            outdata[chunk_size:] = 0
            self.current_frame = 0 # Loop immediately
            
        self.current_frame += chunk_size

    def set_target_volume(self, track_index: int, volume: float):
        if 0 <= track_index < len(self.target_volumes):
            self.target_volumes[track_index] = volume

    def seek(self, progress: float):
        """Seek to progress (0.0 to 1.0)"""
        self.current_frame = int(progress * self.total_frames)
        self.current_frame = max(0, min(self.current_frame, self.total_frames - 1))

    def toggle_playback(self):
        self.is_playing = not self.is_playing

    def get_progress(self) -> float:
        if self.total_frames == 0:
            return 0.0
        return self.current_frame / self.total_frames
        
    def close(self):
        if self.stream:
            self.stream.stop()
            self.stream.close()
