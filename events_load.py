from pathlib import Path
import pickle
import sys

from contextlib import contextmanager


person_pickle = Path("/tmp/person.pickle").read_bytes()
user_session_pickle = Path("/tmp/session.pickle").read_bytes()
namedtuple_pickle = Path("/tmp/namedtuple.pickle").read_bytes()
atexit_pickle = Path("/tmp/atexit.pickle").read_bytes()
print_pickle = Path("/tmp/print.pickle").read_bytes()
regex_pickle = Path("/tmp/regex.pickle").read_bytes()

events = []
active= False


def hook(event, args):
    if active:
        events.append((event, args))


sys.addaudithook(hook)


@contextmanager
def capture_events(name: str):
    print("-" * 50, f" {name} ", "-" * 50)
    global active
    events.clear()
    active = True
    try:
        yield
    except:
        pass
    finally:
        active = False

        for event, args in events:
            print(f"{event:<24}: {args!r}")


with capture_events("Person"):
    pickle.loads(person_pickle)

with capture_events("UserSession"):
    pickle.loads(user_session_pickle)

with capture_events(" namedtuple "):
    pickle.loads(namedtuple_pickle)

with capture_events(" atexit "):
    pickle.loads(atexit_pickle)

with capture_events(" print "):
    pickle.loads(print_pickle)

with capture_events(" regex "):
    pickle.loads(regex_pickle)
