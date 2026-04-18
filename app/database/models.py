from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, DateTime, Integer
from datetime import datetime
from typing import Optional


class Base(DeclarativeBase):
    pass


class StepData(Base):  # step data tablosu, yarın başka tablolar class olarak eklenecek.
    __tablename__ = "step_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_name: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )  # Hızlı arama için index ekledik

    volume: Mapped[float] = mapped_column(Float, nullable=False)
    surface_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    tolerance_status: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    prediction_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    def __repr__(self) -> str:
        return f"<StepData(id={self.id}, file='{self.file_name}', vol={self.volume})>"
