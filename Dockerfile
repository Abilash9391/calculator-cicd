FROM python:3.12-slim

WORKDIR /app
COPY calculator/ ./calculator/

# Run as a non-root user
RUN useradd --create-home appuser
USER appuser

ENTRYPOINT ["python", "-m", "calculator"]
CMD ["--help"]
