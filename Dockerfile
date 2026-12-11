FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8000
# кнопка «phpMyAdmin» в шапке сайта ведёт сюда (на Bult)
ENV PHPMYADMIN_URL=https://phpmyadmin-project-01-ran.fin1.bult.app/
EXPOSE 8000
CMD ["python", "app.py", "--demo"]
