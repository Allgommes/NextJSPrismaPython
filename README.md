# PPTX AI Generator - Arquitetura Full-Stack

## Visão Geral

Aplicação completa para automatizar a criação de apresentações PowerPoint usando IA, com stack tecnológico moderno e arquitetura limpa de production-grade.

### Stack Tecnológico

- **Frontend & Orquestração**: Next.js 14+ (App Router), TypeScript, Tailwind CSS
- **Frontend ORM**: Prisma + MySQL
- **Backend de Processamento**: Flask (Python 3.10+)
- **Backend ORM**: SQLAlchemy + MySQL
- **Automação**: python-pptx
- **Integração de Dados**: Alchemy API SDK (Ethereum)
- **Base de Dados**: MySQL 8.0 (Docker)

## Estrutura de Diretórios

```
NextJSPrismaPython/
├── infra/                     # Infraestrutura (Docker)
│   ├── docker-compose.yml     # MySQL 8.0 container
│   └── init.sql              # Script de inicialização do BD
├── web/                       # Frontend (Next.js)
│   ├── app/
│   │   ├── api/              # API Routes
│   │   │   ├── presentations/     # CRUD presentations
│   │   │   ├── slides/           # Slide management
│   │   │   ├── users/            # User management
│   │   │   └── health/           # Health checks
│   │   └── ...
│   ├── lib/
│   │   ├── prisma.ts         # Cliente Prisma (singleton)
│   │   ├── flask-client.ts   # Cliente Flask API
│   │   └── alchemy-service.ts # Alchemy SDK wrapper
│   ├── prisma/
│   │   └── schema.prisma     # Schema Prisma + MySQL
│   └── .env.local            # Variáveis de ambiente
├── worker/                    # Backend (Flask)
│   ├── app.py                # Aplicação Flask principal
│   ├── database.py           # SQLAlchemy + models
│   ├── pptx_generator.py     # Gerador PPTX
│   ├── schemas.py            # Pydantic schemas
│   ├── requirements.txt      # Dependências Python
│   └── .env                  # Variáveis de ambiente
└── .env.example              # Template de variáveis

```

## Especificação de Dados

### Users
- `id` (INT, PK)
- `email` (VARCHAR, UNIQUE)
- `name` (VARCHAR)
- `created_at`, `updated_at` (TIMESTAMP)

### Presentations
- `id` (INT, PK)
- `user_id` (INT, FK → users)
- `title` (VARCHAR)
- `status` (ENUM: PENDING, PROCESSING, COMPLETED, FAILED)
- `file_url` (VARCHAR, nullable)
- `error_message` (VARCHAR, nullable)
- `created_at`, `updated_at` (TIMESTAMP)

### SlideContents
- `id` (INT, PK)
- `presentation_id` (INT, FK → presentations)
- `slide_number` (INT)
- `header` (VARCHAR)
- `body_text` (LONGTEXT)
- `created_at`, `updated_at` (TIMESTAMP)
- UNIQUE: (presentation_id, slide_number)

## Setup Rápido

### 1. Levantar MySQL via Docker

```bash
cd infra
docker-compose up -d

# Verificar que o container está rodando
docker ps | grep pptx_ai_mysql
```

**Variáveis de Conexão:**
- Host: localhost
- Port: 3306
- Database: pptx_automation
- User: pptx_user
- Password: secure_password

### 2. Configurar Frontend (Next.js)

```bash
cd web

# Copiar arquivo de env
cp .env.local (já fornecido)

# Instalar dependências
npm install

# Executar migrações Prisma (criar tabelas)
npx prisma db push

# Ou se preferir usar migrations com histórico
# npx prisma migrate dev --name init

# Gerar cliente Prisma
npx prisma generate

# Iniciar servidor Next.js
npm run dev
# Acesso: http://localhost:3000
```

### 3. Configurar Backend (Flask)

