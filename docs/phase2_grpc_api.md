
# Phase 2 - gRPC API Documentation

## 1. Introduction

MiniFed uses gRPC and Protocol Buffers to enable communication between the Management Client, the Coordinator Service, and independent Participant Services.

The communication contract is defined in:

`distributed/proto/coordinator.proto`

The Coordinator exposes six RPC methods through the `CoordinatorService`.

All remote operations are performed using gRPC. Protocol Buffers define the structure of requests and responses.

## 2. CoordinatorService RPC Methods

### 2.1 RegisterParticipant

**Purpose:**

Registers a new participant in the federated learning system.

**Request: RegisterParticipantRequest**

Contains a `ParticipantInfo` message with:

| Field | Type | Description |
|---|---|---|
| participant_id | string | Unique participant identifier |
| name | string | Participant name |
| sample_count | int32 | Number of local data samples |

**Response: RegisterParticipantResponse**

| Field | Type | Description |
|---|---|---|
| success | bool | Indicates whether registration succeeded |
| message | string | Operation result message |

**Behavior:**

1. The Management Client sends participant information.
2. The Coordinator checks whether the participant ID already exists.
3. It validates that the sample count is positive.
4. If validation succeeds, the participant is stored in the Coordinator.

**Example:**

The Management Client registers Participant A and Participant B before creating a training job.

---

### 2.2 CreateTrainingJob

**Purpose:**

Creates a new federated training experiment without starting its execution.

**Request: CreateTrainingJobRequest**

| Field | Type | Description |
|---|---|---|
| participant_ids | repeated string | IDs of participants involved in the experiment |
| config | TrainingConfig | Training configuration |

The `TrainingConfig` message contains:

| Field | Type | Description |
|---|---|---|
| learning_rate | double | Learning rate parameter |
| rounds | int32 | Number of training rounds |
| model_parameters | double | Initial model parameter |

**Response: CreateTrainingJobResponse**

| Field | Type | Description |
|---|---|---|
| job_id | string | Generated training job identifier |
| status | TrainingStatus | Initial job status |
| message | string | Operation result message |

**Behavior:**

1. The Coordinator checks that the participant list is not empty.
2. It checks for duplicate participant IDs.
3. It verifies that all participants are registered.
4. It creates a new training job.
5. The initial status is `TRAINING_STATUS_PENDING`.

**Example:**

The Coordinator creates `JOB-001` with Participants A and B.

---

### 2.3 StartTraining

**Purpose:**

Starts the execution of an existing training job.

**Request: StartTrainingRequest**

| Field | Type | Description |
|---|---|---|
| job_id | string | Identifier of the training job |

**Response: StartTrainingResponse**

| Field | Type | Description |
|---|---|---|
| success | bool | Indicates whether the operation succeeded |
| status | TrainingStatus | Current job status |
| message | string | Operation result message |

**Behavior:**

1. The Coordinator searches for the specified job.
2. It verifies that the job exists.
3. It checks that its current status is `TRAINING_STATUS_PENDING`.
4. If the checks succeed, the status changes to `TRAINING_STATUS_RUNNING`.

**Example:**

The Management Client starts `JOB-001` after its creation.

**Important:**

Job creation and job execution are two separate operations.

---

### 2.4 GetTrainingTask

**Purpose:**

Allows a participant to request an available training task from the Coordinator.

**Request: GetTrainingTaskRequest**

| Field | Type | Description |
|---|---|---|
| participant_id | string | Identifier of the requesting participant |

**Response: GetTrainingTaskResponse**

| Field | Type | Description |
|---|---|---|
| task_available | bool | Indicates whether a task is available |
| job_id | string | Identifier of the assigned training job |
| config | TrainingConfig | Training configuration |

**Behavior:**

1. The participant periodically sends a task request.
2. The Coordinator checks whether the participant is registered.
3. It searches for a running job involving that participant.
4. It checks that the participant has not already submitted a result for that job.
5. If a task is available, the Coordinator returns the job ID and configuration.
6. Otherwise, it returns `task_available = false`.

**Example:**

Participant A requests a task and receives `JOB-001` with its training configuration.

**Communication model:**

Participants use polling: they periodically call `GetTrainingTask` until a task becomes available.

---

### 2.5 SubmitTrainingResult

**Purpose:**

Allows a participant to submit its local training result to the Coordinator.

**Request: SubmitTrainingResultRequest**

| Field | Type | Description |
|---|---|---|
| job_id | string | Identifier of the training job |
| result | TrainingResult | Local training result |

The `TrainingResult` message contains:

| Field | Type | Description |
|---|---|---|
| participant_id | string | Identifier of the participant |
| local_weight | double | Locally calculated model value |
| sample_count | int32 | Number of local samples |

**Response: SubmitTrainingResultResponse**

| Field | Type | Description |
|---|---|---|
| success | bool | Indicates whether submission succeeded |
| message | string | Operation result message |

**Behavior:**

1. The Coordinator verifies that the training job exists.
2. It checks that the job is currently running.
3. It verifies that the participant belongs to the job.
4. It prevents duplicate result submissions.
5. It checks that the submitted sample count matches the registered sample count.
6. It stores the result.
7. When all expected participants have submitted their results, the Coordinator performs weighted aggregation and marks the job as completed.

**Example:**

Participant A submits a local weight of `10.0`, while Participant B submits `20.0`.

---

### 2.6 GetTrainingStatus

**Purpose:**

Allows the Management Client to monitor the progress and results of a training job.

**Request: GetTrainingStatusRequest**

| Field | Type | Description |
|---|---|---|
| job_id | string | Identifier of the training job |

**Response: GetTrainingStatusResponse**

| Field | Type | Description |
|---|---|---|
| job_id | string | Training job identifier |
| status | TrainingStatus | Current job status |
| results | repeated TrainingResult | Collected local results |
| has_global_model | bool | Indicates whether a global model is available |
| global_model | double | Aggregated global model value |
| message | string | Operation result message |

**Behavior:**

1. The Management Client periodically requests the training status.
2. The Coordinator retrieves the job information.
3. It returns the current status and collected results.
4. When aggregation is completed, it also returns the global model.

**Example:**

The Management Client monitors `JOB-001` until its status becomes `TRAINING_STATUS_COMPLETED`.

The final global model is `15.0`.

---

## 3. Training Status Enumeration

The `TrainingStatus` enumeration defines the possible states of a training job.

| Value | Description |
|---|---|
| TRAINING_STATUS_UNSPECIFIED | Default unspecified state |
| TRAINING_STATUS_PENDING | Job created but not started |
| TRAINING_STATUS_RUNNING | Job currently executing |
| TRAINING_STATUS_COMPLETED | All expected results received and aggregated |
| TRAINING_STATUS_FAILED | Job failed |

## 4. RPC Summary

| RPC Method | Main Caller | Responsibility |
|---|---|---|
| RegisterParticipant | Management Client | Register a participant |
| CreateTrainingJob | Management Client | Create a training experiment |
| StartTraining | Management Client | Start an experiment |
| GetTrainingTask | Participant | Request a training task |
| SubmitTrainingResult | Participant | Submit a local result |
| GetTrainingStatus | Management Client | Monitor training progress |

## 5. Conclusion

The six RPC methods provide the communication interface required by the distributed MiniFed architecture.

The Management Client handles experiment management, while Participant Services independently request tasks, execute local training, and submit their results.

The Coordinator manages the training lifecycle and aggregates the local results to produce the global model.
