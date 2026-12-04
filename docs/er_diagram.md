f# SmartQ entity-relationship diagram

```mermaid
erDiagram
    DEPARTMENTS ||--o{ DOCTORS : contains
    PATIENTS ||--o{ TOKENS : receives
    DOCTORS ||--o{ TOKENS : serves
    DOCTORS ||--o{ DOCTOR_EVENTS : has
    DOCTORS ||--o{ CONSULT_LOGS : produces
    TOKENS ||--o| CONSULT_LOGS : records

    DEPARTMENTS {
        int id PK
        string name UK
        string description
    }
    DOCTORS {
        int id PK
        int department_id FK
        string name
        float average_consult_minutes
        boolean is_active
    }
    PATIENTS {
        int id PK
        string name
        string phone
        int age
        datetime created_at
    }
    TOKENS {
        int id PK
        int patient_id FK
        int doctor_id FK
        string token_number
        string source
        string priority
        string status
        int queue_order
        int no_show_count
        string symptoms
    }
    DOCTOR_EVENTS {
        int id PK
        int doctor_id FK
        string event_type
        int minutes
        boolean is_active
    }
    CONSULT_LOGS {
        int id PK
        int token_id FK
        int doctor_id FK
        float duration_minutes
        datetime completed_at
    }
```

The Mermaid diagrams can be opened in GitHub, VS Code with Mermaid preview, or Mermaid Live Editor and exported as PNG if your submission format requires raster diagrams.
