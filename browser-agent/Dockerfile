FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && playwright install --with-deps chromium
COPY server.py .
ENV BROWSER_PROFILE_DIR=/data/browser-profile
EXPOSE 8000
CMD ["python", "server.py"]
