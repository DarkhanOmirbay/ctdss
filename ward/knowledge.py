"""Backward-compatible name: the knowledge graph and rules now live in ward.reasoning."""
from .reasoning import *  # noqa: F401,F403
from .reasoning import KnowledgeBase, RULES, infer, rules_table  # noqa: F401
