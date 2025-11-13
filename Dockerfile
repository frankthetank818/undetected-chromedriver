# Dockerfile for undetected-chromedriver with Selenium Server
FROM python:3.11-slim-bullseye

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    DISPLAY=:99 \
    SCREEN_WIDTH=1920 \
    SCREEN_HEIGHT=1080 \
    SCREEN_DEPTH=24 \
    TZ=UTC

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    gnupg2 \
    unzip \
    xvfb \
    x11vnc \
    fluxbox \
    dbus-x11 \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Google Chrome
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Create user for running Chrome (Chrome doesn't like running as root)
RUN groupadd -r seluser && useradd -r -g seluser -G audio,video seluser \
    && mkdir -p /home/seluser/Downloads /app \
    && chown -R seluser:seluser /home/seluser /app

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt* ./
RUN pip install --no-cache-dir selenium && \
    pip install --no-cache-dir undetected-chromedriver

# Copy application code (if running as standalone)
COPY . .

# Install the package if setup.py exists
RUN if [ -f setup.py ]; then pip install -e .; fi

# Create startup script
RUN echo '#!/bin/bash\n\
export DISPLAY=:99\n\
Xvfb :99 -screen 0 ${SCREEN_WIDTH}x${SCREEN_HEIGHT}x${SCREEN_DEPTH} -ac +extension GLX +render -noreset &\n\
XVFB_PID=$!\n\
x11vnc -display :99 -forever -shared -rfbport 5900 -passwd secret &\n\
X11VNC_PID=$!\n\
fluxbox -display :99 &\n\
FLUXBOX_PID=$!\n\
echo "Starting Selenium Server..."\n\
exec python -m selenium.webdriver.common.service --port 4444\n\
' > /app/start.sh && chmod +x /app/start.sh

# Alternative: Python-based Selenium server script
RUN echo 'from selenium import webdriver\n\
from selenium.webdriver.chrome.service import Service\n\
from selenium.webdriver.chrome.options import Options\n\
import undetected_chromedriver as uc\n\
from flask import Flask, request, jsonify\n\
import os\n\
\n\
app = Flask(__name__)\n\
\n\
@app.route("/wd/hub/session", methods=["POST"])\n\
def create_session():\n\
    """Create new browser session"""\n\
    # This is a simplified example\n\
    # For production, use actual Selenium Grid\n\
    return jsonify({"status": 0, "sessionId": "example"})\n\
\n\
if __name__ == "__main__":\n\
    app.run(host="0.0.0.0", port=4444)\n\
' > /app/server.py

# Expose ports
# 4444: Selenium WebDriver
# 5900: VNC server
EXPOSE 4444 5900

# Switch to non-root user
USER seluser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:4444/status || exit 1

# Default command
CMD ["/bin/bash", "/app/start.sh"]
