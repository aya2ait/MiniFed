
import grpc
import time

from distributed.coordinator import coordinator_pb2 as pb
from distributed.coordinator import coordinator_pb2_grpc as rpc

from .trainer import LocalTrainer


class ParticipantService:

    def __init__(self, participant_id, name, local_data, coordinator_address="localhost:50051"):
        self.participant_id = participant_id
        self.name = name
        self.local_data = local_data
        self.coordinator_address = coordinator_address

        self.channel = grpc.insecure_channel(coordinator_address)
        self.client = rpc.CoordinatorServiceStub(self.channel)

        print(f"[Participant {self.participant_id}] Service initialized")

    # --------------------
    # Register Participant
    # --------------------

    def register(self):

        response = self.client.RegisterParticipant(
            pb.RegisterParticipantRequest(
                participant=pb.ParticipantInfo(
                    participant_id=self.participant_id,
                    name=self.name,
                    sample_count=len(self.local_data)
                )
            )
        )

        print(f"[Participant {self.participant_id}] {response.message}")

        return response.success

    # --------------------
    # Request Training Task
    # --------------------

    def request_task(self):

        return self.client.GetTrainingTask(
            pb.GetTrainingTaskRequest(
                participant_id=self.participant_id
            )
        )

    # --------------------
    # Execute Training
    # --------------------

    def train(self, config):

        local_weight = LocalTrainer.train(
            self.local_data,
            config
        )

        return pb.TrainingResult(
            participant_id=self.participant_id,
            local_weight=local_weight,
            sample_count=len(self.local_data)
        )

    # --------------------
    # Submit Training Result
    # --------------------

    def submit_result(self, job_id, result):

        response = self.client.SubmitTrainingResult(
            pb.SubmitTrainingResultRequest(
                job_id=job_id,
                result=result
            )
        )

        print(f"[Participant {self.participant_id}] {response.message}")

        return response.success

    # --------------------
    # Main Participant Loop
    # --------------------

    def run(self):
        print(f"[Participant {self.participant_id}] Waiting for registration and training task...")

        try:
            while True:
                task = self.request_task()

                if task.task_available:
                    print(f"[Participant {self.participant_id}] Task received: {task.job_id}")

                    result = self.train(task.config)

                    if self.submit_result(task.job_id, result):
                        print(f"[Participant {self.participant_id}] Training completed")
                    else:
                        print(f"[Participant {self.participant_id}] Failed to submit result")

                    break

                time.sleep(2)

        except grpc.RpcError as error:
            print(f"[Participant {self.participant_id}] Communication error: {error}")

        finally:
            self.channel.close()
            print(f"[Participant {self.participant_id}] Service stopped")
