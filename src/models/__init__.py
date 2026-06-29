"""Data models for FX Shield."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    CRITICAL = "Critical"


class VerificationStatus(str, Enum):
    VALID = "Valid"
    PARTIAL = "Partial Match"
    INVALID = "Invalid"


class AlertSeverity(str, Enum):
    CRITICAL = "Critical"
    MEDIUM = "Medium"
    LOW = "Low"


@dataclass
class KPIBundle:
    total_exposure: float = 0.0
    hedged_exposure: float = 0.0
    unhedged_exposure: float = 0.0
    hedge_ratio: float = 0.0
    mtm_gain_loss: float = 0.0
    policy_breaches: int = 0


@dataclass
class RiskAlert:
    rule: str
    severity: AlertSeverity
    message: str
    entity: str = ""
    currency: str = ""
    amount: float = 0.0


@dataclass
class VerificationResult:
    contract: str
    underlying: str
    status: VerificationStatus
    variance: float
    comments: str


@dataclass
class MTMResult:
    currency: str
    mark_to_market: float
    effectiveness_ratio: float
    accounting_adjustment: float
    traffic_light: str = "Green"
