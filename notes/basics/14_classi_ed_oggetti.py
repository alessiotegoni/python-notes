# =============================================================================
# CLASSI O FUNZIONI? Promemoria per quando sono indeciso
# =============================================================================
#
# IN BREVE: in Python si parte da MODULI e FUNZIONI, e si scrive una classe
# solo quando c'è un motivo preciso (checklist sotto).
# Regola pratica: classi per i DATI, funzioni per le AZIONI.
#
# --- La differenza ---
#
# OOP (programmazione a oggetti): dati e comportamento stanno insieme in un
# oggetto. L'oggetto ha uno STATO (i suoi attributi) e i suoi metodi lo
# leggono e lo modificano nel tempo.
#     seat.occupy()                   # cambia lo stato di QUEL posto
#
# Funzionale: funzioni che ricevono dati e restituiscono un risultato, senza
# modificare niente fuori da sé. Le migliori sono "pure": stesso input, stesso
# output, nessun effetto collaterale. Le funzioni sono valori e si passano ad
# altre funzioni (vedi 29_lambda_hof.py).
#     conversation_tokens(messages)   # restituisce un int, non tocca messages
#
# Python è multi-paradigma:
# il codice idiomatico li mescola, con dataclass per i dati e funzioni a
# livello di modulo che ci lavorano sopra.
#
# --- Checklist: scrivo una CLASSE se almeno una di queste è vera ---
#
# 1. Rappresenta DATI con dei campi.
#      -> @dataclass (in FastAPI: BaseModel di Pydantic)
#      es. Ticket, Message, ModelConfig
#
# 2. Ha uno STATO che più metodi devono tenere coerente nel tempo.
#      es. Provider: register() rifiuta i duplicati, così _models resta sempre
#          valido. Oppure un client HTTP o LLM che tiene la configurazione e
#          la connessione aperta.
#
# 3. Deve funzionare con la sintassi del linguaggio (dunder methods).
#      es. len(provider), "gpt-4o" in provider, ==, with, for
#
# 4. Esistono PIÙ VERSIONI intercambiabili della stessa cosa (polimorfismo).
#      -> ABC (vedi "Classi astratte" in fondo) o typing.Protocol
#      es. Pagamento -> CartaCredito, PayPal, PagamentoFinto per i test
#
# 5. Lo chiede il linguaggio o il framework.
#      es. eccezioni, modelli Pydantic, modelli SQLAlchemy
#
# Se nessuna è vera -> FUNZIONE:
#   - azioni e casi d'uso             book_seat(user_name, seat, card) -> Ticket
#   - trasformazioni di dati          to_messages(raw_messages)
#   - calcoli, parsing, formattazione
#   - aprire e chiudere una risorsa   @contextmanager con yield (App-8, db.py)
#
# --- Segnali che la classe è di troppo ---
#
# - "Una classe con due metodi, di cui uno è __init__, è una funzione"
#   (Jack Diederich, talk "Stop Writing Classes", PyCon 2012).
#       class User:
#           def __init__(self, name): ...
#           def buy(self, seat, card): ...
#   è solo un modo più lungo di scrivere:
#       def book_seat(user_name, seat, card): ...
#
# - Una classe con soli metodi statici, usata come contenitore: è un MODULO.
#   Il file è già un namespace, come un modulo ES in TypeScript:
#       import pricing
#       pricing.apply_discount(price)
#
# - Getter e setter che leggono e scrivono e basta: usa l'attributo diretto.
#   @property solo per valori calcolati (come cheapest) o da validare.
#
# - __init__ che legge da database, rete o file: l'oggetto non si può creare
#   senza quella risorsa (per esempio nei test). Meglio un costruttore
#   alternativo:
#       seat = Seat.load("A1")          # @classmethod che legge dal DB (App-8)
#
# - Ereditarietà usata solo per riusare codice: meglio la COMPOSIZIONE (un
#   oggetto che ne contiene un altro come attributo) o una funzione comune.
#
# --- In FastAPI: classi per i dati, funzioni per le azioni ---
#
#   schemas.py        -> classi     BaseModel (body e response delle API)
#   models.py         -> classi     tabelle dell'ORM
#   routers/          -> funzioni   endpoint: @router.post("/bookings")
#   services/         -> funzioni   logica di business (classe solo se tiene
#                                   una dipendenza, es. la sessione del DB)
#   dependencies.py   -> funzioni   spesso con yield, come @contextmanager
#
# NEL DUBBIO parto dalla funzione: trasformarla in classe quando serve è
# facile, mentre togliere una classe inutile vuol dire riscrivere chi la usa.
# =============================================================================

