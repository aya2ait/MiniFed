
from distributed.participant.participant_service import ParticipantService


def main():
    participant = ParticipantService(
        participant_id="B",
        name="Participant B",
        local_data=[10, 20, 30]
    )

    participant.run()


if __name__ == "__main__":
    main()
