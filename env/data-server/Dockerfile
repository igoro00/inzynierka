FROM node:24-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY src ./src
ENV HOST=0.0.0.0 ADMIN_HOST=0.0.0.0 API_PORT=8100 ADMIN_PORT=8199 SEEDS_DIR=/seeds
EXPOSE 8100 8199
CMD ["node", "src/server.ts"]
