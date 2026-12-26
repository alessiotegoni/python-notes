from ..m_util.math_util import add

def capitalize(string: str, templates: dict):
    return string.format(string, templates)
