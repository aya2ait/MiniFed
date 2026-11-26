# MiniFed

> A minimal federated learning framework, built first as a monolith and then split into distributed services communicating over **gRPC**.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![gRPC](https://img.shields.io/badge/gRPC-Protobuf-244c5a?logo=google&logoColor=white)
![Java](https://img.shields.io/badge/Java-17-ED8B00?logo=openjdk&logoColor=white)
![pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)

In federated learning, participants train on their **own local data** and share only their model updates, never the raw data. A coordinator then aggregates those updates into a global model.

MiniFed reproduces this workflow end to end, with a focus on the **system design**: participant registration, job lifecycle, task distribution, result collection and weighted aggregation (FedAvg). Local training is deliberately simulated so that the architecture stays the centre of the project.

---

## Architecture

```mermaid
flowchart LR
    MC[Management Client<br/>Java 17] -- gRPC --> C[Coordinator<br/>Python]
    PA[Participant A<br/>local data] -- gRPC: get task / submit result --> C
    PB[Participant B<br/>local data] -- gRPC: get task / submit result --> C
    C --> AGG[FedAvg aggregation<br/>→ global model]
```

| Component | Role |
|---|---|
| **Coordinator** (`distributed/coordinator`) | gRPC server (port 50051). Registers participants, manages training jobs, hands out tasks, aggregates results. |
| **Participants** (`distributed/participant`) | Poll the coordinator for tasks, train on their local data, submit only the result (weight + sample count). |
| **Management Client** (`distributed/management-client/java`) | Java client that drives a full scenario: register, create job, start, monitor, show the global model. |
| **API contract** (`distributed/proto/coordinator.proto`) | Six RPCs: `RegisterParticipant`, `CreateTrainingJob`, `StartTraining`, `GetTrainingTask`, `SubmitTrainingResult`, `GetTrainingStatus`. |

### Job lifecycle

`PENDING` → `RUNNING` → `COMPLETED` (or `FAILED`)

### Aggregation (FedAvg)

The global model is the average of local weights, weighted by each participant's number of samples:

$$W_{global} = \frac{\sum_i w_i \cdot N_i}{\sum_i N_i}$$

---

## Two phases

| Phase | Description | Docs |
|---|---|---|
| **1. Monolithic** | All components in one Python app, organised into models and services, with unit tests. | [phase1_monolithic.md](docs/phase1_monolithic.md) |
| **2. Distributed** | The same domain split into independent processes behind a Protobuf contract, with a Java client to show the services work across languages. | [phase2_grpc_api.md](docs/phase2_grpc_api.md) |

Architecture, class and workflow diagrams for both phases are in [`docs/diagrams`](docs/diagrams).

---

## Quick start

**Prerequisites:** Python 3.12, Java 17, Maven 3.9

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Run each command in its own terminal, from the project root:

```bash
python -m distributed.coordinator.server        # 1. coordinator (port 50051)
python -m distributed.participant.participant_a # 2. participant A
python -m distributed.participant.participant_b # 3. participant B
```

```bash
# 4. management client
cd distributed/management-client/java
mvn clean compile
mvn exec:java "-Dexec.mainClass=com.minifed.client.ManagementClient"
```

**Expected result:** with local datasets `A = [5, 10, 15]` and `B = [10, 20, 30]`, the local weights are 10.0 and 20.0, and the **global model is 15.0**.

The full guide, including how to regenerate the gRPC code, is in [phase2_setup_and_execution.md](docs/phase2_setup_and_execution.md).

### Tests

```bash
pytest tests/
```

The tests cover registration, duplicate handling, job creation, failure handling, unknown jobs and weighted aggregation.

---

## Project structure

```text
MiniFed/
├── monolithic/          # Phase 1: models + services (aggregator, local trainer, FL system)
├── distributed/
│   ├── proto/           # coordinator.proto (API contract)
│   ├── coordinator/     # gRPC server
│   ├── participant/     # participant services
│   └── management-client/java/
├── docs/                # phase docs + Mermaid diagrams
└── tests/
```

## Possible extensions

- Replace the simulated trainer with a real model (e.g. a PyTorch MLP on MNIST), exchanging weight tensors
- Run several training rounds and add client selection
- Secure communication (TLS) and differential privacy
- Containerise each service with Docker Compose

---

**Author:** Aya Ait Sidi Abdelkrim · [LinkedIn](https://www.linkedin.com/in/aya-ait-sidi-abdelkrim)
