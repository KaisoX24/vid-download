from dataclasses import dataclass
from pathlib import Path
from errors.errors import FetchError

@dataclass
class config:
    file_type:str
    selected_res:str|None
    audio_quality:str|None
    
@dataclass
class url_info(config):
    url:str
    output_path:Path

@dataclass
class task_completion:
    url:str
    success:bool
    error_type:FetchError|None
    message:str|None

