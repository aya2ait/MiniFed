
class LocalTrainer:

    @staticmethod
    def train(local_data, config):
        """
        Simulates local training on participant data.
        Only the computed result is returned.
        """

        if not local_data:
            raise ValueError("Local dataset cannot be empty")

        local_weight = sum(local_data) / len(local_data)

        print(f"[Participant] Local training completed")
        print(f"[Participant] Number of samples: {len(local_data)}")
        print(f"[Participant] Local weight: {local_weight}")

        return local_weight
