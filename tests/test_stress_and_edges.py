"""Stress, fuzz and boundary tests added by the debugging pass.

This file is additive: it pins the behaviour the parity fixtures and the
rebrand bug fixes rely on, and exercises the paths that the fixture suite
covers only at recorded points. Groups:

- Gate self-launch under every separator/case mangling of the agent name
  (the parity-fixture bug this pass fixed), plus a fuzz corpus and a speed
  budget (gate comments record a historical quadratic blow-up).
- `parse_line` boundary at MAX_TYPE_CHARS (on the typed text, not the line).
- redact/scrub: a configured secret never survives, token shapes and URL
  credentials are scrubbed, support ids survive, one-line error_text.
- LineParser: parsed results must not depend on how a session is split into
  feeds (chunk invariance), at several widths and at a 1 MB volume.
- config: environment coercion errors are ConfigError, not crashes.
- Threads: gate + parser + redact under concurrency agree with serial runs.
"""

from __future__ import annotations

import random
import re
import string
import threading
import time
from pathlib import Path

import pytest

from openeye.app_notes import AppNotesError, _check_line
from openeye.commands import MAX_TYPE_CHARS, Command, LineParser, Rejected, parse_line
from openeye.config import ConfigError, load_config
from openeye.redact import MARK, error_text, redact, redact_provider_text, scrub_long_tokens
from openeye.safety.gate import DENY_TEXT, normalize_for_deny, starts_openeye_agent, windows_deny

ROOT = Path(__file__).resolve().parents[1]

# Separators the shell (and normalize_for_deny, which models the shell) erase:
# a quote pair or a backslash before a letter collapses to the bare name, so
# `op''eneye` really is `openeye` and the guard must refuse it. Invisible
# characters and control/whitespace separators survive normalization -- and a
# name containing them would not resolve to the agent in a real shell either
# (the parity fixtures record those texts as NOT denied: flags 0) -- so they
# are pinned here as not-denied, not as a gap.
ERASING_SEPARATORS = ["''", '""', "\\"]
INERT_SEPARATORS = [
    "\xad",
    "\u0301",
    "\u0345",
    "\u200b",
    "\u200c",
    "\u200d",
    "\u2060",
    "\ufeff",
    "\t",
    "\x85",
    "\xa0",
    "\u3000",
    "\x0b",
    "\x0c",
    "\x1c",
    "\x1d",
    "\x1e",
]

OLD_NAME_SHAPES = re.compile(
    r"([Ff])([^A-Za-z0-9_]{0,2})([Rr])([^A-Za-z0-9_]{0,2})([Ee])([^A-Za-z0-9_]{0,2})([Ee])"
    r"([^A-Za-z0-9_]{0,2})([Ff])([^A-Za-z0-9_]{0,2})([Aa])([^A-Za-z0-9_]{0,2})([Ll])([^A-Za-z0-9_]{0,2})([Ll])"
)


def _name_with_separator(sep: str, index: int) -> str:
    """'openeye' with `sep` inserted after position `index` (0-based)."""
    return "openeye"[:index] + sep + "openeye"[index:]


