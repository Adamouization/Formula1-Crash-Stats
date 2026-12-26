FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.24 /uv /bin/uv
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY manage.py ./
COPY app/ app/
ENV PATH="/srv/.venv/bin:$PATH" DJANGO_DEBUG=0
RUN DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput
USER nobody
CMD ["gunicorn", "--no-control-socket", "--bind", "0.0.0.0:8080", "app.wsgi:application"]
