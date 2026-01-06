# API Documentation - PPTX AI Generator

## Base URLs

- **Frontend API**: `http://localhost:3000/api`
- **Backend API**: `http://localhost:5000`

## Autenticação

Atualmente sem autenticação. Em produção, implementar JWT ou OAuth2.

---

## Endpoints Next.js API

### Health Check
```http
GET /api/health
```

**Resposta (200 OK):**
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

### Users

#### Criar Usuário
```http
POST /api/users
Content-Type: application/json

{
  "email": "john@example.com",
  "name": "John Doe"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "email": "john@example.com",
  "name": "John Doe",
  "createdAt": "2026-01-06T12:00:00Z",
  "updatedAt": "2026-01-06T12:00:00Z"
}
```

#### Obter Usuário
```http
GET /api/users?email=john@example.com
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "email": "john@example.com",
  "name": "John Doe",
  "presentations": [
    {
      "id": 1,
      "title": "Q1 Sales Report",
      "status": "COMPLETED",
      "fileUrl": "/presentations/presentation_1_20260106_120000.pptx",
      "createdAt": "2026-01-06T12:00:00Z"
    }
  ]
}
```

### Presentations

#### Criar Apresentação
```http
POST /api/presentations
Content-Type: application/json

{
  "userId": 1,
  "title": "Q1 Sales Report"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "userId": 1,
  "title": "Q1 Sales Report",
  "status": "PENDING",
  "fileUrl": null,
  "createdAt": "2026-01-06T12:00:00Z",
  "updatedAt": "2026-01-06T12:00:00Z"
}
```

#### Listar Apresentações do Usuário
```http
GET /api/presentations?userId=1
```

**Resposta (200 OK):**
```json
[
  {
    "id": 1,
    "userId": 1,
    "title": "Q1 Sales Report",
    "status": "COMPLETED",
    "fileUrl": "/presentations/presentation_1_20260106_120000.pptx",
    "slideContents": [
      {
        "id": 1,
        "slideNumber": 1,
        "header": "Title Slide",
        "bodyText": "Q1 2026 Results"
      }
    ]
  }
]
```

#### Obter Apresentação Específica
```http
GET /api/presentations/1
```

**Resposta (200 OK):**
```json
{
  "id": 1,
  "userId": 1,
  "title": "Q1 Sales Report",
  "status": "COMPLETED",
  "fileUrl": "/presentations/presentation_1_20260106_120000.pptx",
  "slideContents": [
    {
      "id": 1,
      "slideNumber": 1,
      "header": "Revenue",
      "bodyText": "$2.5M YTD"
    },
    {
      "id": 2,
      "slideNumber": 2,
      "header": "Growth",
      "bodyText": "25% QoQ increase"
    }
  ]
}
```

#### Disparar Geração PPTX
```http
POST /api/presentations/1/generate
Content-Type: application/json
```

**Resposta (202 Accepted):**
```json
{
  "presentationId": 1,
  "status": "PROCESSING",
  "message": "Presentation generation started"
}
```

### Slides

#### Adicionar/Atualizar Slide
```http
POST /api/slides
Content-Type: application/json

{
  "presentationId": 1,
  "slideNumber": 1,
  "header": "Introduction",
  "bodyText": "Welcome to Q1 Results presentation.\n\nKey metrics:\n- Revenue: $2.5M\n- Growth: 25% QoQ\n- Customers: 500+"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "presentationId": 1,
  "slideNumber": 1,
  "header": "Introduction",
  "bodyText": "Welcome to Q1 Results presentation...",
  "createdAt": "2026-01-06T12:00:00Z"
}
```

---

## Endpoints Flask API

### Health Check
```http
GET http://localhost:5000/health
```

**Resposta (200 OK):**
```json
{
  "status": "healthy",
  "service": "pptx-generator-api",
  "version": "1.0.0"
}
```

### Generate Presentation
```http
POST http://localhost:5000/generate
Content-Type: application/json

{
  "presentation_id": 1
}
```

**Resposta (202 Accepted):**
```json
{
  "presentation_id": 1,
  "status": "PROCESSING",
  "message": "Presentation generation started. Please check status later."
}
```

### Get Presentation Status
```http
GET http://localhost:5000/presentations/1/status
```

**Resposta (200 OK):**
```json
{
  "presentation_id": 1,
  "status": "COMPLETED",
  "file_url": "/presentations/presentation_1_20260106_120000.pptx",
  "error_message": null,
  "created_at": "2026-01-06T12:00:00Z",
  "updated_at": "2026-01-06T12:05:00Z"
}
```

### Create Presentation (Flask)
```http
POST http://localhost:5000/presentations
Content-Type: application/json

{
  "user_id": 1,
  "title": "Q1 Sales Report"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Q1 Sales Report",
  "status": "PENDING",
  "created_at": "2026-01-06T12:00:00Z"
}
```

### Add Slide Content (Flask)
```http
POST http://localhost:5000/presentations/1/slides
Content-Type: application/json

{
  "slide_number": 1,
  "header": "Revenue",
  "body_text": "$2.5M YTD"
}
```

**Resposta (201 Created):**
```json
{
  "id": 1,
  "presentation_id": 1,
  "slide_number": 1,
  "header": "Revenue",
  "body_text": "$2.5M YTD",
  "created_at": "2026-01-06T12:00:00Z"
}
```

---

## Códigos de Status HTTP

| Código | Significado |
|--------|-------------|
| 200 | OK - Requisição bem-sucedida |
| 201 | Created - Recurso criado com sucesso |
| 202 | Accepted - Requisição aceita para processamento assíncrono |
| 400 | Bad Request - Dados inválidos na requisição |
| 404 | Not Found - Recurso não encontrado |
| 409 | Conflict - Conflito (ex: apresentação já processada) |
| 500 | Internal Server Error - Erro no servidor |
| 503 | Service Unavailable - Serviço indisponível |

---

## Exemplo de Fluxo Completo

### 1. Criar Usuário
```bash
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","name":"John Doe"}'
```

Resposta: `{ "id": 1, ... }`

### 2. Criar Apresentação
```bash
curl -X POST http://localhost:3000/api/presentations \
  -H "Content-Type: application/json" \
  -d '{"userId":1,"title":"Sales Report"}'
```

Resposta: `{ "id": 1, "status": "PENDING", ... }`

### 3. Adicionar Slides
```bash
curl -X POST http://localhost:3000/api/slides \
  -H "Content-Type: application/json" \
  -d '{
    "presentationId": 1,
    "slideNumber": 1,
    "header": "Title",
    "bodyText": "Content here"
  }'
```

### 4. Gerar PPTX
```bash
curl -X POST http://localhost:3000/api/presentations/1/generate \
  -H "Content-Type: application/json"
```

Resposta: `{ "status": "PROCESSING", ... }`

### 5. Verificar Status (Polling)
```bash
curl http://localhost:3000/api/presentations/1
```

Quando `status === "COMPLETED"`, o arquivo está pronto em `fileUrl`.

---

## Rate Limiting & Performance

- Sem rate limiting implementado (add em produção)
- Timeout de geração PPTX: 300 segundos (configurável)
- Pool de conexão MySQL: 10 conexões
- Processamento assíncrono via threads (Flask)

---

## Tratamento de Erros

Todos os endpoints retornam erros no formato:

```json
{
  "error": "Mensagem de erro",
  "status": "error"
}
```

Ou com contexto adicional:

```json
{
  "status": "FAILED",
  "error_message": "Detailed error description"
}
```

---

**Última atualização**: Janeiro 2026