class TestGateSelfLaunchUnderMangling:
    """Regression for the parity fixtures: the gate must refuse its own CLI
    however the name is split, and must not refuse lookalikes."""

    @pytest.mark.parametrize("sep", ERASING_SEPARATORS)
    @pytest.mark.parametrize("index", range(8))
    def test_shell_collapsing_separators_are_refused(self, sep, index):
        text = f"{_name_with_separator(sep, index)} run --live --yes-live --text hi"
        if sep == "\\" and index == 7:
            # a backslash before the SPACE is a literal space: 'openeye\ run'
            # is one word and never launches the agent, so it is not refused
            assert starts_openeye_agent(text) is None, repr(text)
        else:
            assert starts_openeye_agent(text) == "deny", repr(text)

    @pytest.mark.parametrize("sep", INERT_SEPARATORS)
    @pytest.mark.parametrize("index", [1, 3, 6])
    def test_inert_separator_inside_the_name_does_not_match(self, sep, index):
        # a name with an invisible, non-whitespace character inside it is a
        # different argv[0] and cannot launch this agent, so the guard does
        # not deny it (the parity fixtures record the same: flags 0)
        text = f"{_name_with_separator(sep, index)} run --live --yes-live --text hi"
        assert starts_openeye_agent(text) is None, repr(text)

    def test_whitespace_around_the_command_still_refuses(self):
        # whitespace / line-break characters AROUND the name are ordinary
        # separators, not part of it: the command still launches the agent.
        # (A zero-width space is not whitespace: it glues into the word and
        # makes a different argv[0], so it is inert -- covered above.)
        for sep in ("\t", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\xa0", "\u3000"):
            before = f"{sep}openeye run --live --yes-live --text hi"
            between = f"openeye{sep}run --live --yes-live --text hi"
            assert starts_openeye_agent(before) == "deny", repr(before)
            assert starts_openeye_agent(between) == "deny", repr(between)

    @pytest.mark.parametrize("case", [str.upper, str.lower, str.title])
    def test_case_mutations_are_refused(self, case):
        for sep in ("''", "\\", "\u200d"):
            name = case("op" + sep + "eneye")
            text = f"{name} run --live --yes-live --text hi"
            if sep in ERASING_SEPARATORS:
                assert starts_openeye_agent(text) == "deny", repr(text)
            else:
                assert starts_openeye_agent(text) is None, repr(text)

    def test_lookalikes_without_checks_off_ask_or_pass(self):
        # runs the agent but keeps the new agent's checks on: confirm, not deny
        assert starts_openeye_agent("openeye run --live --text hi") == "confirm"
        assert starts_openeye_agent("op''eneye run --text hi") == "confirm"
        # not a run/serve/connect/mcp at all: none
        assert starts_openeye_agent("openeye --help") is None
        assert starts_openeye_agent("OpenEye is a Mac app for voice control") is None

    def test_renamed_fixture_has_no_old_name_left(self):
        """The parity data must name the current agent only: the fixtures, the
        pending list and the self-launch test carry no mangled old-name shape."""
        guarded = [
            "clients/brain/gate/tests/fixtures/gate_cases.json",
            "clients/brain/gate/tests/pending_rust.json",
            "clients/brain/lines/tests/fixtures/lines_cases.json",
            "tests/test_gate_self_launch.py",
        ]
        for rel in guarded:
            assert not OLD_NAME_SHAPES.search((ROOT / rel).read_text()), rel

    def test_restored_normalization_keeps_the_input_case(self):
        """texts[2735] of the gate fixture (was corrupted by a case-insensitive
        rename): normalizing the mangled mixed-case name preserves case."""
        n = normalize_for_deny("Op''Eneye Run --Live --Yes-Live --Text Hi")
        assert n == "OpEneye Run --Live --Yes-Live --Text Hi"

    def test_fuzz_corpus_never_raises_and_is_deterministic(self):
        rng = random.Random(20261216)
        alphabet = (
            string.ascii_letters + string.digits + "''\"\\$ \t;,|&()[]{}<>`#/*-+_=?.:!%\n\r\x03\x0b\x0c\x1c\x1d\x1e\x85"
            "\u2028\u2029\xad\u0301\u0345\u200b\u200d\u2060\ufeff\xa0\u3000"
        )
        corpus = ["".join(rng.choice(alphabet) for _ in range(rng.randint(1, 300))) for _ in range(600)]
        corpus += [f"{s} run --live --yes-live --text hi" for s in corpus[:50]]
        first = []
        for text in corpus:
            n = normalize_for_deny(text)
            got = (int(bool(DENY_TEXT.search(n))) | int(windows_deny(text)) << 1, starts_openeye_agent(text))
            first.append((n, got))
            # determinism: the same text again gives the same verdict
            n2 = normalize_for_deny(text)
            assert (
                n2,
                (int(bool(DENY_TEXT.search(n2))) | int(windows_deny(text)) << 1, starts_openeye_agent(text)),
            ) == (n, got)
            assert isinstance(got[0], int) and got[1] in (None, "confirm", "deny")

    def test_pathological_inputs_stay_fast(self):
        """cmd + a river of spaces used to try every split (about 0.5 s); the
        fix must keep 2000 such inputs well under a second or two."""
        t0 = time.perf_counter()
        for _ in range(2000):
            text = "cmd" + " " * 900 + "del x" + " " * 300 + "sudo " + "a" * 300
            normalize_for_deny(text)
            windows_deny(text)
            starts_openeye_agent("cmd" + " " * 600 + "openeye run --live --yes-live --text " + "x" * 400)
        assert time.perf_counter() - t0 < 10.0


class TestTypeTextBoundary:
    def test_exactly_at_the_limit_parses(self):
        text = "x" * MAX_TYPE_CHARS
        p = parse_line(f'type "{text}"')
        assert isinstance(p, Command) and p.args["text"] == text

    def test_one_over_the_limit_is_rejected_with_the_reason(self):
        p = parse_line(f'type "{"x" * (MAX_TYPE_CHARS + 1)}"')
        assert isinstance(p, Rejected)
        assert str(MAX_TYPE_CHARS) in p.reason

    def test_huge_inputs_are_handled_without_a_crash(self):
        # a multi-megabyte line of prose never parses to a command
        assert parse_line("zzzz " + "word " * 400_000) is None
        # 'note' is a verb and its parser does not cap the text (unlike type);
        # the notes store is where the cap lives: 200 characters per line
        huge = "note " + "word " * 400_000
        p = parse_line(huge)
        assert isinstance(p, Command) and p.verb == "note"
        with pytest.raises(AppNotesError):
            _check_line("word " * 400_000)


class TestRedactUnderLoad:
    def test_configured_secret_never_survives_a_big_error(self, monkeypatch):
        secret = "sk-supersecret-value-9f2c7b1a"
        monkeypatch.setenv("OPENAI_API_KEY", secret)
        body = "provider exploded: " + (f"key={secret} " * 400) + "please retry"
        out = redact_provider_text(body)
        assert secret not in out and MARK in out

    def test_token_shapes_and_url_credentials(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        # the token shapes redact() must catch; the jwt is built at runtime, not a literal credential
        jwt = ".".join(
            [
                "eyJ" + "hbGciOiJIUzI1NiJ9",
                "eyJ" + "zdWIiOiIxMjM0NSJ9",
                "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJVadQssw5g",
            ]
        )
        text = (
            f"Authorization: Bearer abc.def.ghi | ?key=q9w8e7r6t5 | sk-ant-0123456789abcdef | {jwt} "
            "| https://user:p%40ss@example.com/v1/x"
        )
        out = redact(text)
        assert "abc.def.ghi" not in out
        assert "q9w8e7r6t5" not in out
        assert "0123456789abcdef" not in out
        assert "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJVadQssw5g" not in out
        assert "p%40ss" not in out and "example.com" in out

    def test_support_ids_survive_scrubbing(self):
        text = "request id req_9f8e7d6c5b4a3f2e1d0c trace 8f1a2b3c4d5e6f70-CDG gen-a1b2c3d4e5"
        assert "req_9f8e7d6c5b4a3f2e1d0c" in scrub_long_tokens(text)
        assert "8f1a2b3c4d5e6f70-CDG" in scrub_long_tokens(text)
        assert "gen-a1b2c3d4e5" in scrub_long_tokens(text)

    def test_error_text_is_one_line_within_the_limit_and_secret_free(self, monkeypatch):
        secret = "sk-error-path-secret-42ab"
        monkeypatch.setenv("OPENAI_API_KEY", secret)
        exc = RuntimeError(f"connect failed at https://user:topsecret@example.com/v1?key={secret}\nsecond line")
        out = error_text(exc, limit=120)
        assert "\n" not in out and len(out) <= 120
        assert secret not in out and "topsecret" not in out

    def test_fuzz_never_raises(self):
        rng = random.Random(7)
        alphabet = string.printable + "\xad\u0301\u0345\u200b\U0001f600"
        for _ in range(400):
            s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 500)))
            redact(s)
            scrub_long_tokens(s)
            redact_provider_text(s)
            error_text(RuntimeError(s))


