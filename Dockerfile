FROM ghcr.io/astral-sh/uv@sha256:7e399e6f9518cf9e20a9db48a0eb0c621da2f7b134aa2b33229252a6105d61b3

ADD . /opt
WORKDIR /opt
RUN uv sync --frozen

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]