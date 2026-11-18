
package com.minifed.client;

import com.minifed.grpc.CoordinatorServiceGrpc;
import com.minifed.grpc.CreateTrainingJobRequest;
import com.minifed.grpc.CreateTrainingJobResponse;
import com.minifed.grpc.GetTrainingStatusRequest;
import com.minifed.grpc.GetTrainingStatusResponse;
import com.minifed.grpc.StartTrainingRequest;
import com.minifed.grpc.StartTrainingResponse;
import com.minifed.grpc.TrainingConfig;
import com.minifed.grpc.TrainingStatus;
import com.minifed.grpc.RegisterParticipantRequest;
import com.minifed.grpc.RegisterParticipantResponse;
import com.minifed.grpc.ParticipantInfo;

import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;

import java.util.concurrent.TimeUnit;

public class ManagementClient {

    // ==========================================
    // Register a participant
    // ==========================================

    private static boolean registerParticipant(
            CoordinatorServiceGrpc.CoordinatorServiceBlockingStub client,
            String participantId,
            String name,
            int sampleCount) {

        RegisterParticipantRequest request =
                RegisterParticipantRequest.newBuilder()
                        .setParticipant(
                                ParticipantInfo.newBuilder()
                                        .setParticipantId(participantId)
                                        .setName(name)
                                        .setSampleCount(sampleCount)
                                        .build()
                        )
                        .build();

        RegisterParticipantResponse response =
                client.registerParticipant(request);

        System.out.println(
                "[Management Client] " + response.getMessage()
        );

        return response.getSuccess();
    }

    // ==========================================
    // Main method
    // ==========================================

    public static void main(String[] args) {

        ManagedChannel channel = ManagedChannelBuilder
                .forAddress("localhost", 50051)
                .usePlaintext()
                .build();

        try {
            CoordinatorServiceGrpc.CoordinatorServiceBlockingStub client =
                    CoordinatorServiceGrpc.newBlockingStub(channel);

            // ==========================================
            // 1. Register participants
            // ==========================================

            System.out.println("\n===== REGISTERING PARTICIPANTS =====");

            boolean participantARegistered = registerParticipant(
                    client,
                    "A",
                    "Participant A",
                    3
            );

            boolean participantBRegistered = registerParticipant(
                    client,
                    "B",
                    "Participant B",
                    3
            );

            if (!participantARegistered || !participantBRegistered) {
                System.out.println("Participant registration failed.");
                return;
            }

            // ==========================================
            // 2. Create training configuration
            // ==========================================

            TrainingConfig config = TrainingConfig.newBuilder()
                    .setLearningRate(0.01)
                    .setRounds(1)
                    .setModelParameters(0.0)
                    .build();

            // ==========================================
            // 3. Create training job
            // ==========================================

            System.out.println("\n===== CREATING TRAINING JOB =====");

            CreateTrainingJobRequest createRequest =
                    CreateTrainingJobRequest.newBuilder()
                            .addParticipantIds("A")
                            .addParticipantIds("B")
                            .setConfig(config)
                            .build();

            CreateTrainingJobResponse createResponse =
                    client.createTrainingJob(createRequest);

            String jobId = createResponse.getJobId();

            System.out.println("Job ID: " + jobId);
            System.out.println("Status: " + createResponse.getStatus());
            System.out.println(createResponse.getMessage());

            if (jobId.isEmpty()) {
                System.out.println("Job creation failed.");
                return;
            }

            // ==========================================
            // 4. Start training
            // ==========================================

            System.out.println("\n===== STARTING TRAINING =====");

            StartTrainingResponse startResponse =
                    client.startTraining(
                            StartTrainingRequest.newBuilder()
                                    .setJobId(jobId)
                                    .build()
                    );

            System.out.println(startResponse.getMessage());

            if (!startResponse.getSuccess()) {
                System.out.println("Could not start training.");
                return;
            }

            // ==========================================
            // 5. Monitor training status
            // ==========================================

            System.out.println("\n===== MONITORING TRAINING =====");

            long startTime = System.currentTimeMillis();
            long timeout = 60_000;

            while (System.currentTimeMillis() - startTime < timeout) {

                GetTrainingStatusResponse statusResponse =
                        client.getTrainingStatus(
                                GetTrainingStatusRequest.newBuilder()
                                        .setJobId(jobId)
                                        .build()
                        );

                TrainingStatus status = statusResponse.getStatus();

                System.out.println("Current status: " + status);
                System.out.println(
                        "Received results: " + statusResponse.getResultsCount()
                );

                if (status == TrainingStatus.TRAINING_STATUS_COMPLETED) {

                    System.out.println("\n===== TRAINING COMPLETED =====");

                    for (var result : statusResponse.getResultsList()) {
                        System.out.println(
                                "Participant " + result.getParticipantId()
                                        + " -> Local weight: "
                                        + result.getLocalWeight()
                        );
                    }

                    if (statusResponse.getHasGlobalModel()) {
                        System.out.println(
                                "Global model: " + statusResponse.getGlobalModel()
                        );
                    }

                    break;
                }

                if (status == TrainingStatus.TRAINING_STATUS_FAILED) {
                    System.out.println(
                            "Training failed: " + statusResponse.getMessage()
                    );
                    break;
                }

                Thread.sleep(1000);
            }

            if (System.currentTimeMillis() - startTime >= timeout) {
                System.out.println("Training monitoring timed out.");
            }

        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            System.err.println("Monitoring interrupted.");

        } catch (io.grpc.StatusRuntimeException e) {
            System.err.println(
                    "gRPC communication error: " + e.getStatus()
            );

        } finally {
            channel.shutdown();

            try {
                if (!channel.awaitTermination(5, TimeUnit.SECONDS)) {
                    channel.shutdownNow();
                }
            } catch (InterruptedException e) {
                channel.shutdownNow();
                Thread.currentThread().interrupt();
            }
        }
    }
}
