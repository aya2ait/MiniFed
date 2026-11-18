
from distributed.participant.participant_service import ParticipantService


def main():
    participant = ParticipantService(
        participant_id="A",
        name="Participant A",
        local_data=[5, 10, 15]
    )

    participant.run()


if __name__ == "__main__":
    main()
