FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e . && pip install --no-cache-dir 'streamlit>=1.40,<2'
EXPOSE 8501
CMD ["streamlit","run","src/foodlife/dashboard.py","--server.address=0.0.0.0"]
