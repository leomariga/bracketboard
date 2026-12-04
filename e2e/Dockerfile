# The image version must match @playwright/test in package.json.
FROM mcr.microsoft.com/playwright:v1.65.2-noble
WORKDIR /e2e
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
CMD ["npx", "playwright", "test"]
