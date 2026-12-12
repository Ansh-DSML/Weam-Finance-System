# FILE: infra/docker/service.Dockerfile
# DOES: One Dockerfile that builds any Python service, selected with the SERVICE build argument.
# HOLDS: Slim Python image, installs requirements.txt, copies services/common and the chosen
#       service, runs uvicorn as a non-root user.
FROM python:3.13-slim
ARG SERVICE
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SERVICE=${SERVICE}
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY services/common /app/services/common
COPY services/${SERVICE} /app/services/${SERVICE}
ENV PYTHONPATH=/app/services/common:/app/services/${SERVICE}
RUN useradd -m app && chown -R app /app
USER app
EXPOSE 8000
CMD ["sh", "-c", "uvicorn ${SERVICE}_service.main:app --host 0.0.0.0 --port 8000"]
