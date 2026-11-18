
# Distributed Workflow

## Overview

The distributed training workflow is initiated by the Management Client.

Two independent Participant Services communicate with the Coordinator through gRPC. Each participant performs local training and submits its result for global aggregation.

## Sequence Diagram

```mermaid
sequenceDiagram
    autonumber

    actor Admin
    participant MC as Management Client (Java)
    participant C as Coordinator (Python)
    participant A as Participant A
    participant B as Participant B

    Admin->>MC: Run CLI

    MC->>C: RegisterParticipant(A)
    C-->>MC: Registration successful

    MC->>C: RegisterParticipant(B)
    C-->>MC: Registration successful

    MC->>C: CreateTrainingJob(A, B, config)
    C-->>MC: JOB-001 (PENDING)

    MC->>C: StartTraining(JOB-001)
    C-->>MC: Training started (RUNNING)

    par Participant A polling
        A->>C: GetTrainingTask(A)
        C-->>A: JOB-001 + TrainingConfig
        Note over A: Local training on Dataset A
        A->>C: SubmitTrainingResult(10.0)
        C-->>A: Result accepted
    and Participant B polling
        B->>C: GetTrainingTask(B)
        C-->>B: JOB-001 + TrainingConfig
        Note over B: Local training on Dataset B
        B->>C: SubmitTrainingResult(20.0)
        C-->>B: Result accepted
    end

    Note over C: Weighted aggregation

    MC->>C: GetTrainingStatus(JOB-001)
    C-->>MC: RUNNING + collected results

    MC->>C: GetTrainingStatus(JOB-001)
    C-->>MC: COMPLETED + global model (15.0)

    MC-->>Admin: Display final results
```

## Workflow Steps

1. The administrator starts the Management Client.
2. The Management Client registers Participant A and Participant B.
3. The Management Client creates a training job with status `PENDING`.
4. The Management Client starts the job, changing its status to `RUNNING`.
5. Each participant periodically calls `GetTrainingTask`.
6. The Coordinator returns the training configuration to each eligible participant.
7. Each participant executes local training using its own dataset.
8. Each participant submits its local training result through `SubmitTrainingResult`.
9. Once all expected results have been received, the Coordinator calculates the weighted average.
10. The Coordinator changes the job status to `COMPLETED`.
11. The Management Client retrieves and displays the final results.

## Aggregation Example

Participant A:

- Local dataset: `[5, 10, 15]`
- Sample count: `3`
- Local weight: `10.0`

Participant B:

- Local dataset: `[10, 20, 30]`
- Sample count: `3`
- Local weight: `20.0`

The Coordinator calculates the global model using weighted averaging:

\[
W_{global} =
\frac{\sum_{i=1}^{n} w_i \times N_i}
{\sum_{i=1}^{n} N_i}
\]

For this execution:

\[
W_{global} =
\frac{10 \times 3 + 20 \times 3}{3+3}
= 15.0
\]

## Final Result

- Participant A local weight: `10.0`
- Participant B local weight: `20.0`
- Global model: `15.0`
- Final job status: `COMPLETED`