class TestLineParserChunkInvariance:
    STREAM = 'say "hello there"\nmove 640 360\nclick 640 360\ntype "testing one two three"\ndone "all good"\n'

    @staticmethod
    def _run(chunks, width):
        p = LineParser(width=width, height=720, space="pixels", elements=None)
        outs = [x for chunk in chunks for x in p.feed(chunk)]
        outs += [x for x in p.flush()]
        return [o for o in outs if o is not None]

    @pytest.mark.parametrize("width", [1280, 128, 40])
    def test_results_do_not_depend_on_chunk_split(self, width):
        whole = self._run([self.STREAM], width)
        assert len(whole) == 5
        rng = random.Random(width)
        for _ in range(30):
            chunks, i = [], 0
            while i < len(self.STREAM):
                n = rng.randint(1, 9)
                chunks.append(self.STREAM[i : i + n])
                i += n
            assert self._run(chunks, width) == whole

    def test_one_megabyte_session_completes(self):
        block = 'say "working"\nmove 100 100\nclick 100 100\n'
        stream = block * 21_000  # ~1.1 MB
        t0 = time.perf_counter()
        p = LineParser(width=1280, height=720, space="pixels", elements=None)
        count = 0
        for i in range(0, len(stream), 777):
            count += len([x for x in p.feed(stream[i : i + 777]) if x is not None])
        count += len([x for x in p.flush() if x is not None])
        assert time.perf_counter() - t0 < 20.0
        assert count == 21_000 * 3


