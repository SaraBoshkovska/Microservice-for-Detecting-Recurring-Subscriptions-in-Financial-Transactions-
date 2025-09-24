# app/Dockerfile
#se simnuva lightweight Python image
FROM python:3.10-slim

# install OS deps for psycopg2 / asyncpg
#se instaliraat system biblioteki koi se potrebni za database drivers
RUN apt-get update \
  && apt-get install -y --no-install-recommends gcc libpq-dev \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /code

# copy just the requirements file from your app folder. 
COPY backend/requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

# now copy everything (this brings in app/, config/, main.py, etc)
COPY . .

# expose and launch uvicorn looking at the app package
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