```bash
cd worker

# Criar ambiente virtual Python
python -m venv venv

# Ativar ambiente virtual
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Criar pasta de saída de apresentações
mkdir presentations

# Inicializar banco (se necessário)
python -c "from database import init_db; init_db()"

# Iniciar servidor Flask
python app.py
# Acesso: http://localhost:5000
# Health: http://localhost:5000/health
```

## API Endpoints

### Next.js API Routes

#### Users
- `POST /api/users` - Criar usuário
  ```json
  { "email": "user@example.com", "name": "John Doe" }
  ```

- `GET /api/users?email=user@example.com` - Buscar usuário

#### Presentations
- `POST /api/presentations` - Criar apresentação
  ```json
  { "userId": 1, "title": "Sales Report Q1" }
  ```

- `GET /api/presentations?userId=1` - Listar apresentações do usuário

- `GET /api/presentations/[id]` - Obter detalhes da apresentação

- `POST /api/presentations/[id]/generate` - Disparar geração PPTX

#### Slides
- `POST /api/slides` - Adicionar/atualizar slide
  ```json
  {
    "presentationId": 1,
    "slideNumber": 1,
    "header": "Slide Title",
    "bodyText": "Slide content..."
  }
  ```

#### Health
- `GET /api/health` - Status dos serviços

### Flask API Routes

#### Health Check
- `GET /health` - Verificar saúde da API

#### Presentations (Flask)
- `POST /presentations` - Criar apresentação
- `GET /presentations/<id>/status` - Status da apresentação
- `POST /presentations/<id>/slides` - Adicionar slide

#### Generation
- `POST /generate` - Disparar geração (chamado por Next.js)
  ```json
  { "presentation_id": 1 }
  ```

## Fluxo de Processamento Assíncrono

```
Frontend (Next.js)
    ↓
1. User submits presentation data
    ↓
2. POST /api/presentations/[id]/generate
    ↓
3. Next.js API updates status to PROCESSING
    ↓
4. Next.js calls Flask /generate (non-blocking)
    ↓
Flask Backend
    ↓
5. Flask spawns thread for PPTX generation
    ↓
6. Generates .pptx file
    ↓
7. Updates database: status = COMPLETED, file_url = path
    ↓
Frontend (Polling)
    ↓
8. Frontend polls GET /api/presentations/[id]
    ↓
9. When status = COMPLETED, show download link
```

**Stratégias de Polling no Frontend:**

```typescript
// Polling simples
const pollStatus = async (presentationId: number) => {
  const interval = setInterval(async () => {
    const response = await fetch(`/api/presentations/${presentationId}`);
    const data = await response.json();
    
    if (data.status === 'COMPLETED') {
      clearInterval(interval);
      // Show download link
    } else if (data.status === 'FAILED') {
      clearInterval(interval);
      // Show error
    }
  }, 1000); // Check every 1 second
};
```

## Configuração Alchemy SDK

### 1. Obter API Key

