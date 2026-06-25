from enum import Enum

class RuleBasedScores(Enum):
    expired = 40
    expiring_soon = 20
    ssh_exposed = 20