"""Registro dei modelli LLM e dei provider."""

import inspect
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


print(inspect.isclass(Model))  # True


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
    def cheapest(self, model):  # <- stesso nome, obbligatorio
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

# Classi astratte

# le classi astratte servono a definire un "contratto" (un modello comune)
# che le classi figlie devono obbligatoriamente rispettare

# A cosa servono nello specifico:

# • Imporre l'implementazione di metodi: Obbligano le sottoclassi a scrivere determinati metodi. Se una classe figlia non li implementa, Python genera un errore quando provi a usarla.
# • Impossibilità di istanziazione diretta: Non puoi creare un oggetto direttamente da una classe astratta (usando il modulo abc, vedi la Guida Pratica a Python di Scuola Moscati); serve solo come base per altre classi.
# • Garantire coerenza e polimorfismo: Ti permettono di scrivere codice generico che funziona con diversi tipi di oggetti, avendo la certezza che tutti possiedano gli stessi metodi.
# • Condividere codice comune: Una classe astratta può contenere sia metodi astratti (senza codice, da ridefinire) sia metodi già implementati che le figlie possono riusare.

from abc import ABC, abstractmethod


class Pagamento(ABC):
    @abstractmethod
    def paga(self, importo) -> str:
        pass


class CartaCredito(Pagamento):
    def paga(self, importo):
        return f"Pagati {importo}€ con carta di credito"


# --- Classi astratte: cosa fanno oltre al contratto ---
#
# IN BREVE: una classe astratta non è solo un contratto (come un'interface di
# TS). È una classe vera:
#   1. Python controlla il contratto MENTRE IL PROGRAMMA GIRA, non solo l'editor
#   2. può contenere CODICE GIÀ SCRITTO che le figlie ereditano
# Se serve solo il contratto, lo strumento giusto è typing.Protocol (esempio 4).
#
#   Mi serve                     TypeScript         Python
#   solo un contratto            interface          Protocol
#   contratto + codice comune    abstract class     ABC
#
# In TS "abstract" sparisce con la compilazione: in JavaScript resta una classe
# normale e a runtime nessuno impedisce di crearne un oggetto. In Python il
# controllo resta anche a runtime.


# Esempio 1: QUANDO arriva l'errore.
# Precisazione al primo punto qui sopra: l'errore arriva quando si CREA un
# oggetto, non quando si definisce la classe né quando si chiama il metodo.


class Bonifico(Pagamento):
    pass  # paga() dimenticato: definire la classe va ancora bene


# Bonifico()
#   TypeError: Can't instantiate abstract class Bonifico without an
#   implementation for abstract method 'paga'
#
# Pylance lo segna già nell'editor (reportAbstractUsage). Se lo ignoro, Python
# si rifiuta comunque di creare l'oggetto.


# Esempio 2: il FLUSSO nella classe base, solo il pezzo che cambia nelle figlie.
# Si chiama "template method": la base scrive lo schema del metodo, le figlie
# riempiono i pezzi. Pagamento qui sopra dice solo COSA va fatto;
# MetodoDiPagamento scrive anche COME si svolge ogni pagamento.


class MetodoDiPagamento(ABC):
    def paga(self, importo: float) -> str:
        # Metodo CONCRETO: scritto una volta sola, ereditato da tutte le figlie
        if importo <= 0:
            raise ValueError("L'importo deve essere positivo")

        ricevuta = self._addebita(importo)  # <- l'unico pezzo che cambia
        print(f"[pagamento] {importo:.2f}€ addebitati, ricevuta {ricevuta}")
        return ricevuta

    # L'underscore vuol dire "uso interno": chi usa la classe chiama paga(),
    # quindi nessuno può saltare il controllo sull'importo
    @abstractmethod
    def _addebita(self, importo: float) -> str:
        """Esegue l'addebito e restituisce il codice della ricevuta."""


