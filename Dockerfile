FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    MPLBACKEND=Agg

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kod, soru seti ve hazır sonuçlar: --rapor ve grafikler.py API anahtarı olmadan çalışır.
COPY run_eval.py create_dataset.py grafikler.py soru_dataset.xlsx ./
COPY sonuclar/tam ./sonuclar/tam
COPY sonuclar/tam_ilk ./sonuclar/tam_ilk

# API anahtarı imaja girmez; çalıştırırken --env-file .env ile verilir.
ENTRYPOINT ["python"]
CMD ["run_eval.py", "--help"]
