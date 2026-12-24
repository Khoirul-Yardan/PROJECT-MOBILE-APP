FROM nginx:1.27-alpine
COPY landingpage/nginx.conf /etc/nginx/conf.d/default.conf
WORKDIR /usr/share/nginx/html
COPY landingpage/public/ ./
COPY NAWALA.apk ./
# Tolak APK rusak atau tautan versi lama.
RUN dos2unix NAWALA.sha256 && sha256sum -c NAWALA.sha256 && grep -q "NAWALA.apk?v=$(cut -c1-12 NAWALA.sha256)" index.html
