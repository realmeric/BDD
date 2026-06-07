from dataclasses import dataclass


@dataclass
class Subscription:
    user_id: int
    feed_type: str

    def __str__(self) -> str:
        return f"Subscription(user_id={self.user_id}, feed_type='{self.feed_type}')"
