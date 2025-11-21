import os

import shutil
from pathlib import Path
from typing import List, Dict

class StemSeparator:
    def __init__(self, input_dir: str = "input", output_dir: str = "output"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.model = "htdemucs" # High quality, fast hybrid transformer

    def check_for_input(self) -> Path:
        """Checks input directory for mp3 files. Returns first found."""
        for file in self.input_dir.glob("*.mp3"):
            return file
        return None

    def separate(self, input_file: Path) -> Dict[str, Path]:
        """
        Separates audio file into stems.
        Returns dictionary mapping stem name to file path.
        """
        song_name = input_file.stem
        output_path = self.output_dir / self.model / song_name
        
        # Check if already separated and valid
        if output_path.exists():
            stems = self._get_stems(output_path)
            if len(stems) >= 4: # Expecting at least 4 stems (vocals, drums, bass, other)
                print(f"Found existing separation for {song_name}")
                return stems
            else:
                print(f"Found incomplete separation for {song_name}. Re-running...")
                shutil.rmtree(output_path) # Clean up partial run

        print(f"Separating {input_file.name}... This may take a while.")
        
        try:
            # Import here to avoid startup overhead if not needed
            import torchaudio
            from demucs.separate import main as demucs_main
            import sys
            
            # Force soundfile backend if available
            try:
                if hasattr(torchaudio, "set_audio_backend"):
                    torchaudio.set_audio_backend("soundfile")
            except Exception:
                pass

            # MONKEY PATCH: torchaudio.save is broken on some systems/versions without torchcodec.
            # We will replace it with a wrapper around soundfile.write.
            import soundfile as sf
            import torch
            
            original_save = torchaudio.save
            
            def patched_save(filepath, src, sample_rate, **kwargs):
                # src is likely (Channels, Time). soundfile wants (Time, Channels)
                if isinstance(src, torch.Tensor):
                    src = src.detach().cpu().numpy()
                
                if src.ndim == 2 and src.shape[0] < src.shape[1]:
                    src = src.T
                    
                sf.write(filepath, src, sample_rate)
                
            torchaudio.save = patched_save
            print("Monkey-patched torchaudio.save to use soundfile directly.")
            
            # Construct args mimicking CLI
            args = [
                "-n", self.model,
                "--out", str(self.output_dir),
                str(input_file)
            ]
            
            # We need to capture stdout/stderr to avoid cluttering or handle errors
            demucs_main(args)
            
            # Restore original just in case
            torchaudio.save = original_save
            
            return self._get_stems(output_path)
            
        except Exception as e:
            print(f"Error running Demucs: {e}")
            import traceback
            traceback.print_exc()
            return {}

    def _get_stems(self, path: Path) -> Dict[str, Path]:
        stems = {}
        for file in path.glob("*.wav"):
            stems[file.stem] = file
        return stems
