import random
from dataclasses import dataclass
from typing import NewType, TypedDict, TypeVar

# Type aliases

# Vecchia sinstassi

# RGB = tuple[int, int, int]
# User = dict[str, str | int | RGB | None]

# Nuova sintassi

# type RGB = tuple[int, int, int]
# type User = dict[str, str | int | RGB | None]


# NewType

# In questo caso NewType e' essenziale perche
# il type alis base non riconoscera i due tipi di colore

RGB = NewType("RGB", tuple[int, int, int])
HSL = NewType("HSL", tuple[int, int, int])


# Alias debole
# type User = dict[str, str | int | RGB | HSL | None]

# Alias medio
# class User(TypedDict):
#     email: str
#     age: int | None
#     fav_color: RGB | HSL | None


# Alias forte
@dataclass(frozen=True)
class User:
    email: str
    age: int | None = None
    fav_color: RGB | HSL | None = None


def create_user(email: str, age: int | None, fav_color: RGB | HSL | None) -> User:
    # return {"email": email, "age": age, "fav_color": fav_color}
    return User(email=email, age=age, fav_color=fav_color)


user1 = create_user("test@gmail.com", 23, (323, 323, 323))
user2 = create_user("test@gmail.com", 23, RGB((323, 323, 323)))


# Generic Type

# Vecchia sintassi
# T = TypeVar("T")


# def random_choice(items: list[T]) -> T:
#     return random.choice(items)


# Nuova sintassi
def random_choice[T](items: list[T]) -> T:
    return random.choice(items)


email = random_choice(["ciao", "test"])
selected_user = random_choice([user1, user2])
