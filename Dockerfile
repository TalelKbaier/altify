FROM python:3.12-slim

# Prevent Python from writing .pyc files and force stdout/stderr to be unbuffered
ENV PYTHONDONTWRITEBYTECODE=1 \
	PYTHONUNBUFFERED=1

WORKDIR /app

# System dependencies (Pillow, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
	build-essential \
	libjpeg62-turbo-dev \
	zlib1g-dev \
	libwebp-dev \
	&& rm -rf /var/lib/apt/lists/*

# Install Python deps first for better caching
COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip \
	&& pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . /app

# Ensure entrypoint is executable
RUN chmod +x docker/entrypoint.sh

EXPOSE 8000

# Default: run Django's development server (you can override with gunicorn in CMD)
ENTRYPOINT ["docker/entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

