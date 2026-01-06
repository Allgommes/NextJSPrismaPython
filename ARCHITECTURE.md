# PPTX AI Generator - Arquitetura Visual

## Fluxo de Dados Completo

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENTE FINAL                           │
│                    (Browser / Web App)                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP Requests
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   NEXT.JS FRONTEND (Port 3000)                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ App Router - API Routes                                   │  │
│  │ ✓ /api/users - CRUD User                                 │  │
│  │ ✓ /api/presentations - Presentations CRUD                │  │
│  │ ✓ /api/presentations/[id]/generate - Trigger generation  │  │
│  │ ✓ /api/slides - Slide content management                 │  │
│  │ ✓ /api/health - Health check                             │  │
│  └───────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ Libraries                                                 │  │
│  │ - @prisma/client ────────────────────────┐              │  │
│  │ - flask-client (HTTP wrapper)    ┐       │              │  │
│  │ - alchemy-service (blockchain)   │       │              │  │
│  └───────────────────────────────────┼───────┼──────────────┘  │
│                                      │       │                  │
└──────────────────────────────────────┼───────┼──────────────────┘
                                       │       │
                ┌──────────────────────┘       │
                │                              │
                ▼                              ▼
    ┌───────────────────────┐    ┌───────────────────────┐
    │  MYSQL DATABASE       │    │  FLASK BACKEND        │
    │  (Port 3306)          │    │  (Port 5000)          │
    │                       │    │                       │
    │ ┌─────────────────┐   │    │ ┌──────────────────┐  │
    │ │ users           │   │    │ │ app.py           │  │
    │ │ presentations   │   │    │ │ ┌──────────────┐ │  │
    │ │ slide_contents  │   │    │ │ │ Flask Routes │ │  │
    │ └─────────────────┘   │    │ │ │              │ │  │
    │                       │    │ │ │ /health      │ │  │
    │                       │    │ │ │ /generate    │ │  │
    │                       │    │ │ │ /status      │ │  │
    │                       │    │ │ └──────────────┘ │  │
    │                       │    │ └──────────────────┘  │
    │                       │    │                       │
    │                       │    │ ┌──────────────────┐  │
    │  SQLAlchemy ORM <──────────→│ database.py      │  │
    │  (Single Source        │    │ - User           │  │
    │   of Truth)            │    │ - Presentation   │  │
    │                        │    │ - SlideContent   │  │
    │                        │    │ - SQLAlchemy     │  │
    │                        │    │ - Models         │  │
    │                        │    │ - Sessions       │  │
    │                        │    │ └──────────────┐ │  │
    │                        │    └────────────────┼─┘  │
    │                        │                    │     │
    │                        │    ┌──────────────┐ │     │
    │                        │    │ pptx_gen.py  │ │     │
    │                        │    │              │ │     │
    │                        │    │ python-pptx  │ │     │
    │                        │    │ ↓            │ │     │
    │                        │    │ Generates    │ │     │
    │                        │    │ .pptx files  │ │     │
    │                        │    └──────────────┘ │     │
    │                        │                       │   │
    └────────────────────────────────────────────────────┘
                    │
                    │ Prisma ORM (Synchronize)
                    │
                    └─────────────────────────┐
                                              │
                                    (Type Safety)
```

## Sincronização de Schema - Type Safety

```
┌──────────────────────────────────────────────────────────────────┐
│                    MYSQL DATABASE SCHEMA                         │
│                  (Single Source of Truth)                        │
│                                                                  │
│  CREATE TABLE users (                                            │
│    id INT PRIMARY KEY,                                           │
│    email VARCHAR(255) UNIQUE,                                    │
│    name VARCHAR(255),                                            │
│    created_at TIMESTAMP                                          │
│  );                                                              │
│                                                                  │
│  CREATE TABLE presentations (                                    │
│    id INT PRIMARY KEY,                                           │
│    user_id INT (FK),                                             │
│    title VARCHAR(255),                                           │
│    status ENUM(...),                                             │
│    file_url VARCHAR(500),                                        │
│    created_at TIMESTAMP                                          │
│  );                                                              │
│                                                                  │
│  CREATE TABLE slide_contents (                                   │
│    id INT PRIMARY KEY,                                           │
│    presentation_id INT (FK),                                     │
│    slide_number INT,                                             │
│    header VARCHAR(255),                                          │
│    body_text LONGTEXT,                                           │
│    created_at TIMESTAMP                                          │
│  );                                                              │
└──────────────────┬──────────────────────────────────┬────────────┘
                   │                                  │
        ┌──────────▼──────────┐        ┌─────────────▼──────────┐
        │    PRISMA SCHEMA    │        │  SQLALCHEMY MODELS     │
        │  (TypeScript/JS)    │        │    (Python)            │
        │                     │        │                        │
        │ model User {        │        │ class User(Base):      │
        │   id Int @id        │        │   __tablename__ = ...  │
        │   email String      │        │   id = Column(...)     │
        │   name String       │        │   email = Column(...)  │
        │   @map("users")     │        │   name = Column(...)   │
        │ }                   │        │                        │
        │                     │        │                        │
        │ model Presentation {│        │ class Presentation:    │
        │   id Int @id        │        │   __tablename__ = ...  │
        │   title String      │        │   id = Column(...)     │
        │   status ...        │        │   title = Column(...)  │
        │   @map("...")       │        │   status = Column(...) │
        │ }                   │        │                        │
        │                     │        │                        │
        └──────────┬──────────┘        └──────────┬─────────────┘
                   │                             │
        ┌──────────▼──────────┐        ┌────────▼──────────┐
        │  NEXT.JS TYPES      │        │  PYTHON TYPES     │
        │  (Auto-generated)   │        │  (Built-in)       │
        │                     │        │                   │
        │  interface User {   │        │ def get_user(...):│
        │    id: number       │        │   user: User      │
        │    email: string    │        │   return user      │
        │    name: string     │        │                   │
        │  }                  │        │                   │
        │                     │        │                   │
        │  const user =       │        │ Tipagem em tempo  │
        │    prisma.user...   │        │ de execução!      │
        └──────────┬──────────┘        └────────┬──────────┘
                   │                             │
                   └──────────────┬──────────────┘
                                  │
                          (Synchronized)
                          (Type Safe)
