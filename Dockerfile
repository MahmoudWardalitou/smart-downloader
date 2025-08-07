FROM python:3.10-slim

WORKDIR /app

# Install ffmpeg which is required for audio/video conversion
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port the app runs on
EXPOSE 8000

# --- LE NOUVEAU TRUC (FAZA) ---
# Mettre à jour yt-dlp à chaque démarrage, puis lancer l'application.
# Ceci garantit que vous utilisez toujours la dernière version.
CMD ["sh", "-c", "pip install --upgrade yt-dlp && python main.py"]