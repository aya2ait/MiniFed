# MiniFed – Monolithic Architecture Diagram

## 1. Overview

The MiniFed monolithic architecture consists of a single Python application containing all the components required to simulate a federated learning workflow.

The architecture is divided into three main parts:

- **Main Application:** Entry point of the application.
- **Services:** Handle the business logic and coordinate the training process.
- **Models:** Represent participants, training jobs, configurations, results, and job statuses.

All components execute within the same process and communicate through direct method calls.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Main Application] --> B[FederatedLearningSystem]

    subgraph Models
        C[Participant]
        D[TrainingJob]
        E[TrainingConfig]
        F[TrainingResult]
        G[JobStatus]
    end

    subgraph Services
        H[LocalTrainer]
        I[Aggregator]
    end

    B --> C
    B --> D
    B --> H
    B --> I

    D --> E
    D --> F
    D --> G

    H --> C
    H --> E
    H --> F

    I --> F
    I --> J[Global Model]
```

## 3. Component Responsibilities

| Component | Responsibility |
|---|---|
| Main Application | Initializes the system and executes the application. |
| FederatedLearningSystem | Coordinates participants, training jobs, local training, and aggregation. |
| Participant | Stores participant information and local data. |
| TrainingJob | Represents a training execution and stores its state and results. |
| TrainingConfig | Defines the training parameters. |
| TrainingResult | Stores the result produced by a participant. |
| JobStatus | Defines the possible training job states. |
| LocalTrainer | Simulates local training. |
| Aggregator | Combines local results into a global model. |

## 4. Architectural Characteristics

- Single application and execution process.
- Centralized management of participants and training jobs.
- Direct communication between components.
- No network communication or gRPC calls.
- Local participant data is accessible to the monolithic application.

This architecture serves as the functional foundation for the distributed implementation in Phase 2.