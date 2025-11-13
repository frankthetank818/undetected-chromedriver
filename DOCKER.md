# Docker Setup Guide

This guide explains how to run undetected-chromedriver in Docker and connect to it from your host machine for web scraping.

## Table of Contents
- [Quick Start](#quick-start)
- [Architecture Overview](#architecture-overview)
- [Configuration Options](#configuration-options)
- [Connecting from Host](#connecting-from-host)
- [Troubleshooting](#troubleshooting)

## Quick Start

### Option 1: Using Docker Run

```bash
docker run -d \
  --name undetected-chrome \
  -p 4444:4444 \
  -p 5900:5900 \
  --shm-size=2g \
  -v $(pwd)/downloads:/home/seluser/downloads \
  undetected-chromedriver:latest
```

### Option 2: Using Docker Compose (Recommended)

1. Clone this repository
2. Run docker-compose:

```bash
docker-compose up -d
```

## Architecture Overview

```
┌──────────────────────────┐
│   Your Python Script     │
│   (Host Machine)         │
│   Port: Any              │
└────────┬─────────────────┘
         │ HTTP
         │ http://localhost:4444/wd/hub
         ▼
┌──────────────────────────┐
│   Docker Container       │
│   - Chrome Browser       │
│   - ChromeDriver         │
│   - VNC Server (5900)    │
│   Port: 4444 (WebDriver) │
└────────┬─────────────────┘
         │ HTTPS
         │
         ▼
┌──────────────────────────┐
│   Target Websites        │
└──────────────────────────┘
```

## Configuration Options

### Port Mappings

| Container Port | Host Port | Purpose                           |
|---------------|-----------|-----------------------------------|
| 4444          | 4444      | Selenium WebDriver API            |
| 5900          | 5900      | VNC (optional, for viewing)       |
| 7900          | 7900      | noVNC web interface (optional)    |

### Environment Variables

Add these to your `docker-compose.yml` or `docker run` command:

```yaml
environment:
  - SE_NODE_MAX_SESSIONS=5
  - SE_NODE_SESSION_TIMEOUT=300
  - SE_SCREEN_WIDTH=1920
  - SE_SCREEN_HEIGHT=1080
  - VNC_NO_PASSWORD=1
  - TZ=America/New_York
```

### Volume Mounts

Mount directories for downloads or browser profiles:

```yaml
volumes:
  - ./downloads:/home/seluser/downloads
  - ./chrome-data:/home/seluser/.config/google-chrome
```

### Shared Memory

Chrome requires adequate shared memory. Always set `--shm-size`:

```bash
--shm-size=2g  # 2GB recommended, minimum 1GB
```

## Connecting from Host

### Python Example (undetected-chromedriver)

```python
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import undetected_chromedriver as uc

# Configure Chrome options
chrome_options = Options()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-gpu')

# Connect to Dockerized Chrome
driver = webdriver.Remote(
    command_executor='http://localhost:4444/wd/hub',
    options=chrome_options
)

try:
    # Your scraping code
    driver.get('https://example.com')
    print(driver.title)

finally:
    driver.quit()
```

### Using Different Network IPs

If connecting from another machine on your network:

```python
# Replace localhost with your Docker host IP
driver = webdriver.Remote(
    command_executor='http://10.0.0.19:4444/wd/hub',
    options=chrome_options
)
```

### Connection URLs by Scenario

| Scenario                              | URL                                    |
|---------------------------------------|----------------------------------------|
| Same machine (localhost)              | `http://localhost:4444/wd/hub`         |
| Different machine (local network)     | `http://10.0.0.19:4444/wd/hub`         |
| Docker container to another container | `http://undetected-chrome:4444/wd/hub` |

## Viewing the Browser (VNC)

You can watch the browser in action using VNC:

### Using VNC Client
```bash
# Connect to: localhost:5900
# Password: secret (if configured)
```

### Using noVNC (Web Browser)
```bash
# Open in browser: http://localhost:7900
```

## Advanced Configuration

### Custom Dockerfile

See `Dockerfile` in this repository for building a custom image with undetected-chromedriver pre-installed.

### Multiple Browser Instances

Use Docker Compose to run multiple Chrome instances:

```yaml
services:
  chrome-1:
    image: undetected-chromedriver:latest
    ports:
      - "4444:4444"
    shm_size: 2gb

  chrome-2:
    image: undetected-chromedriver:latest
    ports:
      - "4445:4444"
    shm_size: 2gb
```

### Resource Limits

Prevent containers from consuming too much memory:

```yaml
services:
  chrome:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 2G
        reservations:
          memory: 1G
```

## Troubleshooting

### Container Crashes / OOMKilled

**Problem**: Container stops unexpectedly

**Solution**: Increase shared memory and container memory:
```bash
docker run --shm-size=2g -m 2g ...
```

### Connection Refused

**Problem**: `Cannot connect to http://localhost:4444/wd/hub`

**Solutions**:
1. Verify container is running: `docker ps`
2. Check port mapping: `docker port undetected-chrome`
3. Check firewall settings
4. Use host IP instead of localhost: `http://10.0.0.19:4444`

### Chrome Crashes with "Session Deleted"

**Problem**: Browser crashes during scraping

**Solutions**:
1. Increase `--shm-size` to 2g or higher
2. Add `--disable-dev-shm-usage` to Chrome options
3. Reduce concurrent sessions

### Slow Performance

**Solutions**:
1. Add headless mode: `--headless=new`
2. Disable images: `prefs={'profile.managed_default_content_settings.images': 2}`
3. Reduce screen resolution in environment variables
4. Use dedicated hardware/VPS

### Permissions Issues with Downloads

**Problem**: Cannot download files or access mounted volumes

**Solution**: Fix permissions on mounted directories:
```bash
chmod 777 ./downloads
# or
chown -R 1200:1201 ./downloads  # seluser UID:GID
```

### DNS Resolution Issues

**Problem**: Container cannot resolve domain names

**Solution**: Add DNS servers to docker-compose.yml:
```yaml
services:
  chrome:
    dns:
      - 8.8.8.8
      - 8.8.4.4
```

## Security Considerations

### Network Isolation

Don't expose ports publicly without authentication:

```yaml
ports:
  - "127.0.0.1:4444:4444"  # Only accessible from localhost
```

### Use Selenium Grid with Authentication

For production, consider using Selenium Grid with authentication enabled.

### Regular Updates

Keep your Docker images updated:
```bash
docker-compose pull
docker-compose up -d
```

## Performance Tips

1. **Reuse sessions**: Don't create new drivers for every request
2. **Use connection pooling**: Maintain multiple browser instances
3. **Headless mode**: Faster when you don't need to see the browser
4. **Disable unnecessary features**: Images, CSS, JavaScript (when possible)

## Example Project Structure

```
your-scraper-project/
├── docker-compose.yml
├── scraper.py
├── requirements.txt
├── downloads/          # Mounted volume for downloads
└── chrome-data/        # Mounted volume for browser profiles
```

## Next Steps

- See [INSTALLATION.md](INSTALLATION.md) for local installation
- Check [example/example.py](example/example.py) for usage examples
- Visit [Docker Hub](https://hub.docker.com/r/ultrafunk/undetected-chromedriver) for pre-built images

## Support

- GitHub Issues: [Report bugs or request features](https://github.com/ultrafunkamsterdam/undetected-chromedriver/issues)
- GitHub Discussions: [Ask questions](https://github.com/ultrafunkamsterdam/undetected-chromedriver/discussions)
