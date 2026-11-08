FROM alpine:3.22
ENV TZ=Europe/Warsaw
EXPOSE 8000
COPY --from=ghcr.io/astral-sh/uv:alpine /usr/local/bin/uv /usr/local/bin/uvx /bin/
RUN apk add --no-cache git
RUN mkdir project
RUN uv python install cpython-3.13.5-linux-x86_64-musl
ENV PATH="/root/.local/bin:$PATH"
COPY pyproject.toml project/pyproject.toml
COPY main.py project/main.py
COPY LICENSE project/LICENSE
WORKDIR /project
RUN uv sync
CMD [ "uv", "run", "main.py"]
