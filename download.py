import time
from pathlib import Path
import yt_dlp
from yt_dlp.utils import DownloadError,download_range_func

from errors.check_errors import classify_download_errors
from errors.errors import DownloadFailure

def progress_hook(d, progress_callback=None, status_callback=None, state=None):
    "Handles yt-dlp progress updates safely, throttled to avoid UI spam."
    now = time.time()

    if state and now - state["last_update"] < 0.2:
        return

    if state:
        state["last_update"] = now

    if d["status"] == "downloading":
        downloaded = d.get("downloaded_bytes", 0)
        total = d.get("total_bytes") or d.get("total_bytes_estimate")

        if total:
            percent = min(downloaded / total, 1.0)
            if progress_callback:
                progress_callback(percent)
            percent_text = f"{percent * 100:.1f}%"
        else:
            percent_text = "Calculating..."

        speed = d.get("speed") or 0
        eta = d.get("eta")

        if status_callback:
            status_callback(
                f"{percent_text} | "
                f"{downloaded / 1e6:.1f} MB | "
                f"{speed / 1e6:.1f} MB/s | "
                f"ETA: {eta if eta else 'N/A'}"
            )


def download_video(
    url:str,
    selected_res:str="best",
    audio_quality:str="192k",
    file_type:str="mp4",
    output_path:str="downloads",
    start:float|None=None,
    end:float|None=None,
    progress_callback=None,
    status_callback=None,
):
    "Downloads a single URL as mp4 or mp3 via yt-dlp"

    Path(output_path).mkdir(parents=True, exist_ok=True)

    res_sort = {
        "best": [],
        "480p": ["res:480"],
        "720p": ["res:720"],
        "1080p": ["res:1080"],
    }

    audio_map = {
        "128k": "128",
        "192k": "192",
        "256k": "256",
        "320k": "320",
    }

    ydl_opts = {
        "outtmpl": f"{output_path}/%(title).200s_%(id)s.%(ext)s",
        "restrictfilenames": True,
        "noplaylist": True,
        "quiet": True,
        "verbose":False
    }

    if start is not None or end is not None:
        ydl_opts['download_ranges']=download_range_func(
            None,[(start or 0,end if end is not None else float("inf"))]
        )

    if file_type == "mp4":
        ydl_opts.update(
            {   
                "format" : "bestvideo+bestaudio/best",
                "format_sort": res_sort[selected_res],
                "merge_output_format": "mp4",
                "postprocessors": [
                    {
                        "key": "FFmpegVideoConvertor",
                        "preferedformat": "mp4",  
                    }
                ],
                
                "postprocessor_args": {
                    "videoconvertor": ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"],
                },
            }
        )

    elif file_type == "mp3":
        ydl_opts.update(
            {
                "format": "bestaudio/best",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": audio_map.get(audio_quality, "192"),
                    }
                ],
            }
        )

    state = {"last_update": 0}
    ydl_opts["progress_hooks"] = [
        lambda d: progress_hook(
            d,
            progress_callback=progress_callback,
            status_callback=status_callback,
            state=state,
        )
    ]

    if status_callback:
        status_callback("Starting download...")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except DownloadError as e:
        raise DownloadFailure(classify_download_errors(e),str(e)) from e

    if progress_callback:
        progress_callback(1.0)
    if status_callback:
        status_callback("Download complete!")

def expand_playlist(url:str)->list[str]:
    "Returns the video urls in a playlist"
    
    opts={"extract_flat":"in_playlist","quiet":True,"noplaylist":True}
    try:
        with yt_dlp.YoutubeDL(opts)as ydl:
            info=ydl.extract_info(url,download=False)

    except DownloadError as e:
        raise DownloadFailure(classify_download_errors(e),str(e)) from e

    if info.get("_type")!="playlist":
        return [url]

    return [entry['url'] for entry in info['entries'] if entry]
