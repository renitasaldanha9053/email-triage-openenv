FROM python:3.10

RUN useradd -m -u 1000 user
USER user

WORKDIR /app
ENV PATH="/home/user/.local/bin:$PATH"

COPY --chown=user requirements.txt requirements.txt

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY --chown=user . /app

EXPOSE 7860

CMD ["python", "-m", "server.app"]