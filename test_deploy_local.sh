#!/bin/bash
# Quick test deployment locally with Docker

echo "Testing Docker deployment locally..."
echo "This will build and run the app in Docker"
read -p "Continue? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # Copy env.example to .env if not exists
    [ ! -f .env ] && cp env.example .env
    
    # Build and run
    docker-compose -f docker-compose.dev.yml down
    docker-compose -f docker-compose.dev.yml up --build
fi
