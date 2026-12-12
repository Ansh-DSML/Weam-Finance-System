"""
FILE: services/common/tests/test_common_db.py
DOES: Tests the shared SQLAlchemy engine factory under concurrency.
HOLDS: Regression for the load-test crash (one shared SQLite connection used by many threads), pool settings, in-memory databases.
"""
import threading

from sqlalchemy import Integer, String, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from weam_common.db import make_engine


class Base(DeclarativeBase):
    pass


class Row(Base):
    __tablename__ = "rows"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(20))


def test_file_sqlite_survives_concurrent_writers(tmp_path):
    engine = make_engine(f"sqlite:///{(tmp_path / 'c.db').as_posix()}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(engine, expire_on_commit=False)  # noqa: N806
    errors: list[Exception] = []

    def worker(n: int):
        try:
            for i in range(150):
                with Session() as s:
                    s.add(Row(name=f"{n}-{i}"))
                    s.commit()
        except Exception as exc:     # pragma: no cover - only on regression
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert not errors, errors[:1]
    with Session() as s:
        assert s.execute(text("select count(*) from rows")).scalar() == 8 * 150


def test_file_sqlite_uses_wal_and_busy_timeout(tmp_path):
    engine = make_engine(f"sqlite:///{(tmp_path / 'w.db').as_posix()}")
    with engine.connect() as c:
        assert c.execute(text("pragma journal_mode")).scalar() == "wal"
        assert c.execute(text("pragma busy_timeout")).scalar() >= 5000


def test_in_memory_sqlite_shares_one_database_across_sessions():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    Session = sessionmaker(engine)  # noqa: N806
    with Session() as s:
        s.add(Row(name="x"))
        s.commit()
    with Session() as s:
        assert s.query(Row).count() == 1


def test_postgres_engine_is_bounded_and_health_checked():
    engine = make_engine("postgresql+psycopg://u:p@localhost:5432/x")      # lazy: no connection is opened
    pool = engine.pool
    assert pool.size() == 10 and pool._max_overflow == 10 and pool._timeout == 5
    assert engine.pool._pre_ping is True and pool._recycle == 1800