```

## Ciclo de Vida da Geração de Apresentação

```
1. REQUISIÇÃO INICIAL
   └─ Usuário acessa Frontend (Next.js)
      ├─ Cria Apresentação
      │  └─ POST /api/presentations
      │     └─ INSERT INTO presentations (PENDING)
      │
      └─ Adiciona Slides
         └─ POST /api/slides
            └─ INSERT INTO slide_contents

2. DISPARA GERAÇÃO
   └─ POST /api/presentations/[id]/generate
      └─ Update presentations status = PROCESSING
      └─ Next.js chama Flask (non-blocking)
         └─ POST /generate (presentation_id)

3. PROCESSAMENTO NO FLASK (Async Thread)
   ├─ Recebe presentation_id
   ├─ Fetch data do MySQL
   │  └─ SELECT presentations, slide_contents
   ├─ Gera PPTX via python-pptx
   │  └─ Cria arquivo .pptx em /presentations
   └─ Update status no MySQL
      └─ UPDATE presentations SET status=COMPLETED, file_url=...

4. FRONTEND POLLS STATUS
   └─ GET /api/presentations/[id] (a cada 1s)
      └─ Check status
         ├─ PROCESSING → Continue polling
         ├─ COMPLETED → Show download link
         └─ FAILED → Show error message

5. DOWNLOAD & ARMAZENAMENTO
   └─ Arquivo .pptx pronto em /presentations
   └─ Frontend pode fazer download ou servir via CDN
```

## Stack Tecnológico - Componentes

```
┌────────────────────────────────────────────────────────────────┐
│ FRONTEND (React/Next.js)                                       │
├────────────────────────────────────────────────────────────────┤
│ Language:     TypeScript                                       │
│ Framework:    Next.js 14+ (App Router)                         │
│ Styling:      Tailwind CSS                                     │
│ HTTP Client:  fetch API                                        │
│ ORM:          Prisma @prisma/client                            │
│ Validation:   Zod (optional)                                   │
│ Package Mgr:  npm                                              │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ BACKEND (Python/Flask)                                         │
├────────────────────────────────────────────────────────────────┤
│ Language:     Python 3.10+                                     │
│ Framework:    Flask                                            │
│ CORS:         Flask-CORS                                       │
│ ORM:          SQLAlchemy 2.0                                   │
│ Validation:   Pydantic                                         │
│ PPTX Gen:     python-pptx                                      │
│ DB Driver:    mysql-connector-python                           │
│ Package Mgr:  pip                                              │
│ Async:        Threading (built-in)                             │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ DATABASE                                                       │
├────────────────────────────────────────────────────────────────┤
│ System:       MySQL 8.0                                        │
│ Container:    Docker                                           │
│ Persistence:  Named volume (mysql_data)                        │
│ Connection:   mysql-connector-python (Python)                  │
│              Prisma Client (TypeScript)                        │
│ Port:         3306                                             │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ INTEGRATIONS                                                   │
├────────────────────────────────────────────────────────────────┤
│ Alchemy:      Blockchain data (Ethereum)                       │
│ API Type:     JSON-RPC 2.0                                     │
│ Use Case:     Monitoring, data enrichment                      │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ INFRASTRUCTURE                                                 │
├────────────────────────────────────────────────────────────────┤
│ Containerization: Docker + Docker Compose                      │
│ Services:        MySQL (DB)                                    │
│ Networking:      Bridge network (pptx_network)                 │
│ Volumes:         Named volume for data persistence             │
│ Health checks:   Built-in                                      │
└────────────────────────────────────────────────────────────────┘
```

## Deploy Architecture (Produção)

```
┌─────────────────────────────────────────────────────────────────┐
│                         CDN / Cloudflare                        │
└────────────────────┬────────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────────┐
│                     REVERSE PROXY                               │
│                   (Nginx / Caddy)                               │
│          Route /api/* → Flask                                   │
│          Route /* → Next.js                                     │
└────────────────────┬────────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼─────────────┐   ┌──────▼──────────────┐
│  NEXT.JS (Vercel)   │   │  FLASK (Railway)    │
│                     │   │                     │
│  - Next.js App      │   │  - Gunicorn/        │
│  - API Routes       │   │    uWSGI            │
│  - Static Assets    │   │  - Worker Threads   │
│  - Caching          │   │  - Celery (Queue)   │
│  - CDN Integration  │   │                     │
└────────┬────────────┘   └────────┬────────────┘
         │                          │
         └──────────┬───────────────┘
                    │
         ┌──────────▼───────────┐
         │  DATABASE CLUSTER    │
         │                      │
         │  - Primary MySQL     │
         │  - Replicas          │
         │  - Backups           │
         │  - PlanetScale /     │
         │    AWS RDS           │
         └──────────────────────┘
         
         ┌──────────────────────┐
         │  FILE STORAGE        │
         │                      │
         │  - S3 / Azure Blob   │
         │  - Cloudflare R2     │
         │  - Signed URLs       │
         └──────────────────────┘
```

---

**Nota**: Esta arquitetura foi desenhada para escalabilidade, type safety e manutenibilidade em production-grade.
