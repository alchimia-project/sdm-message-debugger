FROM python:3.11-slim

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends pkg-config python3-dev default-libmysqlclient-dev build-essential

WORKDIR /app

# Install Python dependencies
COPY requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

## Copy application code
COPY ./mycode ./mycode

## Generate build information file
ARG MY_APP_VERSION
RUN echo "${MY_APP_VERSION};" "$(date)" > build_info.txt

CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:80", "mycode:create_app()"]
