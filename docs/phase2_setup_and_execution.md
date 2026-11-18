
# Phase 2 - Installation and Execution Guide

## 1. Introduction

This document explains how to install, configure, compile, and execute the distributed MiniFed application.

The distributed architecture consists of:

- Coordinator Service: Python
- Participant Services: Python
- Management Client: Java 17
- Communication: gRPC and Protocol Buffers

## 2. Prerequisites

The following tools are required:

| Tool | Version |
|---|---|
| Python | 3.12 |
| Java JDK | 17 |
| Apache Maven | 3.9.9 |
| gRPC Python | 1.85.3 |
| Protocol Buffers | 7.36.2 |

Make sure Python, Java, and Maven are available from the terminal.

Verify the installations:

```powershell
python --version
java -version
mvn -version
```

## 3. Project Structure

The main distributed project structure is:

```text
MiniFed/
├── distributed/
│   ├── proto/
│   │   └── coordinator.proto
│   ├── coordinator/
│   │   ├── server.py
│   │   ├── coordinator_pb2.py
│   │   └── coordinator_pb2_grpc.py
│   ├── participant/
│   │   ├── trainer.py
│   │   ├── participant_service.py
│   │   ├── participant_a.py
│   │   └── participant_b.py
│   └── management-client/
│       └── java/
│           ├── pom.xml
│           └── src/
├── docs/
├── monolithic/
├── tests/
├── requirements.txt
└── README.md
```

## 4. Python Environment Setup

Open a terminal in the project root directory.

```powershell
cd C:\dev\Minifed
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

The main dependencies are:

- `grpcio`: gRPC communication.
- `grpcio-tools`: Protocol Buffer code generation.
- `protobuf`: Protocol Buffer message serialization.
- `pytest`: Automated testing.

## 5. Generate Python gRPC Code

The gRPC Python classes are generated from the Protocol Buffer contract.

The contract is located at:

`distributed/proto/coordinator.proto`

From the project root, execute:

```powershell
python -m grpc_tools.protoc -I distributed/proto --python_out=distributed/coordinator --grpc_python_out=distributed/coordinator distributed/proto/coordinator.proto
```

This generates:

- `distributed/coordinator/coordinator_pb2.py`
- `distributed/coordinator/coordinator_pb2_grpc.py`

**Important:** With the current package structure, verify that the generated gRPC file imports the message module relatively:

```python
from . import coordinator_pb2 as coordinator__pb2
```

If it contains an absolute import instead, replace it with the relative import above.

## 6. Compile the Java Management Client

Navigate to the Java client directory:

```powershell
cd distributed/management-client/java
```

Compile the project and generate the Java gRPC classes:

```powershell
mvn clean compile
```

The Maven build generates the required Java classes from `coordinator.proto`.

A successful compilation should display:

```text
[INFO] BUILD SUCCESS
```

## 7. Running the Distributed Application

The application requires four independent terminal windows.

All Python commands must be executed from the project root with the virtual environment activated.

### Terminal 1 - Start the Coordinator

```powershell
cd C:\dev\Minifed
python -m distributed.coordinator.server
```

Expected output:

```text
[Coordinator] Server listening on port 50051
```

The Coordinator listens for gRPC requests on port `50051`.

### Terminal 2 - Start Participant A

```powershell
cd C:\dev\Minifed
python -m distributed.participant.participant_a
```

Expected initial output:

```text
[Participant A] Service initialized
[Participant A] Waiting for registration and training task...
```

### Terminal 3 - Start Participant B

```powershell
cd C:\dev\Minifed
python -m distributed.participant.participant_b
```

Expected initial output:

```text
[Participant B] Service initialized
[Participant B] Waiting for registration and training task...
```

Both participants remain active and periodically request available tasks from the Coordinator.

### Terminal 4 - Execute the Management Client

```powershell
cd C:\dev\Minifed\distributed\management-client\java
mvn exec:java "-Dexec.mainClass=com.minifed.client.ManagementClient"
```

The Management Client performs the following operations:

1. Registers Participant A and Participant B.
2. Creates a training job.
3. Starts the training job.
4. Monitors the training status.
5. Displays the local results and global model.

## 8. Expected Execution Results

The example uses the following local datasets:

| Participant | Local Dataset |
|---|---|
| A | [5, 10, 15] |
| B | [10, 20, 30] |

The local training simulation produces:

| Participant | Local Weight | Sample Count |
|---|---:|---:|
| A | 10.0 | 3 |
| B | 20.0 | 3 |

The Coordinator aggregates the local results using weighted averaging:

\[
W_{global} =
\frac{\sum_{i=1}^{n} w_i \times N_i}
{\sum_{i=1}^{n} N_i}
\]

The expected global model is:

\[
W_{global} =
\frac{10 \times 3 + 20 \times 3}{3+3}
= 15.0
\]

Expected final output:

```text
===== TRAINING COMPLETED =====
Participant B -> Local weight: 20.0
Participant A -> Local weight: 10.0
Global model: 15.0
```

The final training status is:

`TRAINING_STATUS_COMPLETED`

## 9. Running Automated Tests

From the project root, with the Python virtual environment activated:

```powershell
python -m pytest tests/ -v
```

To run the distributed Coordinator integration test:

```powershell
python -m distributed.test_coordinator
```

The Coordinator must be running before executing the integration test.

## 10. Important Notes

- The Coordinator and each Participant run as independent processes.
- The Management Client is implemented in Java.
- The Coordinator and Participant Services are implemented in Python.
- All remote communication uses gRPC and Protocol Buffers.
- Participants keep their local datasets inside their own processes.
- Participants periodically poll the Coordinator for available tasks.
- Only local training results are submitted to the Coordinator.
- The current local training implementation is a simplified simulation based on calculating dataset averages, not a full machine learning optimization algorithm.

## 11. Conclusion

The distributed MiniFed application demonstrates a simplified federated learning workflow using independent services, gRPC communication, Protocol Buffers, local computation, and centralized aggregation.
