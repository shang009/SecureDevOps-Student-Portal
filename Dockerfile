FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 BIND_HOST=0.0.0.0
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY templates/index.html templates/students.html templates/grades.html templates/error.html templates/login.html templates/
USER 10001:10001
EXPOSE 5001
CMD ["python", "app.py"]
