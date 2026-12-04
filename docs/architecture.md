# SmartQ architecture

```mermaid
flowchart LR
    Patient[Patient portal] -->|book token / check live status| Flask[Flask application]
    Staff[Staff desk] -->|call, start, complete, no-show, delay| Flask
    Admin[Admin analytics] -->|view metrics| Flask

    Flask --> Routes[Patient, staff and admin routes]
    Routes --> Queue[Queue service]
    Routes --> Prediction[Prediction service]
    Routes --> Triage[Triage service]
    Routes --> Analytics[Analytics service]

    Queue --> DB[(SQLite database)]
    Prediction --> DB
    Analytics --> DB
    Prediction -. optional regression refinement .-> Model[ml/model.pkl]
    Triage -. optional API call .-> Groq[Groq API]
```

The browser receives standard Flask pages plus small JSON endpoints for live token status and analytics. SQLite keeps the project simple to deploy and suitable for a single clinic; the service layer keeps queue rules and ETA calculations separate from the user interface.
