import pytest

from opusmith import Note, Patch, Score, Section, Track


@pytest.fixture
def score():
    return Score(title="測試音樂", bpm=120, length_beats=8, tail_seconds=1,
                 sections=[Section(name="A", start=0, end=4), Section(name="B", start=4, end=8)],
                 tracks=[Track(id="lead", name="旋律", patch=Patch(engine="fm", release=.1),
                               notes=[Note(pitch=69, start=0, duration=1, velocity=95),
                                      Note(pitch=72, start=4, duration=1, velocity=80)]),
                         Track(id="bass", name="低音", patch=Patch(engine="additive", release=.1),
                               notes=[Note(pitch=45, start=0, duration=2),
                                      Note(pitch=45, start=4, duration=2)])])
