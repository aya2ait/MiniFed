
# Distributed Class Diagram

## Overview

The distributed implementation separates responsibilities between the Coordinator, Participant Services, and Management Client.

Protocol Buffer messages define the data exchanged between these components through gRPC.

## Class Diagram

```mermaid
classDiagram
    direction TB

    class Coordinator {
        -participants
        -jobs
        -lock
        -next_job_id
        +RegisterParticipant(request, context)
        +CreateTrainingJob(request, context)
        +StartTraining(request, context)
        +GetTrainingTask(request, context)
        +SubmitTrainingResult(request, context)
        +GetTrainingStatus(request, context)
    }

    class ParticipantService {
        -participant_id
        -name
        -local_data
        -coordinator_address
        -channel
        -client
        +request_task()
        +train(config)
        +submit_result(job_id, result)
        +run()
    }

    class LocalTrainer {
        +train(local_data, config)$
    }

    class ManagementClient {
        +main(args)$
        +registerParticipant(client, id, name, count)$
    }

    class ParticipantInfo {
        +string participant_id
        +string name
        +int32 sample_count
    }

    class TrainingConfig {
        +double learning_rate
        +int32 rounds
        +double model_parameters
    }

    class TrainingResult {
        +string participant_id
        +double local_weight
        +int32 sample_count
    }

    class TrainingStatus {
        <<enumeration>>
        UNSPECIFIED
        PENDING
        RUNNING
        COMPLETED
        FAILED
    }

    Coordinator --> ParticipantInfo : stores
    Coordinator --> TrainingConfig : uses
    Coordinator --> TrainingResult : collects
    Coordinator --> TrainingStatus : manages

    ParticipantService --> LocalTrainer : uses
    ParticipantService --> TrainingConfig : receives
    ParticipantService --> TrainingResult : produces

    ManagementClient --> ParticipantInfo : registers
    ManagementClient --> TrainingConfig : creates job
    ManagementClient --> TrainingStatus : monitors
```

## Main Responsibilities

### Coordinator

- Registers participants.
- Creates and manages training jobs.
- Assigns tasks to registered participants.
- Collects local training results.
- Computes the weighted average of received results.
- Maintains the global training status.

### ParticipantService

- Connects to the Coordinator using gRPC.
- Periodically requests a training task.
- Executes local training.
- Sends the local result to the Coordinator.
- Keeps its local dataset private.

### LocalTrainer

- Performs the local training simulation.
- Calculates the average value of the participant's local dataset.
- Returns the local weight.

### ManagementClient

- Registers participants through the CLI.
- Creates a training job.
- Starts the training process.
- Monitors the training status.
- Displays local results and the final global model.

## Protocol Buffer Mapping

The following messages are defined in `coordinator.proto`:

| Protobuf structure | Purpose |
|---|---|
| ParticipantInfo | Participant identification and sample count |
| TrainingConfig | Training configuration |
| TrainingResult | Local training result |
| TrainingStatus | Training job state |
| RegisterParticipantRequest/Response | Participant registration |
| CreateTrainingJobRequest/Response | Job creation |
| StartTrainingRequest/Response | Job execution |
| GetTrainingTaskRequest/Response | Task retrieval |
| SubmitTrainingResultRequest/Response | Result submission |
| GetTrainingStatusRequest/Response | Job monitoring |
