#!/bin/bash
# Setup script for PPTX AI Generator
# Run this script to setup the entire project

echo "🚀 PPTX AI Generator - Setup Script"
echo "===================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Setup MySQL via Docker
echo -e "\n${BLUE}Step 1: Starting MySQL via Docker...${NC}"
cd infra
docker-compose up -d

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ MySQL container started${NC}"
else
    echo -e "${YELLOW}✗ Failed to start MySQL. Make sure Docker is running.${NC}"
    exit 1
fi

# Wait for MySQL to be ready
echo "Waiting for MySQL to be ready..."
sleep 10

# Step 2: Setup Next.js Frontend
echo -e "\n${BLUE}Step 2: Setting up Next.js Frontend...${NC}"
cd ../web

# Install dependencies if not already installed
if [ ! -d "node_modules" ]; then
    npm install
    echo -e "${GREEN}✓ Dependencies installed${NC}"
fi

# Run Prisma migrations
npx prisma db push --skip-generate
echo -e "${GREEN}✓ Prisma migrations completed${NC}"

# Generate Prisma client
npx prisma generate
echo -e "${GREEN}✓ Prisma client generated${NC}"

# Step 3: Setup Flask Backend
echo -e "\n${BLUE}Step 3: Setting up Flask Backend...${NC}"
cd ../worker

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install Python dependencies
pip install -r requirements.txt
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Create presentations directory
mkdir -p presentations
echo -e "${GREEN}✓ Presentations directory created${NC}"

# Initialize database
python -c "from database import init_db; init_db()"
echo -e "${GREEN}✓ Database initialized${NC}"

# Step 4: Summary
echo -e "\n${GREEN}===================================="
echo "✓ Setup completed successfully!"
echo "====================================${NC}"

echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Start MySQL (if not already running):"
echo "   cd infra && docker-compose up -d"
echo ""
echo "2. Start Flask backend (in a new terminal):"
echo "   cd worker"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "3. Start Next.js frontend (in another new terminal):"
echo "   cd web"
echo "   npm run dev"
echo ""
echo "4. Access the application:"
echo "   Frontend: http://localhost:3000"
echo "   Flask API: http://localhost:5000"
echo "   Health: http://localhost:3000/api/health"
echo ""
echo -e "${YELLOW}Documentation: See README.md for detailed information${NC}"
