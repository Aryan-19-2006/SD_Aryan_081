"""
MODULE 15: Skill Assessment System — template filters

Django templates can't do `mydict[somevar]` natively (only literal keys),
so this small filter fills the gap for looking up a job seeker's best score
per assessment by its id.
"""

from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    if not dictionary:
        return None
    return dictionary.get(key)
