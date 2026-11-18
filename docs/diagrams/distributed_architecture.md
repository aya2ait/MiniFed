
# Distributed Architecture

## Overview

The distributed MiniFed architecture is composed of three independent components:

- **Management Client (Java):** Allows the administrator to register participants, create training jobs, start experiments, and monitor their execution.
- **Coordinator Service (Python):** Manages participant registration, training jobs, task assignment, result collection, and global model aggregation.
- **Participant Services (Python):** Run independently, keep their local datasets, execute local training, and submit their results to the Coordinator.

Communication between components is exclusively based on gRPC and Protocol Buffers.

## Architecture Diagram

```mermaid
flowchart TB
    Admin["Administrator"]

    MC["Management Client<br/>Java 17"]

    subgraph Coordinator["Coordinator Service - Python"]
        GRPC["gRPC Server<br/>Port 50051"]
        REG["Participant Registration"]
        JOB["Training Job Management"]
        TASK["Task Management"]
        AGG["Result Aggregation"]
        STATUS["Training Status Management"]
    end

    subgraph Participants["Independent Participant Processes"]
        PA["Participant A<br/>Python"]
        PB["Participant B<br/>Python"]

        TA["Local Trainer A"]
        TB["Local Trainer B"]

        DA[("Local Dataset A")]
        DB[("Local Dataset B")]
    end

    PROTO["Protocol Buffers<br/>coordinator.proto"]

    Admin --> MC

    MC <-->|"gRPC"| GRPC

    GRPC --> REG
    GRPC --> JOB
    GRPC --> TASK
    GRPC --> AGG
    GRPC --> STATUS

    PA <-->|"gRPC polling<br/>GetTrainingTask"| GRPC
    PB <-->|"gRPC polling<br/>GetTrainingTask"| GRPC

    PA --> TA
    PB --> TB

    DA --> TA
    DB --> TB

    TA -->|"Local result"| PA
    TB -->|"Local result"| PB

    PA -->|"SubmitTrainingResult"| GRPC
    PB -->|"SubmitTrainingResult"| GRPC

    PROTO -.-> MC
    PROTO -.-> GRPC
    PROTO -.-> PA
    PROTO -.-> PB
```

## Communication Model

All remote communication uses the `CoordinatorService` gRPC interface defined in `coordinator.proto`.

- The Management Client communicates with the Coordinator to manage experiments.
- Participants periodically request available training tasks.
- Each participant performs training locally using its own dataset.
- Only local training results are transmitted to the Coordinator.
- The Coordinator aggregates the received results and stores the global model.

## Main Design Principle

Local datasets remain inside their respective Participant Services. The Coordinator receives only the training results required for aggregation.
