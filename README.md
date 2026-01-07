# Document Extraction Service (Repo 2)

This service consumes classification results, performs field extraction using LLM, and routes results accordingly.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. Configure Kafka settings in `config/config.yaml`

4. Run the service:
```bash
python -m app.main
```

## Architecture

- **Input**: Consumes from `classification_results` Kafka topic
- **Processing**: 
  - Filters by confidence threshold and category
  - Extracts structured fields using OpenAI GPT-4o
- **Output**: 
  - High confidence → `extraction_results` topic
  - Low confidence or "Other" → `hitl_queue` topic

## Configuration

All static configuration is in `config/`:
- `config.yaml`: Kafka, thresholds, LLM settings
- `extraction_schemas.yaml`: Field definitions per category
- `prompts.yaml`: System and user prompts

## Testing
```bash
python -m pytest tests/ -v
```

## Message Flow
```
Repo 1 → classification_results topic
              ↓
        Repo 2 Consumer
              ↓
    ┌─────────────────────┐
    │ Confidence >= 75%   │
    │ Category != "Other" │
    │ Schema exists       │
    └─────────────────────┘
         ↓           ↓
       YES          NO
         ↓           ↓
    LLM Extract   HITL Queue
         ↓
extraction_results topic
```

## Adding New Categories

1. Add schema to `config/extraction_schemas.yaml`
2. Define fields with descriptions
3. Restart service