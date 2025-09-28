#!/bin/bash

# Elasticsearch Setup Script for Question Answering System
# Based on: https://medium.com/@technorahmon/building-an-elasticsearch-powered-question-answering-system-setup-and-pipeline-construction-4c158d73e055

echo "🚀 Starting Elasticsearch for Question Answering System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Stop any existing Elasticsearch containers
echo "🧹 Cleaning up existing Elasticsearch containers..."
docker stop elasticsearch-qa > /dev/null 2>&1
docker rm elasticsearch-qa > /dev/null 2>&1

# Start Elasticsearch container
echo "🔥 Starting Elasticsearch container..."
docker run -d \
    --name elasticsearch-qa \
    -p 127.0.0.1:9200:9200 \
    -p 127.0.0.1:9300:9300 \
    -e "discovery.type=single-node" \
    -e "ES_JAVA_OPTS=-Xms512m -Xmx512m" \
    docker.elastic.co/elasticsearch/elasticsearch:7.17.9

# Wait for Elasticsearch to start
echo "⏳ Waiting for Elasticsearch to start..."
sleep 10

# Check health
for i in {1..30}; do
    if curl -s http://localhost:9200/_cluster/health > /dev/null; then
        echo "✅ Elasticsearch is ready!"
        
        # Show cluster info
        echo "📊 Cluster Information:"
        curl -s http://localhost:9200/_cluster/health | python3 -m json.tool
        
        echo ""
        echo "🎯 Elasticsearch is running at: http://localhost:9200"
        echo "📋 You can now run: python main.py"
        echo "🛑 To stop: docker stop elasticsearch-qa"
        exit 0
    fi
    echo "   Attempt $i/30: Still waiting..."
    sleep 2
done

echo "❌ Elasticsearch failed to start properly"
echo "🔍 Container logs:"
docker logs elasticsearch-qa
exit 1