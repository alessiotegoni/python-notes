"""Registro dei modelli LLM e dei provider."""

from enum import Enum
from functools import reduce


class ModelTier(Enum):
    FAST = "fast"
    BALANCED = "balanced"
    PREMIUM = "premium"


class Model:
    """Un singolo modello LLM.

    Attributi: name (str), tier (ModelTier), price_per_1k (float).

    - __repr__ restituisce "Model(name='gpt-4o', tier=premium)"
      (il tier è mostrato tramite il suo .value)
    - Due modelli sono uguali quando hanno lo stesso name (tier e prezzo
      non contano). Il confronto con un non-Model restituisce NotImplemented.
    """

    def __init__(self, name: str, tier: ModelTier, price_per_1k: float):
        self.name = name
        self.tier = tier
        self.price_per_1k = price_per_1k

    # Dunder Methods (dunder = double underscore)

    def __repr__(self) -> str:
        return f"Model(name='{self.name}', tier={self.tier.value})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Model):
            return NotImplemented

        return self.name == other.name


class Provider:
    """Un provider che contiene una collezione di modelli.

    - len(provider) -> numero di modelli registrati
    - "name" in provider -> True se è registrato un modello con quel nome
    - register(model) solleva ValueError("model already registered: <name>")
      sui duplicati (stesso name)
    - models_by_tier(tier) -> lista dei modelli con quel tier
    - cheapest è una @property che restituisce il Model con il price_per_1k
      più basso (None se il provider è vuoto)
    - from_dict è un @classmethod che costruisce un Provider da:
      {"name": "openai", "models": [{"name": ..., "tier": "fast",
                                     "price_per_1k": ...}, ...]}
      (la stringa "tier" diventa un ModelTier tramite il suo value)
    """

    def __init__(self, name: str):
        self.name = name
        self._models: list[Model] = []

    def register(self, model: Model) -> None:
        if model in self._models:
            raise ValueError(f"model already registered: {model.name}")

        self._models.append(model)

    # Dunder Methods (dunder = double underscore)

    def __len__(self) -> int:
        return len(self._models)

    def __contains__(self, model_name: str) -> bool:
        return bool([model.name for model in self._models if model.name == model_name])

    #############

    def models_by_tier(self, tier: ModelTier) -> list[Model]:
        return [model for model in self._models if model.tier == tier]

    # getter
    @property
    def cheapest(self) -> Model | None:
        if not self._models:
            return None

        def get_cheapest_model(current_model: Model, model: Model):
            if current_model.price_per_1k < model.price_per_1k:
                return current_model
            else:
                return model

        return reduce(get_cheapest_model, self._models)

    # setter
    @cheapest.setter
    def edit_cheapest(self, cheapest_model: Model):
        pass

    # metodo statico (static TS)
    @classmethod
    def from_dict(cls, data: dict):
        # cls = class
        models_provider = Provider(data["name"])

        for dict_model in data["models"]:
            try:
                model = Model(
                    name=dict_model["name"],
                    tier=ModelTier(dict_model["tier"]),
                    price_per_1k=dict_model["price_per_1k"],
                )
                models_provider.register(model)
            except ValueError:
                continue

        return models_provider

    def describe(self) -> str:
        provider_models_count = len(self)
        return f"{self.name}: {provider_models_count} models"

class RateLimitedProvider(Provider):
    def __init__(self, name: str, max_rpm: int):
        super().__init__(name)
        self.max_rpm = max_rpm

    def describe(self) -> str:
        parent_description = super().describe()
        return f"{parent_description} (max {self.max_rpm} rpm)"

from dataclasses import asdict, dataclass, field
from typing import Literal, TypedDict

Role = Literal["system", "user", "assistant"]

VALID_ROLES = ("system", "user", "assistant")


class RawMessage(TypedDict):
    role: Role
    content: str
    tokens: int

# Con dataclass e questa sintassi
# i dunder methods come __init__, __str__, __eq__
# ecc. vengono generati automaticamente

@dataclass
class Message:
    role: Role
    content: str
    tokens: int = 0
    tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        if not VALID_ROLES.count(self.role):
            raise ValueError(f"invalid role: {self.role}")

        if self.tokens < 0:
            raise ValueError("tokens must be >= 0")


@dataclass(frozen=True)
class ModelConfig:
    name: str
    temperature: float = 0.7


def to_message(raw: RawMessage) -> Message:
    """Costruisce un Message validato a partire da un dict grezzo."""

    return Message(**raw)


def to_messages(raw_messages: list[RawMessage]) -> list[Message]:
    """Converte un'intera lista di dict grezzi in Message."""
    return [Message(**raw_message) for raw_message in raw_messages]


def filter_by_role(messages: list[Message], role: Role) -> list[Message]:
    """Restituisce solo i messaggi con il role dato."""
    return [message for message in messages if message.role == role]


