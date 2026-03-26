FROM repo/ds-docker-dev-local/python:3.12.10

# Create a user with a home directory
RUN groupadd -g 5130 dns-api && \
    useradd -u 5130 -g dns-api -m -d /app dns-api

WORKDIR /app

COPY /pip.conf /etc/pip.conf

RUN pip install -U pip setuptools

RUN pip install poetry

COPY . .

RUN poetry config certificates.artifactory.cert false

RUN poetry config certificates.cts.cert false

RUN poetry config certificates.ofek-local.cert false

RUN poetry config virtualenvs.in-project true

RUN poetry install --no-interaction --no-dev

# Change ownership of /app to dns-api
RUN chown -R dns-api:dns-api /app

CMD ["poetry", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
