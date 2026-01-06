# Comandos Quick Start - PPTX AI Generator

## Setup Inicial (Primeira Execução)

### Windows
```powershell
# Na pasta do projeto
.\setup.bat
```

### macOS/Linux
```bash
# Na pasta do projeto
chmod +x setup.sh
./setup.sh
```

---

## Execução Manual Passo a Passo

### Terminal 1: Levantar MySQL via Docker
```bash
cd infra
docker-compose up -d

# Verificar que o container está rodando
docker-compose ps

# Ver logs (opcional)
docker-compose logs -f mysql

# Para parar (quando terminar)
# docker-compose down
```

**Status esperado:**
```
CONTAINER ID   STATUS         PORTS
xxx            Up 2 minutes   0.0.0.0:3306->3306/tcp
```

### Terminal 2: Backend Flask

#### Windows (PowerShell)
```powershell
cd worker

# Criar ambiente virtual (primeira vez)
python -m venv venv

# Ativar ambiente virtual
venv\Scripts\Activate.ps1

# Se der erro de política de execução:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Instalar dependências
pip install -r requirements.txt

# Criar diretório de saída
mkdir presentations

# Iniciar servidor
python app.py
```

#### macOS/Linux
```bash
cd worker

# Criar ambiente virtual (primeira vez)
python3 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Criar diretório de saída
mkdir -p presentations

# Iniciar servidor
python app.py
```

**Status esperado:**
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Terminal 3: Frontend Next.js

```bash
cd web

# Instalar dependências (primeira vez)
npm install

# Aplicar migrations do Prisma
npx prisma db push

# Iniciar servidor
npm run dev
```

**Status esperado:**
```
  ▲ Next.js 14.x
  - Local:        http://localhost:3000
  - Environments: .env.local
```

---

## Verificação de Health Status

```bash
# Em qualquer terminal:
curl http://localhost:3000/api/health

# Ou via browser:
# http://localhost:3000/api/health
```

**Resposta esperada:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-06T12:00:00Z",
  "services": {
    "database": "up",
    "flask": "up",
    "alchemy": "up"
  }
}
```

---

## Comandos Prisma (Next.js)

```bash
cd web

# Ver schema
npx prisma studio    # UI interativa para ver dados

# Regenerar cliente (se houver erros)
npx prisma generate

# Criar migration (se modificar schema)
npx prisma migrate dev --name descriptive_name

# Ver migrations
npx prisma migrate status

# Reset database (CUIDADO! Deleta tudo)
npx prisma migrate reset

# Format schema
npx prisma format
```

---

## Comandos Flask (Python)

```bash
cd worker
source venv/bin/activate  # Windows: venv\Scripts\activate

# Inicializar database do zero
python -c "from database import init_db; init_db()"

# Testar imports
python -c "from app import app; print('Flask app loaded OK')"

# Shell interativo com DB access
python
>>> from database import SessionLocal, User
>>> db = SessionLocal()
>>> users = db.query(User).all()
>>> print(users)
```

---

## Testes de API (curl)

### 1. Criar Usuário
```bash
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "name": "Test User"
  }'
```

### 2. Criar Apresentação
```bash
curl -X POST http://localhost:3000/api/presentations \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 1,
    "title": "My First Presentation"
  }'
```

### 3. Adicionar Slide
```bash
curl -X POST http://localhost:3000/api/slides \
  -H "Content-Type: application/json" \
  -d '{
    "presentationId": 1,
    "slideNumber": 1,
    "header": "Welcome",
    "bodyText": "This is the first slide.\n\nKey points:\n- Point 1\n- Point 2"
  }'
```

### 4. Disparar Geração
```bash
curl -X POST http://localhost:3000/api/presentations/1/generate \
  -H "Content-Type: application/json"
```

### 5. Verificar Status
```bash
curl http://localhost:3000/api/presentations/1
```

---

## Troubleshooting Rápido

### "MySQL connection refused"
```bash
# Verificar se container está rodando
docker ps

# Iniciar docker-compose
cd infra && docker-compose up -d

# Verificar logs
docker-compose logs mysql
```

### "Port 3000 already in use"
```bash
# Encontrar processo na porta 3000
lsof -i :3000  # macOS/Linux
netstat -ano | findstr :3000  # Windows

# Matar processo (Windows)
taskkill /PID <PID> /F
```

### "Prisma client error"
```bash
cd web
rm -rf node_modules/.prisma
npx prisma generate
```

### "Flask module not found"
```bash
cd worker
source venv/bin/activate  # ou venv\Scripts\activate
pip install -r requirements.txt
```

### "UNIQUE constraint failed"
```bash
# Reset database (lose all data!)
cd web
npx prisma migrate reset
```

---

## Environment Variables Rápidas

### Web (.env.local)
```
DATABASE_URL=mysql://pptx_user:secure_password@localhost:3306/pptx_automation
NEXT_PUBLIC_FLASK_API_URL=http://localhost:5000
NEXT_PUBLIC_API_URL=http://localhost:3000
ALCHEMY_API_KEY=your_key_here
```

### Worker (.env)
```
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_URL=mysql+mysqlconnector://pptx_user:secure_password@localhost:3306/pptx_automation
PPTX_OUTPUT_DIR=./presentations
```

---

## Parar Tudo

```bash
# Terminal onde está Flask
Ctrl+C

# Terminal onde está Next.js
Ctrl+C

# Terminal onde está MySQL
cd infra
docker-compose down
```

---

## Limpar e Recomeçar (Nuclear Option)

```bash
# Docker
docker-compose -f infra/docker-compose.yml down -v
docker volume rm infra_mysql_data

# Node modules
cd web
rm -rf node_modules .next
npm install

# Python
cd ../worker
rm -rf venv presentations
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Desenvolvimento VS Code

### Recomendado: Abrir Terminal Integrado para Cada Serviço

1. **Terminal 1 (MySQL)**:
   ```bash
   cd infra && docker-compose up -d && docker-compose logs -f
   ```

2. **Terminal 2 (Flask)**: Split Terminal
   ```bash
   cd worker && source venv/bin/activate && python app.py
   ```

3. **Terminal 3 (Next.js)**: Split Terminal
   ```bash
   cd web && npm run dev
   ```

### Atalhos úteis no VS Code
- `Ctrl + Backtick` - Abrir/fechar terminal integrado
- `Ctrl + Shift + J` - Panel de debug
- `Ctrl + K Ctrl + Z` - Toggle zoom editor

---

## Debugging de Requests

### Via Thunder Client (VS Code Extension)
1. Instalar "Thunder Client" extension
2. Click em "New Request"
3. POST http://localhost:3000/api/presentations
4. Body: JSON com dados
5. Click "Send"

### Via Postman (Standalone)
1. Baixar Postman
2. File > New Collection
3. New Request > POST > http://localhost:3000/api/presentations
4. Body > JSON > { ... }
5. Send

---

## Build para Produção

```bash
cd web
npm run build
npm run start  # Inicia em modo produção

cd ../worker
pip install gunicorn
gunicorn app:app --workers 4 --bind 0.0.0.0:5000
```

---

**Dica Pro**: Manter este arquivo aberto em um split do VS Code enquanto desenvolve!

Última atualização: Janeiro 2026