def conversation_tokens(messages: list[Message]) -> int:
    """Restituisce il totale dei token della conversazione."""
    return sum(message.tokens for message in messages)


def to_payload(messages: list[Message]) -> list[dict]:
    """Converte i Message di nuovo in dict semplici (pronti per json.dumps).

    Usa dataclasses.asdict — non costruire i dict a mano.
    """
    return [asdict(message) for message in messages]


# --- da es_06 ---
# SE DEFINISCO __eq__, PYTHON AZZERA __hash__ E L'OGGETTO NON ENTRA PIU' IN UN SET.

class Model:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    # Due modelli sono uguali se hanno lo stesso nome: sto cambiando la
    # definizione di uguaglianza rispetto a quella di default (l'identita').
    def __eq__(self, other):
        if not isinstance(other, Model):
            return NotImplemented
        return self.name == other.name

    # SENZA questo, `{Model("a", 1)}` solleva:
    #   TypeError: unhashable type: 'Model'
    # Perche' definire __eq__ imposta automaticamente __hash__ = None.
    def __hash__(self):
        return hash(self.name)

# Il motivo e' coerente: hash e uguaglianza sono UN CONTRATTO UNICO. Se due
# oggetti sono uguali devono avere lo stesso hash, altrimenti un set
# conterrebbe due elementi "uguali" senza accorgersene (finirebbero in bucket
# diversi). Avendo cambiato l'uguaglianza, l'hash ereditato da object — basato
# sull'indirizzo in memoria — non e' piu' coerente: due Model("a") distinti
# sarebbero uguali ma con hash diversi. Python preferisce rompere subito e
# rumorosamente piuttosto che lasciarmi un set che si comporta male.
#
# La regola pratica: se definisco __eq__, definisco anche __hash__ SULLO STESSO
# CRITERIO. E se l'oggetto e' mutabile e non deve stare nei set, si scrive
# esplicitamente __hash__ = None.
#
# Con le dataclass e' automatico: @dataclass(frozen=True) genera entrambi
# (immutabile -> hashabile), @dataclass normale genera __eq__ e mette
# __hash__ a None. Stesso contratto, gestito dal decoratore.


# --- da es_06 ---
# NotImplemented (non False!) quando il confronto e' con un tipo che non conosco.
#
# `NotImplemented` dice a python "non so rispondere", e python allora prova
# l'operazione RIFLESSA, cioe' chiede all'altro operando: "a".__eq__(model).
# Solo se anche quello si arrende, il risultato finale e' False.
# Restituendo False direttamente impedirei all'altro tipo di dire la sua.


# --- da es_06 ---
# @property: IL SETTER DEVE AVERE LO STESSO NOME DEL GETTER.

class Provider:
    def __init__(self, models):
        self._models = models

    @property
    def cheapest(self):
        return min(self._models, key=lambda m: m.price, default=None)

    # @cheapest.setter restituisce una property NUOVA e completa (getter +
    # setter), che viene registrata sotto IL NOME DELLA FUNZIONE che decoro.
    # Chiamando la funzione `edit_cheapest` avevo creato un attributo
    # Provider.edit_cheapest, mentre Provider.cheapest restava la property di
    # prima, quella senza setter. Risultato:
    #   AttributeError: property 'cheapest' has no setter
    @cheapest.setter
    def cheapest(self, model):   # <- stesso nome, obbligatorio
        raise AttributeError("cheapest e' calcolato dai modelli registrati")

# Sembra una ripetizione inutile ed e' invece il meccanismo: la property e' UN
# oggetto solo, e i due decoratori ne costruiscono i pezzi sotto lo stesso nome.
#
# Nota di design: `cheapest` e' un valore DERIVATO (il minimo dei prezzi), e
# assegnarlo non vorrebbe dire niente — cosa dovrebbe succedere agli altri
# modelli? Una property calcolata read-only e' il design giusto, e un setter
# che fa `pass` sarebbe peggio di nessun setter: fingerebbe di accettare
# l'assegnazione e la butterebbe via in silenzio.
#
# E il motivo per cui una property batte un metodo get_cheapest(): dichiara che
# e' un ATTRIBUTO concettuale dell'oggetto, solo che si calcola invece di
# essere memorizzato.


# --- da es_06 ---
# In un @classmethod si usa `cls`, non il nome della classe scritto a mano.
#
#   @classmethod
#   def from_dict(cls, data):
#       provider = cls(data["name"])     # <- cosi'
#       # provider = Provider(data["name"])   # <- non cosi'
#
# E' l'unica ragione per cui `cls` esiste: con il nome hardcodato,
# SottoClasse.from_dict(...) restituirebbe un'istanza della classe base,
# e la sottoclasse perderebbe il proprio tipo.