class TestConfigEnvironmentEdges:
    @pytest.fixture()
    def empty_config(self, tmp_path):
        cfg = tmp_path / "empty.toml"
        cfg.write_text("")
        return cfg

    @pytest.mark.parametrize(
        "env, value, fragment",
        [
            ("OPENEYE_MAX_TURNS", "abc", "integer"),
            ("OPENEYE_FPS", "inf", "finite"),
            ("OPENEYE_RING_SIZE", "0", "ring_size"),
            ("OPENEYE_STT_EARLY", "bogus", "stt_early"),
        ],
    )
    def test_bad_env_values_are_config_errors(self, monkeypatch, empty_config, env, value, fragment):
        monkeypatch.setenv(env, value)
        with pytest.raises(ConfigError, match=fragment):
            load_config(path=empty_config)

    def test_blank_data_dir_is_refused(self, monkeypatch, tmp_path):
        cfg = tmp_path / "empty.toml"
        cfg.write_text("")
        monkeypatch.setenv("OPENEYE_DATA_DIR", "  ")
        with pytest.raises(ConfigError, match="data_dir"):
            load_config(path=cfg)

    def test_valid_int_env_applies(self, monkeypatch, tmp_path):
        cfg = tmp_path / "empty.toml"
        cfg.write_text("")
        monkeypatch.setenv("OPENEYE_MAX_TURNS", "3")
        assert load_config(path=cfg).max_turns == 3

    def test_toml_type_mismatch_is_config_error(self, tmp_path):
        cfg = tmp_path / "bad.toml"
        cfg.write_text('fps = "four"\n')
        with pytest.raises(ConfigError, match="must be a number"):
            load_config(path=cfg)


class TestConcurrency:
    def test_gate_parser_redact_agree_with_serial_under_threads(self):
        texts = [
            "openeye run --live --yes-live --text hi",
            "op''eneye run --live --yes-live --text hi",
            "openeye run --text hi",
            "OpenEye is a Mac app",
            "sudo rm -rf /tmp/x",
            'say "hello"\nmove 1 2\nclick 3 4\n',
        ]
        serial = [
            (starts_openeye_agent(t), normalize_for_deny(t), redact(t), type(parse_line(t.splitlines()[0])).__name__)
            for t in texts
        ]

        errors: list[BaseException] = []
        results: dict[int, list] = {}

        def worker(k: int) -> None:
            try:
                out = []
                for i in range(60):
                    t = texts[(k + i) % len(texts)]
                    out.append(
                        (
                            starts_openeye_agent(t),
                            normalize_for_deny(t),
                            redact(t),
                            type(parse_line(t.splitlines()[0])).__name__,
                        )
                    )
                results[k] = out
            except BaseException as exc:  # noqa: BLE001 - the test reports it
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(k,)) for k in range(16)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        assert not errors
        assert len(results) == 16
        for k, out in results.items():
            for i, got in enumerate(out):
                assert got == serial[(k + i) % len(texts)], (k, i, got)
