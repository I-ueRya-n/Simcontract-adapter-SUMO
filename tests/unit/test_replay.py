from simcontract_adapter_sumo.replay import (
    REPLAY_LEVEL_DECISION_REPLAY,
    REPLAY_LEVEL_FULL_CONTINUATION,
    REPLAY_LEVEL_RERUN_ONLY,
    REPLAY_LEVEL_SNAPSHOT_RESTORE,
    replay_support_declaration,
)


def test_replay_declaration_is_rerun_only_and_rejects_snapshot_claims():
    declaration = replay_support_declaration(validated=True)

    assert declaration["declared_level"] == REPLAY_LEVEL_RERUN_ONLY
    assert declaration["validated"] is True
    assert REPLAY_LEVEL_DECISION_REPLAY in declaration["unsupported_levels"]
    assert REPLAY_LEVEL_SNAPSHOT_RESTORE in declaration["unsupported_levels"]
    assert REPLAY_LEVEL_FULL_CONTINUATION in declaration["unsupported_levels"]
    assert any("byte-for-byte" in item for item in declaration["limitations"])
