from pathlib import Path

from questionary import text
import typer

from models.options import bitrate_options,res_options,format_options,config_options
from components.components import selection_form,select_path,url_component,trim_component_want
from styles.styles import custom_style
from helpers.helper import parse_time

def _exit_program():
    import typer
    raise typer.Exit(103)

def collect_urls(count:int) -> list[str]:
    """Ask the user for `count` valid URLs and return them as a list."""
    urls = []
    for i in range(count):
        url= url_component(f"Enter URL #{i + 1}: ")
        if not url:
            _exit_program()
        urls.append(url.strip())
    return urls


def batch_config() -> str:
    "Config for Batch Download"
    while True:
        config=selection_form("Select configuration:",config_options,'shared')
        if not config:
            _exit_program()

        if not config['second']:
            continue

        return config['first']
        

def ask_resolution() -> str:
    "Prompts the user for the video resolution"
    while True:
        resolution=selection_form("Select Resolution:",res_options,'best')

        if not resolution:
            _exit_program()

        if not resolution['second']:
            continue

        return resolution['first']

def ask_bitrate() -> str:
    "Prompts the user for the audio Bitrate"
    while True:
        bitrate = selection_form("Select Bitrate:",bitrate_options,'192k')
    
        if not bitrate:
            _exit_program()
    
        if not bitrate['second']:
            continue
    
        return bitrate['first']

def ask_format() ->str:
    "Prompts the user for the Media Format"
    while True:
        media_format = selection_form("Select Format:",format_options,'mp4')
        
        if not media_format:
            _exit_program()
        
        if not media_format['second']:
            continue
        
        return media_format['first']

def ask_trim() ->tuple[float|None,float|None]:
    "Asks whether to trim, returns (start, end) in seconds"
    wants=trim_component_want("Trim a section?")
    if wants is None:
        _exit_program()

    if not wants:
        return None,None

    while True:
        raw_start:str=text("Start (blank = beginning):",style=custom_style).ask()
        if raw_start is None:
            _exit_program()
        raw_end:str=text("End (blank = till the end):",style=custom_style).ask()
        if raw_end is None:
            _exit_program()

        try:
            start=parse_time(raw_start.strip() or None)
            end=parse_time(raw_end.strip() or None)
        except typer.BadParameter as e:
            typer.secho(e.message,fg=typer.colors.BRIGHT_RED)
            continue

        if end is not None and end <= (start or 0):
            typer.secho("End must be greater than start.",fg=typer.colors.BRIGHT_RED)
            continue

        return start,end
    
def ask_output_path(default:str="downloads") -> Path:
    "Makes the directory for the users save location"
    save_dir = select_path(
    message="Select Download Directory:",
    default=default
)

    if save_dir is None:
        _exit_program()

    save_dir.mkdir(parents=True, exist_ok=True)
    return save_dir
