# MiniFed – Monolithic Class Diagram

## 1. Overview

This class diagram describes the main classes of the MiniFed monolithic implementation, their attributes, methods, and relationships.

The design separates data structures from business logic to improve modularity and maintainability.

## 2. Class Diagram

```mermaid
classDiagram
    class FederatedLearningSystem {
        +dict participants
        +dict training_jobs
        +LocalTrainer trainer
        +Aggregator aggregator
        +register_participant(participant)
        +create_training_job(config, participant_ids)
        +start_training(job_id)
        +get_training_task(job_id, participant_id)
        +submit_result(job_id, result)
        +get_training_status(job_id)
        -_get_job(job_id)
    }

    class Participant {
        +str participant_id
        +str name
        +list local_data
        +sample_count()
    }

    class TrainingConfig {
        +float learning_rate
        +int rounds
        +float model_parameters
    }

    class TrainingJob {
        +str job_id
        +list participants
        +TrainingConfig config
        +JobStatus status
        +list local_results
        +float global_model
    }

    class TrainingResult {
        +str participant_id
        +float local_weight
        +int sample_count
    }

    class LocalTrainer {
        +train(participant, config) TrainingResult
    }

    class Aggregator {
        +aggregate(results) float
    }

    class JobStatus {
        <<enumeration>>
        PENDING
        RUNNING
        COMPLETED
        FAILED
    }

    FederatedLearningSystem o-- Participant : manages
    FederatedLearningSystem o-- TrainingJob : manages
    FederatedLearningSystem --> LocalTrainer : uses
    FederatedLearningSystem --> Aggregator : uses

    TrainingJob o-- Participant : includes
    TrainingJob *-- TrainingConfig : contains
    TrainingJob *-- TrainingResult : collects
    TrainingJob --> JobStatus : has

    LocalTrainer --> Participant : trains on
    LocalTrainer --> TrainingConfig : uses
    LocalTrainer --> TrainingResult : creates
    Aggregator --> TrainingResult : aggregates
```

## 3. Class Responsibilities

### FederatedLearningSystem
Acts as the central orchestrator. It registers participants, creates training jobs, coordinates local training, collects results, and retrieves job status.

### Participant
Represents a participant and contains its identifier, name, and local dataset. The sample count is calculated from the local data.

### TrainingConfig
Stores the configuration of a training job, including the learning rate, number of rounds, and initial model parameters.

### TrainingJob
Stores the information associated with a training execution, including selected participants, configuration, status, local results, and global model.

### TrainingResult
Represents the output of local training, containing the participant identifier, calculated local weight, and sample count.

### LocalTrainer
Simulates local training and generates a TrainingResult.

### Aggregator
Calculates the global model by combining local results using weighted averaging.

### JobStatus
Defines the four possible states of a training job: PENDING, RUNNING, COMPLETED, and FAILED.

## 4. Relationships

- FederatedLearningSystem manages participants and training jobs.
- FederatedLearningSystem uses LocalTrainer and Aggregator.
- TrainingJob contains a TrainingConfig and collects TrainingResult objects.
- TrainingJob references its selected participants.
- LocalTrainer uses Participant and TrainingConfig to produce a TrainingResult.
- Aggregator processes multiple TrainingResult objects.
- TrainingJob maintains its current JobStatus.

The class diagram represents the current monolithic implementation and provides a reference for the future distributed design.