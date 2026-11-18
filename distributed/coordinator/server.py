
import grpc
import threading

from concurrent import futures

from . import coordinator_pb2 as pb
from . import coordinator_pb2_grpc as rpc


class Coordinator(rpc.CoordinatorServiceServicer):

    def __init__(self):
        self.participants = {}
        self.jobs = {}
        self.lock = threading.Lock()
        self.next_job_id = 1

    # --------------------
    # Register Participant
    # --------------------

    def RegisterParticipant(self, request, context):
        participant = request.participant

        with self.lock:
            if participant.participant_id in self.participants:
                return pb.RegisterParticipantResponse(
                    success=False,
                    message="Participant already registered"
                )

            if participant.sample_count <= 0:
                return pb.RegisterParticipantResponse(
                    success=False,
                    message="Sample count must be positive"
                )

            self.participants[participant.participant_id] = participant

        print(f"[Coordinator] Participant registered: {participant.participant_id}")

        return pb.RegisterParticipantResponse(
            success=True,
            message="Participant registered successfully"
        )

    # --------------------
    # Create Training Job
    # --------------------

    def CreateTrainingJob(self, request, context):

        with self.lock:
            participant_ids = list(request.participant_ids)

            if not participant_ids:
                return pb.CreateTrainingJobResponse(
                    status=pb.TRAINING_STATUS_FAILED,
                    message="At least one participant is required"
                )

            if len(participant_ids) != len(set(participant_ids)):
                return pb.CreateTrainingJobResponse(
                    status=pb.TRAINING_STATUS_FAILED,
                    message="Duplicate participant IDs"
                )

            unknown = [
                participant_id
                for participant_id in participant_ids
                if participant_id not in self.participants
            ]

            if unknown:
                return pb.CreateTrainingJobResponse(
                    status=pb.TRAINING_STATUS_FAILED,
                    message=f"Unknown participants: {unknown}"
                )

            job_id = f"JOB-{self.next_job_id:03d}"
            self.next_job_id += 1

            self.jobs[job_id] = {
                "participant_ids": participant_ids,
                "config": request.config,
                "status": pb.TRAINING_STATUS_PENDING,
                "results": {},
                "global_model": None
            }

        print(f"[Coordinator] Training job created: {job_id}")

        return pb.CreateTrainingJobResponse(
            job_id=job_id,
            status=pb.TRAINING_STATUS_PENDING,
            message="Training job created successfully"
        )

    # --------------------
    # Start Training
    # --------------------

    def StartTraining(self, request, context):

        with self.lock:
            job = self.jobs.get(request.job_id)

            if job is None:
                return pb.StartTrainingResponse(
                    success=False,
                    status=pb.TRAINING_STATUS_UNSPECIFIED,
                    message="Training job not found"
                )

            if job["status"] != pb.TRAINING_STATUS_PENDING:
                return pb.StartTrainingResponse(
                    success=False,
                    status=job["status"],
                    message="Training job cannot be started"
                )

            job["status"] = pb.TRAINING_STATUS_RUNNING

        print(f"[Coordinator] Training job started: {request.job_id}")

        return pb.StartTrainingResponse(
            success=True,
            status=pb.TRAINING_STATUS_RUNNING,
            message="Training started successfully"
        )

    # --------------------
    # Get Training Task
    # --------------------

    def GetTrainingTask(self, request, context):

        with self.lock:
            participant_id = request.participant_id

            if participant_id not in self.participants:
                return pb.GetTrainingTaskResponse(task_available=False)

            for job_id, job in self.jobs.items():

                if (
                    job["status"] == pb.TRAINING_STATUS_RUNNING
                    and participant_id in job["participant_ids"]
                    and participant_id not in job["results"]
                ):
                    print(
                        f"[Coordinator] Task {job_id} assigned to "
                        f"{participant_id}"
                    )

                    return pb.GetTrainingTaskResponse(
                        task_available=True,
                        job_id=job_id,
                        config=job["config"]
                    )

        return pb.GetTrainingTaskResponse(task_available=False)

    # --------------------
    # Submit Training Result
    # --------------------

    def SubmitTrainingResult(self, request, context):

        with self.lock:
            job = self.jobs.get(request.job_id)
            result = request.result

            if job is None:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Training job not found"
                )

            if job["status"] != pb.TRAINING_STATUS_RUNNING:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Training job is not running"
                )

            participant_id = result.participant_id

            if participant_id not in job["participant_ids"]:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Participant is not part of this job"
                )

            if participant_id in job["results"]:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Result already submitted"
                )

            expected_samples = self.participants[participant_id].sample_count

            if result.sample_count != expected_samples:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Invalid sample count"
                )

            if result.sample_count <= 0:
                return pb.SubmitTrainingResultResponse(
                    success=False,
                    message="Sample count must be positive"
                )

            job["results"][participant_id] = result

            print(
                f"[Coordinator] Result received from {participant_id}: "
                f"{result.local_weight}"
            )

            if len(job["results"]) == len(job["participant_ids"]):

                results = list(job["results"].values())

                total_samples = sum(
                    result.sample_count for result in results
                )

                global_model = sum(
                    result.local_weight * result.sample_count
                    for result in results
                ) / total_samples

                job["global_model"] = global_model
                job["status"] = pb.TRAINING_STATUS_COMPLETED

                print(
                    f"[Coordinator] Job {request.job_id} completed. "
                    f"Global model: {global_model}"
                )

        return pb.SubmitTrainingResultResponse(
            success=True,
            message="Training result submitted successfully"
        )

    # --------------------
    # Get Training Status
    # --------------------

    def GetTrainingStatus(self, request, context):

        with self.lock:
            job = self.jobs.get(request.job_id)

            if job is None:
                return pb.GetTrainingStatusResponse(
                    job_id=request.job_id,
                    status=pb.TRAINING_STATUS_UNSPECIFIED,
                    message="Training job not found"
                )

            return pb.GetTrainingStatusResponse(
                job_id=request.job_id,
                status=job["status"],
                results=list(job["results"].values()),
                has_global_model=job["global_model"] is not None,
                global_model=(
                    job["global_model"]
                    if job["global_model"] is not None
                    else 0.0
                ),
                message="Training status retrieved successfully"
            )


# --------------------
# Start gRPC Server
# --------------------

def serve():

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    rpc.add_CoordinatorServiceServicer_to_server(
        Coordinator(),
        server
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("[Coordinator] Server listening on port 50051")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()
