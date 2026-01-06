# Exemplos Práticos - PPTX AI Generator

## 🎯 Teste o Fluxo Completo em 5 Minutos

### Pré-requisito: Todos os serviços rodando
```
MySQL:     localhost:3306 ✅
Flask:     localhost:5000 ✅
Next.js:   localhost:3000 ✅
```

---

## Exemplo 1: Criar um Usuário

### cURL
```bash
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "name": "John Doe"
  }'
```

### Resposta (201 Created)
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "name": "John Doe",
  "createdAt": "2026-01-06T12:00:00Z",
  "updatedAt": "2026-01-06T12:00:00Z"
}
```

### Thunder Client / Postman
1. New Request
2. POST: `http://localhost:3000/api/users`
3. Body (JSON):
```json
{
  "email": "john.doe@example.com",
  "name": "John Doe"
}
```
4. Click "Send"

---

## Exemplo 2: Criar uma Apresentação

### cURL
```bash
curl -X POST http://localhost:3000/api/presentations \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 1,
    "title": "Q1 2026 Sales Report"
  }'
```

### Resposta (201 Created)
```json
{
  "id": 1,
  "userId": 1,
  "title": "Q1 2026 Sales Report",
  "status": "PENDING",
  "fileUrl": null,
  "createdAt": "2026-01-06T12:00:00Z",
  "updatedAt": "2026-01-06T12:00:00Z"
}
```

### JavaScript/TypeScript no Frontend
```typescript
import { fetch } from '@/lib/flask-client';

const createPresentation = async () => {
  const response = await fetch('/api/presentations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      userId: 1,
      title: 'Q1 2026 Sales Report'
    })
  });
  
  const presentation = await response.json();
  return presentation;
};
```

---

## Exemplo 3: Adicionar Slides

### Slide 1: Capa

```bash
curl -X POST http://localhost:3000/api/slides \
  -H "Content-Type: application/json" \
  -d '{
    "presentationId": 1,
    "slideNumber": 1,
    "header": "Q1 2026 Results",
    "bodyText": "Consolidated Sales Performance\n\nJanuary - March 2026"
  }'
```

### Slide 2: Receita

```bash
curl -X POST http://localhost:3000/api/slides \
  -H "Content-Type: application/json" \
  -d '{
    "presentationId": 1,
    "slideNumber": 2,
    "header": "Revenue Growth",
    "bodyText": "Total Revenue: $2.5M\nYear-over-Year: +25%\nQuarter-over-Quarter: +15%\n\nKey Drivers:\n- Enterprise segment growth\n- New customer acquisition\n- Product expansion"
  }'
```

### Slide 3: Métricas

```bash
curl -X POST http://localhost:3000/api/slides \
  -H "Content-Type: application/json" \
  -d '{
    "presentationId": 1,
    "slideNumber": 3,
    "header": "Key Metrics",
    "bodyText": "Customers: 500+\nAvg Contract Value: $50K\nChurn Rate: 2%\nNPS Score: 72\n\nRegion Performance:\n- North America: 60%\n- Europe: 25%\n- APAC: 15%"
  }'
```

---

## Exemplo 4: Disparar a Geração do PPTX

### cURL
```bash
curl -X POST http://localhost:3000/api/presentations/1/generate \
  -H "Content-Type: application/json"
```

### Resposta (202 Accepted)
```json
{
  "presentationId": 1,
  "status": "PROCESSING",
  "message": "Presentation generation started"
}
```

### No Backend (Flask)
A função `_generate_pptx_async()` rodará em uma thread separada:

```
1. Fetch presentation #1 from MySQL
2. Get slides 1, 2, 3
3. Generate PPTX file:
   - Title slide (from title)
   - Content slide 1 (header + body)
   - Content slide 2 (header + body)
   - Content slide 3 (header + body)
4. Save to /presentations/presentation_1_20260106_120000.pptx
5. Update status to COMPLETED
```

---

## Exemplo 5: Verificar Status com Polling