Visite [alchemy.com](https://www.alchemy.com/) e:
1. Crie uma conta
2. Crie uma nova App
3. Copie a API Key

### 2. Configurar Environment

```bash
# .env.local (Next.js)
ALCHEMY_API_KEY=your_api_key_here
ALCHEMY_NETWORK=eth-mainnet  # ou eth-sepolia, etc
```

### 3. Usar Alchemy Service

```typescript
import { alchemyService } from '@/lib/alchemy-service';

// Check blockchain data
const balance = await alchemyService.getBalance('0x...');
const gasPrice = await alchemyService.getGasPrice();

// Health check
const isHealthy = await alchemyService.isHealthy();
```

## Variáveis de Ambiente

### Next.js (.env.local)
```
DATABASE_URL=mysql://pptx_user:secure_password@localhost:3306/pptx_automation
NEXT_PUBLIC_FLASK_API_URL=http://localhost:5000
ALCHEMY_API_KEY=your_api_key_here
NEXT_PUBLIC_API_URL=http://localhost:3000
```

### Flask (.env)
```
FLASK_ENV=development
DATABASE_URL=mysql+mysqlconnector://pptx_user:secure_password@localhost:3306/pptx_automation
PPTX_OUTPUT_DIR=./presentations
FLASK_DEBUG=True
```

### Docker (.env no root)
```
DB_HOST=localhost
DB_PORT=3306
DB_NAME=pptx_automation
DB_USER=pptx_user
DB_PASSWORD=secure_password
DB_ROOT_PASSWORD=root_password
```

## Type Safety: Sincronização de Schemas

### Prisma (TypeScript/Next.js)
```prisma
model Presentation {
  id    Int     @id @default(autoincrement())
  title String
  status PresentationStatus @default(PENDING)
  @@map("presentations")
}
```

### SQLAlchemy (Python/Flask)
```python
class Presentation(Base):
    __tablename__ = "presentations"
    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    status = Column(Enum("PENDING", "PROCESSING", ...))
```

### MySQL (Single Source of Truth)
```sql
CREATE TABLE presentations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255),
    status ENUM('PENDING', 'PROCESSING', ...)
) ENGINE=InnoDB;
```

**Como manter sincronizado:**
1. Sempre começar no MySQL (migrations)
2. Usar `@map` no Prisma para garantir correspondência de nomes
3. Usar `__tablename__` no SQLAlchemy correspondendo ao MySQL
4. Regenerar: `npx prisma generate` (Next.js)
5. Tipagem Python é automática via SQLAlchemy

## Executar Tudo

### Terminal 1: Docker MySQL
```bash
cd infra
docker-compose up -d
docker-compose logs -f
```

### Terminal 2: Backend Flask
```bash
cd worker
source venv/bin/activate  # ou venv\Scripts\activate no Windows
python app.py
```

### Terminal 3: Frontend Next.js
```bash
cd web
npm run dev
```

### Testar Health Check
```bash
curl http://localhost:3000/api/health
```

## Desenvolvimento & Debugging

### VS Code Extensions Recomendadas
- **Prisma** - IntelliSense para schema
- **Python** - Debugging Flask
- **Thunder Client** - Testar API routes
- **MySQL** - Query explorer (optional)

### Debug Flask no VS Code
Cria `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Flask",
      "type": "python",
      "request": "launch",
      "module": "flask",
      "env": {
        "FLASK_APP": "app.py",
        "FLASK_ENV": "development"
      },
      "args": ["run"],
      "jinja": true,
      "cwd": "${workspaceFolder}/worker"
    }
  ]
}
```

## Troubleshooting

### "Connection refused" no Flask
```bash
# Verificar se Flask está rodando
netstat -an | grep 5000

# Verificar logs do container MySQL
docker-compose logs mysql
```

### "Prisma client error"
```bash
# Regenerar cliente Prisma
cd web
npx prisma generate
```

### "Foreign key constraint failed"
```bash
# Verificar dados no MySQL
docker exec pptx_ai_mysql mysql -u pptx_user -p pptx_automation
# SELECT * FROM users;
```

## Production Considerations

1. **Database**: Implementar backups automáticos do MySQL
2. **Files**: Usar S3/Azure Blob Storage em vez de filesystem local
3. **Authentication**: Adicionar JWT/OAuth2 no Next.js
4. **Caching**: Redis para cache de apresentações geradas
5. **Monitoring**: Prometheus + Grafana para métricas
6. **Containerization**: Docker images para Flask e Next.js
7. **CI/CD**: GitHub Actions ou GitLab CI

## Próximos Passos

1. ✅ Estrutura base criada
2. ⬜️ Adicionar autenticação (NextAuth.js)
3. ⬜️ Implementar geração com IA (OpenAI/Claude API)
4. ⬜️ UI/UX com React components
5. ⬜️ Testes unitários (Jest, Pytest)
6. ⬜️ Deploy em produção (Vercel + Railway/PlanetScale)

---

**Versão**: 1.0.0
**Última atualização**: Janeiro 2026
