from dataclasses import dataclass, field
from typing import List, Tuple

@dataclass
class TrackConfig:
    name: str
    path: str
    color: Tuple[int, int, int]
    side: str = 'center' # 'left', 'right', 'center' (for now unused, will calculate dynamically)

@dataclass
class AppConfig:
    camera_index: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    sample_rate: int = 44100
    smoothing_factor: float = 0.1
    
    input_dir: str = "input"
    output_dir: str = "output"
    
    # Gesture Config
    pinch_threshold: float = 40.0
    smoothing_factor: float = 0.5
    
    tracks: List[TrackConfig] = field(default_factory=list)