### JavaScript/TypeScript
```typescript
const pollPresentationStatus = async (presentationId: number) => {
  let isComplete = false;
  let attempt = 0;
  const maxAttempts = 300; // 5 minutos com 1s interval

  while (!isComplete && attempt < maxAttempts) {
    attempt++;
    
    const response = await fetch(`/api/presentations/${presentationId}`);
    const presentation = await response.json();
    
    console.log(`Attempt ${attempt}: Status = ${presentation.status}`);
    
    if (presentation.status === 'COMPLETED') {
      console.log('✅ PPTX pronto!');
      console.log('Download:', presentation.fileUrl);
      isComplete = true;
      return presentation;
    } else if (presentation.status === 'FAILED') {
      console.error('❌ Erro:', presentation.errorMessage);
      throw new Error(presentation.errorMessage);
    }
    
    // Wait 1 second before next poll
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  
  throw new Error('Timeout waiting for presentation');
};

// Usage
const result = await pollPresentationStatus(1);
```

### cURL com Loop
```bash
#!/bin/bash
PRESENTATION_ID=1

for i in {1..300}; do
  echo "Check $i..."
  STATUS=$(curl -s http://localhost:3000/api/presentations/$PRESENTATION_ID | jq '.status')
  
  if [ "$STATUS" == "\"COMPLETED\"" ]; then
    echo "✅ PPTX gerado!"
    break
  elif [ "$STATUS" == "\"FAILED\"" ]; then
    echo "❌ Falhou"
    break
  fi
  
  sleep 1
done
```

---

## Exemplo 6: Listar Apresentações do Usuário

### cURL
```bash
curl "http://localhost:3000/api/presentations?userId=1"
```

### Resposta (200 OK)
```json
[
  {
    "id": 1,
    "userId": 1,
    "title": "Q1 2026 Sales Report",
    "status": "COMPLETED",
    "fileUrl": "/presentations/presentation_1_20260106_120000.pptx",
    "createdAt": "2026-01-06T12:00:00Z",
    "updatedAt": "2026-01-06T12:05:00Z",
    "slideContents": [
      {
        "id": 1,
        "slideNumber": 1,
        "header": "Q1 2026 Results",
        "bodyText": "Consolidated Sales Performance..."
      },
      {
        "id": 2,
        "slideNumber": 2,
        "header": "Revenue Growth",
        "bodyText": "Total Revenue: $2.5M..."
      },
      {
        "id": 3,
        "slideNumber": 3,
        "header": "Key Metrics",
        "bodyText": "Customers: 500+..."
      }
    ]
  }
]
```

---

## Exemplo 7: Obter uma Apresentação Específica

### cURL
```bash
curl "http://localhost:3000/api/presentations/1"
```

### Resposta (200 OK)
```json
{
  "id": 1,
  "userId": 1,
  "title": "Q1 2026 Sales Report",
  "status": "COMPLETED",
  "fileUrl": "/presentations/presentation_1_20260106_120000.pptx",
  "slideContents": [
    {
      "id": 1,
      "slideNumber": 1,
      "header": "Q1 2026 Results",
      "bodyText": "Consolidated Sales Performance\n\nJanuary - March 2026"
    },
    // ... outros slides
  ]
}
```

---

## Exemplo 8: Código TypeScript Completo (Next.js)

```typescript
'use client';

import { useState } from 'react';
import { prisma } from '@/lib/prisma';
import { flaskClient } from '@/lib/flask-client';

export default function PresentationForm() {
  const [userId, setUserId] = useState('1');
  const [title, setTitle] = useState('My Presentation');
  const [slides, setSlides] = useState([
    { slideNumber: 1, header: 'Title', bodyText: 'Content' }
  ]);
  const [status, setStatus] = useState('idle'); // idle, generating, completed, error

  const handleGenerate = async () => {
    try {
      setStatus('generating');

      // 1. Create presentation
      const presentation = await fetch('/api/presentations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId: parseInt(userId), title })
      }).then(r => r.json());

      const presentationId = presentation.id;

      // 2. Add slides
      for (const slide of slides) {
        await fetch('/api/slides', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            presentationId,
            ...slide
          })
        });
      }

      // 3. Trigger generation
      await fetch(`/api/presentations/${presentationId}/generate`, {
        method: 'POST'
      });

      // 4. Poll for completion
      let completed = false;
      let attempts = 0;
      
      while (!completed && attempts < 300) {
        await new Promise(r => setTimeout(r, 1000));
        
        const result = await fetch(`/api/presentations/${presentationId}`)
          .then(r => r.json());
        
        if (result.status === 'COMPLETED') {
          setStatus('completed');
          console.log('Download from:', result.fileUrl);
          completed = true;
        } else if (result.status === 'FAILED') {
          setStatus('error');
          console.error('Error:', result.errorMessage);
          break;
        }
        
        attempts++;
      }
    } catch (error) {
      setStatus('error');
      console.error('Error:', error);
    }
  };

  return (
    <div>
      <h1>Gerador de Apresentações</h1>
      
      <input
        type="number"
        value={userId}
        onChange={(e) => setUserId(e.target.value)}
        placeholder="User ID"
      />
      
      <input
        type="text"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Título"
      />
      
      <button onClick={handleGenerate} disabled={status === 'generating'}>
        {status === 'generating' ? 'Gerando...' : 'Gerar PPTX'}
      </button>
      
      {status === 'completed' && <p>✅ Apresentação gerada!</p>}
      {status === 'error' && <p>❌ Erro ao gerar</p>}
    </div>
  );
}
```

