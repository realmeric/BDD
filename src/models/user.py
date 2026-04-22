from dataclasses import dataclass, field
from typing import List, Optional
from .subscription import Subscription


@dataclass
class User:
    id: int
    username: str
    subscription_type: str
    _subscriptions: List[Subscription] = field(default_factory=list, repr=False)

    def add_subscription(self, subscription: Subscription) -> None:
        self._subscriptions.append(subscription)

    @property
    def subscriptions(self) -> List[Subscription]:
        return list(self._subscriptions)

    def __str__(self) -> str:
        return f"User(id={self.id}, username='{self.username}', type='{self.subscription_type}')"
