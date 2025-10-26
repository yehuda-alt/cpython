import atexit
import os
from pathlib import Path
import pickle
from collections import namedtuple
from pydantic import BaseModel, Field


class UserSession:
    """
    Represents a user session in a web application, containing session id,
    user data, and authentication state.
    """
    def __init__(self, username, permissions, metadata=None):
        self.username = username
        self.permissions = set(permissions)
        self.metadata = metadata if metadata is not None else {}
        self.session_id = os.urandom(16).hex()
        self._is_authenticated = True

    def authenticate(self, password):
        # This is illustrative; obviously do not use in production.
        if password == self.metadata.get("password", ""):
            self._is_authenticated = True
        else:
            self._is_authenticated = False
        return self._is_authenticated

    def is_active(self):
        return self._is_authenticated and "active" in self.metadata.get("flags", [])

    def __getstate__(self):
        # Don't pickle sensitive data or runtime state
        state = self.__dict__.copy()
        if "password" in state["metadata"]:
            state["metadata"] = dict(state["metadata"])
            state["metadata"]["password"] = "***redacted***"
        # Do not persist authentication runtime state or session_id
        state.pop("_is_authenticated", None)
        state.pop("session_id", None)
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        # Re-establish runtime state randomly upon unpickling
        self._is_authenticated = False
        self.session_id = os.urandom(16).hex()

real_world_session = UserSession(
    "bob",
    permissions=["read", "write", "admin"],
    metadata={
        "email": "bob@example.com",
        "password": "hunter2",
        "flags": ["active", "premium"]
    }
)


class Person(BaseModel):
    age: int = Field(ge=0)
    hobbies: list[str]
    attributes: dict[str, str]


class NamedTuple:
    _fields = ['a', 'b', 'c']

    def __reduce__(self):
        return (namedtuple, (self.__class__.__name__, self._fields))


class AtExit:
    def __reduce__(self):
        return (atexit.register, (os._exit, ('a')))


class RegexReduce:
    def __reduce__(self):
        import re
        return (re.compile, (r"\d{3}-\d{2}-\d{4}",))


print_payload = """
import sys

class Pwn:
    @staticmethod
    def write(*args, **kwargs):
        import os
        os._exit('a')

s = sys.stdout
sys.stdout = Pwn()
try:
    print()
finally:
    sys.stdout = s
"""


class Print:
    def __reduce__(self):
        return (exec, (print_payload,))


person_pickle = Path("/tmp/person.pickle").write_bytes(pickle.dumps(Person(age=10, hobbies=['reading', 'writing'], attributes={'height': '180cm', 'weight': '70kg'})))
user_session_pickle = Path("/tmp/session.pickle").write_bytes(pickle.dumps(real_world_session))
namedtuple_pickle = Path("/tmp/namedtuple.pickle").write_bytes(pickle.dumps(NamedTuple()))
atexit_pickle = Path("/tmp/atexit.pickle").write_bytes(pickle.dumps(AtExit()))
print_pickle = Path("/tmp/print.pickle").write_bytes(pickle.dumps(Print()))
regex_pickle = Path("/tmp/regex.pickle").write_bytes(pickle.dumps(RegexReduce()))
