FROM nginx:1.27-alpine
COPY landingpage/nginx.conf /etc/nginx/conf.d/default.conf
WORKDIR /usr/share/nginx/html
COPY landingpage/public/ ./
# Kirim gaya panggung bersama HTML terkompresi agar tampilan awal tidak menunggu lima permintaan.
RUN cat styles.css mascot-frames.css story.css install.css conversation.css > stage.css && \
    awk '/<!-- theme-start -->/{print "<style>"; while ((getline line < "stage.css") > 0) print line; skip=1} \
         /<!-- theme-end -->/{print "</style>"; skip=0; next} !skip' index.html > stage.html && \
    grep -q '^</style>' stage.html && mv stage.html index.html
COPY NAWALA.apk ./
# Tolak APK rusak atau tautan versi lama.
RUN dos2unix NAWALA.sha256 && sha256sum -c NAWALA.sha256 && grep -q "NAWALA.apk?v=$(cut -c1-12 NAWALA.sha256)" index.html
