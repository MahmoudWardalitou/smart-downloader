import os
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO
import yt_dlp
import zipfile
import shutil
from pathlib import Path
import logging
import re
import tempfile
import time
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

recent_downloads = []
RECENT_DOWNLOADS_LIMIT = 10

def sanitize_filename(filename: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", filename).strip()

def format_bytes(b):
    if b is None: return "0 B"
    if b < 1024: return f"{b} B"
    elif b < 1024**2: return f"{b/1024:.2f} KB"
    elif b < 1024**3: return f"{b/1024**2:.2f} MB"
    else: return f"{b/1024**3:.2f} GB"

def format_speed(s):
    if s is None: return "0 B/s"
    return f"{format_bytes(s)}/s"

def progress_hook(d):
    if d['status'] == 'downloading':
        percent = float(d.get('_percent_str', '0%').strip().replace('%', ''))
        eta = d.get('eta', '--:--')
        speed = format_speed(d.get('speed'))
        downloaded = format_bytes(d.get('downloaded_bytes'))
        total = format_bytes(d.get('total_bytes') or d.get('total_bytes_estimate'))
        
        socketio.emit('progress_update', {
            'percent': percent,
            'eta': eta,
            'speed': speed,
            'downloaded': downloaded,
            'total': total,
            'status': 'Downloading...'
        })
    elif d['status'] == 'finished':
        socketio.emit('progress_update', {
            'percent': 100,
            'status': 'Finalizing...',
            'eta': '00:00',
            'speed': 'N/A',
            'downloaded': '',
            'total': ''
        })

# --- FIX : La fonction accepte maintenant un répertoire de sortie optionnel ---
def download_video(url: str, format_type: str, quality: str, output_dir: Path = DOWNLOAD_DIR) -> tuple[str, str]:
    ydl_opts = {
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'progress_hooks': [progress_hook],
        'socket_timeout': 30,
        'no-overwrites': True,
        'retries': 10,
        'fragment_retries': 10,
        'ignoreerrors': True,
    }

    if format_type == 'mp3':
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': quality.replace('kbps', ''),
            }],
        })
    else:
        ydl_opts.update({
            'format': f'bestvideo[height<={quality.replace("p", "")}][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'merge_output_format': 'mp4',
        })

    try:
        before_files = set(output_dir.iterdir())
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'video')

        after_files = set(output_dir.iterdir())
        new_files = after_files - before_files

        original_filepath = None
        if not new_files:
            logging.warning("No new file created, likely because it already exists.")
            ext = '.mp3' if format_type == 'mp3' else '.mp4'
            sanitized_title_path = output_dir / f"{sanitize_filename(title)}{ext}"
            if sanitized_title_path.exists():
                 original_filepath = sanitized_title_path
            else:
                raise Exception("Download did not result in a new file and existing file not found.")
        else:
            original_filepath = max(new_files, key=lambda p: p.stat().st_mtime)

        safe_basename = sanitize_filename(title)
        safe_filename = f"{safe_basename}{original_filepath.suffix}"
        final_filepath = output_dir / safe_filename
        
        if original_filepath != final_filepath:
            shutil.move(original_filepath, final_filepath)
        
        logging.info(f"File successfully downloaded and saved as: {final_filepath}")
        return str(final_filepath), title

    except Exception as e:
        logging.error(f"Download failed for {url}: {e}")
        raise

def add_recent_download(name, original_title, format_type, quality):
    recent_downloads.insert(0, {
        'name': name,
        'originalTitle': original_title,
        'format': format_type,
        'quality': quality,
        'date': time.strftime('%Y-%m-%d %H:%M:%S')
    })
    if len(recent_downloads) > RECENT_DOWNLOADS_LIMIT:
        recent_downloads.pop()

@socketio.on('start_download_single')
def handle_start_download_single(data):
    url = data.get('url')
    format_type = data.get('format', 'mp4')
    quality = data.get('quality', '720p')

    if not url:
        socketio.emit('download_error', {'error': 'URL is required'})
        return

    try:
        final_filepath, title = download_video(url, format_type, quality)
        
        if not os.path.exists(final_filepath):
            socketio.emit('download_error', {'error': f"Downloaded file not found at path: {final_filepath}"})
            return
        
        safe_filename = os.path.basename(final_filepath)
        add_recent_download(safe_filename, title, format_type, quality)
        
        socketio.emit('download_ready', {
            'url': f"/downloads/{safe_filename}",
            'filename': safe_filename
        })
        
    except Exception as e:
        logging.error(f"Download failed: {e}")
        socketio.emit('download_error', {'error': str(e)})

# --- FIX : La logique de cette fonction est corrigée ---
@socketio.on('start_download_batch')
def handle_start_download_batch(data):
    urls = data.get('urls', [])
    format_type = data.get('format', 'mp4')
    quality = data.get('quality', '720p')

    if not urls or not isinstance(urls, list):
        socketio.emit('download_error', {'error': 'A list of URLs is required'})
        return

    temp_dir = Path(tempfile.mkdtemp())
    try:
        downloaded_files_paths = []
        for url in urls:
            try:
                # On télécharge directement dans le dossier temporaire
                final_filepath, title = download_video(url, format_type, quality, output_dir=temp_dir)
                safe_filename = os.path.basename(final_filepath)
                
                # Plus besoin de déplacer le fichier, on ajoute son chemin à la liste
                downloaded_files_paths.append(final_filepath)
                add_recent_download(safe_filename, title, format_type, quality)
            except Exception as e:
                logging.warning(f"Skipping failed download for {url}: {e}")
                continue

        if not downloaded_files_paths:
            socketio.emit('download_error', {'error': 'No videos could be downloaded.'})
            return

        zip_name = f"batch_download_{int(time.time())}.zip"
        zip_path = DOWNLOAD_DIR / zip_name

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for f_path in downloaded_files_paths:
                zipf.write(f_path, os.path.basename(f_path))
        
        socketio.emit('download_ready', {
            'url': f"/downloads/{zip_name}",
            'filename': zip_name
        })
        
    except Exception as e:
        logging.error(f"Batch download failed: {e}")
        socketio.emit('download_error', {'error': str(e)})
    finally:
        shutil.rmtree(temp_dir)


@app.route("/api/recent-downloads")
def api_recent_downloads():
    return jsonify({"history": recent_downloads})

@app.route("/downloads/<filename>")
def serve_download(filename):
    return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=8000, debug=True, allow_unsafe_werkzeug=True)