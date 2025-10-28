FROM python:3.12.5-slim-bookworm
WORKDIR /app

RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock ./
RUN uv --no-cache-dir sync
COPY . .

ENV ENVIRONMENT=dev

CMD ["uv", "run", "python", "bot.py"]