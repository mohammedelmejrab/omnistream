from types import SimpleNamespace

from omnistream.config import Settings
from omnistream.llm import LLMError
from omnistream.retrieval.own_algorithm.fact_filter import LLMFactFilter
from omnistream.retrieval.runtime import _fact_filter


class ReplyLLM:
    def __init__(self, reply):
        self.reply = reply
        self.messages = None

    def chat_json(self, messages, **kwargs):
        self.messages = messages
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


FACTS = [f"fact {i}" for i in range(12)]


def test_keeps_valid_one_based_numbers_in_order_and_caps():
    llm = ReplyLLM({"keep": [3, "1", 3, 99, 0, True, 2, 5, 6]})
    kept = LLMFactFilter(llm)("q?", FACTS)
    assert kept == [2, 0, 1, 4]
    # Only the pool is shown to the model.
    assert "11. fact 10" not in llm.messages[1]["content"]
    assert "10. fact 9" in llm.messages[1]["content"]


def test_failure_and_bad_reply_keep_nothing():
    failing = LLMFactFilter(ReplyLLM(LLMError("boom")))
    assert failing("q?", FACTS) == [] and failing.failures == 1
    assert LLMFactFilter(ReplyLLM(["not", "a", "dict"]))("q?", FACTS) == []
    assert LLMFactFilter(ReplyLLM({"keep": []}))("q?", FACTS) == []
    assert LLMFactFilter(ReplyLLM({"keep": [1]}))("q?", []) == []


def test_runtime_builds_filter_only_when_enabled_with_fact_seeds():
    llm = SimpleNamespace()
    assert _fact_filter(Settings(), llm) is None
    assert _fact_filter(Settings(own_fact_filter="llm"), llm) is None
    built = _fact_filter(Settings(own_fact_filter="llm", own_fact_seeds=3), llm)
    assert isinstance(built, LLMFactFilter) and built.llm is llm
