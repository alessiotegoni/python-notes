from enum import Enum


class TEST_ENUM(Enum):
    ROCK = 1
    PAPER = 2
    SCISSORS = 3


print(TEST_ENUM(2))  # TEST_ENUM.PAPER
print(TEST_ENUM["PAPER"])  # TEST_ENUM.PAPER
print(TEST_ENUM.PAPER)  # TEST_ENUM.PAPER
print(TEST_ENUM.PAPER.name)  # PAPER
print(TEST_ENUM.PAPER.value)  # 2


# --- da es_06 ---
# DUE MODI DI COSTRUIRE UN MEMBRO, E NON SONO INTERCAMBIABILI.

from enum import Enum


class ModelTier(Enum):
    FAST = "fast"
    BALANCED = "balanced"
    PREMIUM = "premium"


print(ModelTier("fast"))  # dal VALORE  -> ModelTier.FAST
print(ModelTier["FAST"])  # dal NOME    -> ModelTier.FAST

# Quando i dati arrivano da un json (`{"tier": "fast"}`) si costruisce dal
# valore. Un valore inesistente solleva ValueError, ed e' giusto che lo faccia:
# la config e' sbagliata e va corretta, non ignorata.
try:
    ModelTier("NON_ESISTE")
except ValueError as errore:
    print("  ", errore)

# I membri sono singleton, quindi `==` fra membri funziona per identita' ed e'
# il confronto giusto.


# --- da es_07 ---
# Literal NON VALIDA NIENTE A RUNTIME. E' il punto piu' importante.

from dataclasses import dataclass, field
from typing import Literal, get_args

Role = Literal["system", "user", "assistant"]

# `get_args` estrae a runtime i valori di un Literal: una sola fonte di verita',
# invece di riscrivere la stessa lista in una tupla a parte (che poi diverge).
VALID_ROLES: tuple[Role, ...] = get_args(Role)
print("ruoli:", VALID_ROLES)


@dataclass
class Message:
    role: Role
    content: str
    tokens: int = 0
    # `default_factory` chiama list() PER OGNI ISTANZA. Scrivendo `= []` la
    # lista verrebbe creata UNA VOLTA SOLA, alla definizione della classe, e
    # condivisa da tutti i messaggi: e' la trappola piu' famosa di python.
    tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        # Serve perche' `role: Role` NON impedisce niente: posso costruire
        # Message(role="pirata") e python non batte ciglio. Le annotazioni sono
        # documentazione verificata da un tool esterno (mypy, pyright), non un
        # contratto imposto dall'interprete.
        if self.role not in VALID_ROLES:
            raise ValueError(f"invalid role: {self.role}")


try:
    Message(role="pirata", content="arrr")
except ValueError as errore:
    print("  ", errore)

primo, secondo = Message("user", "a"), Message("user", "b")
primo.tags.append("urgente")
print("tags separate:", primo.tags, secondo.tags)

# E' il buco che PYDANTIC riempie in FastAPI: li' il tipo dichiarato E' la
# validazione a runtime, e __post_init__ scritto a mano sparisce.
# Per chi viene da TS e' lo STESSO modello mentale: i tipi TS spariscono alla
# compilazione e non validano un payload di rete, per quello serve Zod.
# Literal sta a Pydantic come il tipo TS sta a Zod.


# --- da es_07 ---
# frozen=True: immutabile E hashabile, ed e' lo stesso contratto di __hash__.


@dataclass(frozen=True)
class ModelConfig:
    name: str
    temperature: float = 0.7


config = ModelConfig("gpt-4o")
print({config})  # frozen -> hashabile, entra in un set
try:
    config.temperature = 0.2
except Exception as errore:
    print("  ", type(errore).__name__)

# Per una variante si costruisce, non si muta:
from dataclasses import replace

print(replace(config, temperature=0.2))

# Una @dataclass normale (mutabile) genera __eq__ e mette __hash__ a None:
# stesso contratto hash/uguaglianza delle classi scritte a mano — un oggetto
# che puo' cambiare non puo' avere un hash stabile, quindi non puo' stare in un
# set senza romperlo.
#
# Il criterio per sceglierlo: frozen per i VALORI (una config che nessuno deve
# poter cambiare sotto i piedi di chi la usa), mutabile per le ENTITA' con
# uno stato che evolve.