class Carta(MetodoDiPagamento):
    def __init__(self, numero: str) -> None:
        self.numero = numero

    def _addebita(self, importo: float) -> str:
        return f"CC-{self.numero[-4:]}"  # qui ci sarebbe la chiamata alla banca


class PagamentoFinto(MetodoDiPagamento):
    """Per i test: non chiama nessuna banca, si segna solo gli addebiti."""

    def __init__(self) -> None:
        self.addebiti: list[float] = []

    def _addebita(self, importo: float) -> str:
        self.addebiti.append(importo)
        return "TEST-1"


Carta("4242424242424242").paga(120)
# [pagamento] 120.00€ addebitati, ricevuta CC-4242

# PagamentoFinto().paga(-5)
#   ValueError: L'importo deve essere positivo (il controllo vale per tutte)
#
# Per aggiungere PayPal basta scrivere _addebita: controllo e log arrivano
# gratis. E nei test si passa PagamentoFinto al posto della carta vera, senza
# toccare nessun database (in App-8 servirebbe se User.buy ricevesse un
# MetodoDiPagamento invece di una CreditCard).


# Esempio 3: la libreria standard fa lo stesso (collections.abc).
# Mapping ha 3 metodi astratti: __getitem__, __iter__ e __len__. Scritti quelli,
# regala già pronti __contains__ (in), get, keys, items, values e __eq__, tutti
# costruiti sopra i 3 astratti.
# Nel Provider all'inizio del file __len__ e __contains__ sono scritti a mano:
# è il lavoro che collections.abc può fare al posto mio.

from collections.abc import Iterator, Mapping


@dataclass(frozen=True)
class LLMModel:
    name: str
    price_per_1k: float


class ModelRegistry(Mapping[str, LLMModel]):
    """I modelli consultabili per nome, come un dict di sola lettura."""

    def __init__(self, models: list[LLMModel]) -> None:
        self._by_name = {model.name: model for model in models}

    # I 3 metodi astratti di Mapping: questi li scrivo io
    def __getitem__(self, name: str) -> LLMModel:
        return self._by_name[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self._by_name)

    def __len__(self) -> int:
        return len(self._by_name)


registry = ModelRegistry([LLMModel("gpt-4o", 5.0), LLMModel("claude-haiku", 0.8)])

# Questi li ho gratis: Mapping li ha già scritti usando i miei 3 metodi
print("gpt-4o" in registry)  # True
print(registry.get("llama"))  # None
print(list(registry.keys()))  # ['gpt-4o', 'claude-haiku']

# Se dimentico __iter__ e __len__, creando l'oggetto:
#   TypeError: Can't instantiate abstract class ModelRegistry without an
#   implementation for abstract methods '__iter__', '__len__'


# Esempio 4: quando basta il contratto -> Protocol (come un'interface di TS).
# Conta solo che i metodi ci siano (tipizzazione strutturale): niente
# ereditarietà, niente codice in comune, e lo controlla solo il type checker.

from typing import Protocol


class Pagabile(Protocol):
    def paga(self, importo: float) -> str: ...


class Satispay:  # non eredita da niente
    def paga(self, importo: float) -> str:
        return "SP-1"


def checkout(metodo: Pagabile, importo: float) -> str:
    return metodo.paga(importo)


print(checkout(Satispay(), 10))  # SP-1: ha un paga() compatibile, tanto basta
print(isinstance(Satispay(), MetodoDiPagamento))  # False: non eredita dalla ABC


# --- Come scegliere ---
#
# - Devo solo dire "deve avere questi metodi", anche per classi di librerie
#   che non posso modificare -> Protocol
# - Più classi condividono un flusso o del codice, e un metodo mancante deve
#   bloccare subito la creazione dell'oggetto -> ABC
# - C'è una sola implementazione -> nessuna delle due: un'astrazione con un
#   solo caso aggiunge solo un passaggio in più da seguire
