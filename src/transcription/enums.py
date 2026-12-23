from enum import Enum


def get_enum_values(enum_class):
    """Returns a list of values for the given Enum class."""
    return [member.value for member in enum_class]


class TranscriptionStatus(Enum):
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"


class DeviceType(Enum):
    CPU = "cpu"
    GPU = "cuda"


class ModelSize(Enum):
    TINY = "tiny"
    BASE = "base"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large-v3"
    TURBO = "large-v3-turbo"
