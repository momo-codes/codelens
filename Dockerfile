FROM python:3.14-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1
COPY requirements.txt models.py ./
RUN pip install --no-cache-dir -r requirements.txt && python models.py
COPY *.py index.html ./
COPY sample/ sample/
RUN python semantic.py --build
ENV CODELENS_OLLAMA=http://host.docker.internal:11434
EXPOSE 8000
CMD ["python","-m","uvicorn","api:app","--host","0.0.0.0","--port","8000"]
