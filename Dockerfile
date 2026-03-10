FROM python:3.12-slim

WORKDIR /service

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/service/src
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_DEFAULT_TIMEOUT=180

COPY src/requirements.txt /tmp/requirements.txt
RUN pip install --retries 10 --no-cache-dir -r /tmp/requirements.txt

COPY src /service/src
COPY tests /service/tests
COPY scripts /service/scripts
COPY examples /service/examples

CMD ["uvicorn", "stealth_browser_framework.api:create_app", "--factory", "--host", "0.0.0.0", "--port", "8080"]
