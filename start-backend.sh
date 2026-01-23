#!/bin/bash

# Start Node.js + Hono backend
cd "$(dirname "$0")/backend-node"

echo "Starting GBS Statistics Backend (Node.js + Hono)..."
echo "Current directory: $(pwd)"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
fi

# Generate Prisma client
echo "Generating Prisma client..."
npm run db:generate

# Build the project
echo "Building TypeScript..."
npm run build

# Start the server
echo "Starting server..."
npm start
