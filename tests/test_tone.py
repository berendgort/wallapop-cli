import pytest

from walla.core.errors import classify_error
from walla.core.exceptions import WallaToneError
from walla.core.tone import human, voice_hits


def test_human_phone_style() -> None:
    long = "¡Hola! ¿Sigue disponible?   Te propongo 270 €."
    assert human(long) == "hola! Sigue disponible? Te propongo 270€"
    assert human("S23 Ultra disponible?") == "S23 Ultra disponible?"
    assert human("Genial!!!\nGracias.") == "genial! Gracias"


def test_human_keyboard_characters_only() -> None:
    assert human("Te iría bien con envío\u2026 \u201cya\u201d") == 'te iria bien con envio... "ya"'
    assert human("lo recojo hoy \u2014 o mañana; vale") == "lo recojo hoy, o mañana, vale"
    assert human("del 10\u201315 de enero") == "del 10-15 de enero"
    assert human("Te va bien 250€?") == "te va bien 250€?"


def test_human_refuses_letter_phrases() -> None:
    with pytest.raises(WallaToneError, match="gracias de antemano"):
        human("hola, te va bien 250€? Gracias de antemano")
    with pytest.raises(WallaToneError):
        human("Estimado vendedor, sigue disponible?")
    assert classify_error(WallaToneError("x")).error_type == "tone"


def test_voice_hits_clean_for_normal_chat() -> None:
    assert voice_hits("hola! sigue disponible? te iria bien 270€?") == []
    assert voice_hits("it's cheap, not new") == [", not "]
