FROM public.ecr.aws/docker/library/python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv
COPY app ./app

RUN useradd --system --uid 10001 --no-create-home menu
USER menu

EXPOSE 8080
CMD ["python", "-m", "app"]