---

## Exemplo 9: Código Python Completo (Flask)

```python
# Teste direto no Python
from database import SessionLocal, Presentation, SlideContent
from pptx_generator import PPTXGenerator

db = SessionLocal()

# Criar apresentação
presentation = Presentation(
    user_id=1,
    title="Test Presentation",
    status="PENDING"
)
db.add(presentation)
db.commit()
db.refresh(presentation)

# Adicionar slides
slide1 = SlideContent(
    presentation_id=presentation.id,
    slide_number=1,
    header="Title",
    body_text="This is content"
)
db.add(slide1)
db.commit()

# Gerar PPTX
gen = PPTXGenerator()
slides_data = [
    {"header": "Title", "body_text": "Content"}
]
filepath = gen.generate(presentation.id, "Test", slides_data)

# Update presentation
presentation.status = "COMPLETED"
presentation.file_url = filepath
db.commit()

print(f"✅ PPTX gerado em: {filepath}")
```

---

## Exemplo 10: Health Check

### cURL
```bash
curl http://localhost:3000/api/health
```

### Resposta (200 OK)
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

Se algum serviço cair:
```json
{
  "status": "degraded",
  "timestamp": "2026-01-06T12:00:00Z",
  "services": {
    "database": "up",
    "flask": "down",
    "alchemy": "down"
  }
}
```

---

## 🧪 Testes Rápidos

### Testar Conectividade
```bash
# MySQL
docker exec pptx_ai_mysql mysql -u pptx_user -p pptx_automation -e "SELECT 1;"

# Flask
curl http://localhost:5000/health

# Next.js
curl http://localhost:3000/api/health
```

### Ver Dados no MySQL
```bash
docker exec pptx_ai_mysql mysql -u pptx_user -p pptx_automation
> SELECT * FROM users;
> SELECT * FROM presentations;
> SELECT * FROM slide_contents;
```

### Logs do Flask
```python
# No arquivo app.py, logs são impressos:
logger.info(f"Presentation {presentation_id} generated successfully")
logger.error(f"Error generating PPTX: {e}")
```

---

## 💾 Dados Esperados

Após seguir os exemplos acima:

### Banco de Dados MySQL
```
users:
- id: 1
- email: john.doe@example.com
- name: John Doe

presentations:
- id: 1
- user_id: 1
- title: Q1 2026 Sales Report
- status: COMPLETED
- file_url: /presentations/presentation_1_...pptx

slide_contents:
- 3 slides com headers e body_text
```

### Sistema de Arquivos
```
worker/presentations/
└── presentation_1_20260106_120000.pptx
```

---

## 📊 Fluxo Resumido

```
1. Create User (POST /api/users)
   → DB: INSERT INTO users

2. Create Presentation (POST /api/presentations)
   → DB: INSERT INTO presentations (status=PENDING)

3. Add Slides (POST /api/slides × 3)
   → DB: INSERT INTO slide_contents × 3

4. Generate PPTX (POST /api/presentations/1/generate)
   → DB: UPDATE presentations SET status=PROCESSING
   → Flask: Thread de geração inicia
   → Wait...
   → DB: UPDATE presentations SET status=COMPLETED, file_url=...

5. Poll Status (GET /api/presentations/1)
   → Return presentation with fileUrl

6. Download PPTX
   → Access /presentations/presentation_1_....pptx
```

---

**Pronto para testar! Boa sorte! 🚀**
