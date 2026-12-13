from questionary import Choice

res_options = [
    Choice("Best — Highest available quality", value="best"),
    Choice("480p — Standard definition", value="480p"),
    Choice("720p — High definition", value="720p"),
    Choice("1080p — Full HD", value="1080p"),
]

format_options = [
    Choice("MP4 — Video Format", value="mp4"),
    Choice("MP3 — Audio Format", value="mp3"),
]

bitrate_options = [
    Choice("128k — Standard audio bitrate", value="128k"),
    Choice("192k — High-quality audio bitrate", value="192k"),
    Choice("256k — Very high-quality audio bitrate", value="256k"),
    Choice("320k — Highest-quality audio bitrate", value="320k"),
]

config_options=[
    Choice("SHARED — All Urls share settings ", value="shared"),
    Choice("PER-URL — Per URL own settings", value="unique"),
]

