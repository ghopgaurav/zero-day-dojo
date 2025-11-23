FROM node:18-slim

WORKDIR /app

# Copy package files
COPY shadow-engineer/package.json ./
COPY shadow-engineer/backend ./backend
COPY shadow-engineer/frontend ./frontend
COPY shadow-engineer/mcp-tools ./mcp-tools
COPY shadow-engineer/data ./data

# Install dependencies
RUN npm install

# Create .env with dummy values for testing
RUN echo "AWS_REGION=us-east-1\n\
AWS_ACCESS_KEY_ID=dummy\n\
AWS_SECRET_ACCESS_KEY=dummy\n\
S3_BUCKET_NAME=test-bucket\n\
DEEPGRAM_API_KEY=dummy\n\
BEDROCK_AGENT_ID=dummy\n\
BEDROCK_AGENT_ALIAS_ID=dummy\n\
PORT=3000" > .env

EXPOSE 3000

CMD ["npm", "start"]
