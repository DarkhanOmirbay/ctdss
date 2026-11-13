FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci

FROM node:22-alpine AS build
WORKDIR /app
# rewrites are compiled at build time, so the API address must be known here
ARG WARD_API_INTERNAL_URL=http://api:8000
ARG NEXT_PUBLIC_DEMO_PATIENT_PASSWORD=""
ARG NEXT_PUBLIC_DEMO_CLINICIAN_PASSWORD=""
ENV WARD_API_INTERNAL_URL=$WARD_API_INTERNAL_URL \
    NEXT_PUBLIC_DEMO_PATIENT_PASSWORD=$NEXT_PUBLIC_DEMO_PATIENT_PASSWORD \
    NEXT_PUBLIC_DEMO_CLINICIAN_PASSWORD=$NEXT_PUBLIC_DEMO_CLINICIAN_PASSWORD \
    NEXT_TELEMETRY_DISABLED=1
COPY --from=deps /app/node_modules ./node_modules
COPY . .
# public/ is optional (git does not keep empty folders) but the runner stage copies it
RUN mkdir -p public && npm run build

FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0
RUN addgroup -S nextjs && adduser -S nextjs -G nextjs
COPY --from=build --chown=nextjs:nextjs /app/.next/standalone ./
COPY --from=build --chown=nextjs:nextjs /app/.next/static ./.next/static
COPY --from=build --chown=nextjs:nextjs /app/public ./public
USER nextjs
EXPOSE 3000
HEALTHCHECK --interval=10s --timeout=5s --start-period=20s --retries=10 \
  CMD wget -qO /dev/null http://127.0.0.1:3000/login || exit 1
CMD ["node", "server.js"]
