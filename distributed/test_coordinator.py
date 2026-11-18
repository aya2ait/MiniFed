
import grpc

from distributed.coordinator import coordinator_pb2 as pb
from distributed.coordinator import coordinator_pb2_grpc as rpc


def run():

    # Connect to Coordinator
    channel = grpc.insecure_channel("localhost:50051")
    client = rpc.CoordinatorServiceStub(channel)

    print("\n===== REGISTER PARTICIPANTS =====")

    # Register Participant A
    response_a = client.RegisterParticipant(
        pb.RegisterParticipantRequest(
            participant=pb.ParticipantInfo(
                participant_id="A",
                name="Participant A",
                sample_count=3
            )
        )
    )
    print("Participant A:", response_a.message)

    # Register Participant B
    response_b = client.RegisterParticipant(
        pb.RegisterParticipantRequest(
            participant=pb.ParticipantInfo(
                participant_id="B",
                name="Participant B",
                sample_count=3
            )
        )
    )
    print("Participant B:", response_b.message)

    print("\n===== CREATE TRAINING JOB =====")

    # Create job (PENDING)
    create_response = client.CreateTrainingJob(
        pb.CreateTrainingJobRequest(
            participant_ids=["A", "B"],
            config=pb.TrainingConfig(
                learning_rate=0.01,
                rounds=1,
                model_parameters=0.0
            )
        )
    )

    job_id = create_response.job_id

    print("Job ID:", job_id)
    print("Status:", pb.TrainingStatus.Name(create_response.status))
    print("Message:", create_response.message)

    print("\n===== START TRAINING =====")

    # Start job (RUNNING)
    start_response = client.StartTraining(
        pb.StartTrainingRequest(job_id=job_id)
    )

    print("Success:", start_response.success)
    print("Status:", pb.TrainingStatus.Name(start_response.status))

    print("\n===== GET TRAINING TASKS =====")

    # Participant A requests its task
    task_a = client.GetTrainingTask(
        pb.GetTrainingTaskRequest(participant_id="A")
    )

    print("Participant A task available:", task_a.task_available)

    # Participant B requests its task
    task_b = client.GetTrainingTask(
        pb.GetTrainingTaskRequest(participant_id="B")
    )

    print("Participant B task available:", task_b.task_available)

    print("\n===== SUBMIT TRAINING RESULTS =====")

    # Simulated local result from A
    result_a = client.SubmitTrainingResult(
        pb.SubmitTrainingResultRequest(
            job_id=job_id,
            result=pb.TrainingResult(
                participant_id="A",
                local_weight=10.0,
                sample_count=3
            )
        )
    )

    print("Participant A:", result_a.message)

    # Simulated local result from B
    result_b = client.SubmitTrainingResult(
        pb.SubmitTrainingResultRequest(
            job_id=job_id,
            result=pb.TrainingResult(
                participant_id="B",
                local_weight=20.0,
                sample_count=3
            )
        )
    )

    print("Participant B:", result_b.message)

    print("\n===== FINAL TRAINING STATUS =====")

    status_response = client.GetTrainingStatus(
        pb.GetTrainingStatusRequest(job_id=job_id)
    )

    print("Job ID:", status_response.job_id)
    print("Status:", pb.TrainingStatus.Name(status_response.status))
    print("Global model:", status_response.global_model)
    print("Has global model:", status_response.has_global_model)

    channel.close()


if __name__ == "__main__":
    run()
