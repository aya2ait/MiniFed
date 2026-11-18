# MiniFed – Federated Learning Workflow

## 1. Overview

This document describes the execution workflow of the MiniFed monolithic application.

The workflow simulates a federated learning process involving multiple participants. Each participant performs local training, produces a local result, and submits it to the central system. The system then aggregates the results to calculate the global model.

## 2. Workflow Diagram

```mermaid
flowchart TD
    A([Start]) --> B[Initialize FederatedLearningSystem]
    B --> C[Register Participants]
    C --> D[Create Training Job]
    D --> E[Set Status: PENDING]
    E --> F[Start Training Job]
    F --> G[Set Status: RUNNING]

    G --> H[Retrieve Training Configuration]
    H --> I[Execute Local Training]
    I --> J[Generate TrainingResult]
    J --> K[Submit Local Result]
    K --> L{All Results Collected?}

    L -- No --> H
    L -- Yes --> M[Aggregate Local Results]
    M --> N[Calculate Global Model]
    N --> O[Set Status: COMPLETED]
    O --> P[Display Final Results]
    P --> Q([End])

    I -. Execution Error .-> R[Set Status: FAILED]
    R --> Q
```

## 3. Workflow Description

### Step 1: System Initialization

The application creates an instance of FederatedLearningSystem, which initializes the participant registry, training job registry, LocalTrainer, and Aggregator.

### Step 2: Participant Registration

Participants are registered using the `register_participant()` method.

Each participant has:
- A unique identifier.
- A name.
- A local dataset.

The system rejects duplicate participant identifiers.

### Step 3: Training Job Creation

The system creates a training job using `create_training_job()`.

The job contains:
- A unique job identifier.
- The selected participants.
- A TrainingConfig.
- An initial PENDING status.

### Step 4: Training Execution

The `start_training()` method changes the job status to RUNNING.

For each selected participant, the system retrieves the training configuration and calls the LocalTrainer.

### Step 5: Local Training

The LocalTrainer calculates the average of the participant's local data.

The resulting TrainingResult contains:
- Participant identifier.
- Local weight.
- Sample count.

This operation is a simplified training simulation rather than a real machine learning algorithm.

### Step 6: Result Submission

Each local result is submitted through `submit_result()`.

The system checks that:
- The training job is running.
- The participant belongs to the job.
- The participant has not already submitted a result.

### Step 7: Global Aggregation

Once all participants have submitted their results, the Aggregator calculates the global model using weighted averaging.

### Step 8: Training Completion

The system changes the job status to COMPLETED and makes the final global model available.

If an exception occurs during training, the job status changes to FAILED.

## 4. Example

The following example uses three participants:

| Participant | Local Data | Local Average | Sample Count |
|---|---|---:|---:|
| A | [5, 10, 15] | 10.0 | 3 |
| B | [10, 20, 30] | 20.0 | 3 |
| C | [15, 30, 45] | 30.0 | 3 |

The global model is calculated as follows:

$$
w_{global} =
\frac{3(10)+3(20)+3(30)}{3+3+3}
= 20.0
$$

The final training job status is COMPLETED.

## 5. Important Note

In this monolithic implementation, all participants and their local datasets are represented inside the same application process. The central system can therefore access participant data.

In Phase 2, participants will run as independent services. Local training will take place within each participant process, and only training results will be sent to the Coordinator Service through gRPC.

This change will provide process-level separation of participant data.