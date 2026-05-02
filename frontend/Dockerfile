FROM node:20-alpine

# Set working directory
WORKDIR /app

# Install pnpm
RUN npm install -g pnpm

# Copy package files
COPY package.json package-lock.json* pnpm-lock.yaml* ./

# Install dependencies
# Use --no-frozen-lockfile if pnpm-lock.yaml doesn't exist
RUN if [ -f pnpm-lock.yaml ]; then \
      pnpm install --frozen-lockfile; \
    else \
      pnpm install; \
    fi

# Copy application code
COPY . .

# Expose port
EXPOSE 3000

# Development command (will be overridden in docker-compose)
CMD ["pnpm", "dev"]

# Made with Bob
