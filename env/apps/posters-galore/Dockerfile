# [bench] Obraz jednego wariantu interfejsu Posters Galore.
# Wariant wybierany jest na etapie budowania (VITE_UI_VARIANT), więc nie da się go odczytać
# z adresu strony ani z jej tytułu (WN-03).
FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
ARG VITE_UI_VARIANT=A
ENV VITE_UI_VARIANT=$VITE_UI_VARIANT NODE_ENV=production
RUN npm run build && rm -f dist/stats.html dist/mockServiceWorker.js

FROM nginx:1.29-alpine
COPY bench/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
