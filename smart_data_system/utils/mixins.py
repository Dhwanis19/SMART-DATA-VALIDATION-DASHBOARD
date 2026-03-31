import datetime

class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""

    def set_timestamps(self):
        self.created_at = datetime.datetime.now().isoformat()
        self.updated_at = self.created_at

    def update_timestamp(self):
        self.updated_at = datetime.datetime.now().isoformat()


class RepresentationMixin:
    """Mixin that adds a standard __repr__ and to_dict method."""

    def __repr__(self):
        attrs = ", ".join(f"{k}={v}" for k, v in self.__dict__.items())
        return f"{self.__class__.__name__}({attrs})"

    def to_dict(self):
        return {k: str(v) for k, v in self.__dict__.items()}
